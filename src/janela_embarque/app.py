"""API HTTP do janela-de-embarque (FastAPI, OpenAPI em /openapi.json).

Entrada de terceiros é tratada como hostil: corpo com teto em fluxo
(inclusive chunked), validação de domínio no núcleo, rate limit por IP,
headers de segurança e erro genérico sem eco da entrada. Nada do pedido
é gravado nem logado.
"""

from __future__ import annotations

import hmac
import json
import time
from collections import defaultdict, deque
from datetime import date
from datetime import time as hora_tipo
from threading import Lock
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import JSONResponse

from . import __version__
from .config import Config
from .core.dados import aeroportos, buscar_aeroporto, metadados
from .core.janela import AVISO, EntradaInvalida, calcular_janela, metodologia, pico_do_dia

_SCHEMA_JANELA = {
    "requestBody": {
        "required": True,
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "required": ["aeroporto", "data", "hora_voo"],
                    "properties": {
                        "aeroporto": {"type": "string", "example": "BSB"},
                        "data": {"type": "string", "format": "date", "example": "2026-12-22"},
                        "hora_voo": {"type": "string", "example": "10:30"},
                        "tipo": {"type": "string", "enum": ["domestico", "internacional"]},
                        "chuva_mm": {"type": "number", "minimum": 0, "maximum": 300},
                        "trajeto_min": {"type": "integer", "minimum": 5, "maximum": 600},
                        "bagagem_despachada": {"type": "boolean"},
                        "checkin_online": {"type": "boolean"},
                        "mobilidade_reduzida": {"type": "boolean"},
                    },
                }
            }
        },
    }
}


class RateLimit:
    def __init__(self, por_minuto: int) -> None:
        self.limite = por_minuto
        self._janelas: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def permitir(self, chave: str) -> bool:
        agora = time.monotonic()
        with self._lock:
            if len(self._janelas) > 10_000:
                for k in [k for k, j in self._janelas.items() if not j or agora - j[-1] > 60]:
                    del self._janelas[k]
                while len(self._janelas) > 10_000 and chave not in self._janelas:
                    self._janelas.pop(next(iter(self._janelas)))
            janela = self._janelas[chave]
            while janela and agora - janela[0] > 60:
                janela.popleft()
            if len(janela) >= self.limite:
                return False
            janela.append(agora)
            return True


def _data(valor: str) -> date:
    try:
        return date.fromisoformat(valor)
    except (ValueError, TypeError):
        raise HTTPException(status_code=422, detail="data inválida (use AAAA-MM-DD)") from None


def _hora(valor: str) -> hora_tipo:
    try:
        partes = str(valor).strip().split(":")
        if len(partes) != 2:
            raise ValueError
        return hora_tipo(int(partes[0]), int(partes[1]))
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=422, detail="hora_voo inválida (use HH:MM, 00:00–23:59)"
        ) from None


def _bool(valor: Any, padrao: bool) -> bool:
    if isinstance(valor, bool):
        return valor
    if valor is None:
        return padrao
    raise HTTPException(status_code=422, detail="campo booleano inválido")


def _com_headers(resposta):  # headers também em 413/429 (15/12)
    resposta.headers["X-Content-Type-Options"] = "nosniff"
    resposta.headers["X-Frame-Options"] = "DENY"
    resposta.headers["Referrer-Policy"] = "no-referrer"
    resposta.headers["Cache-Control"] = "no-store"
    resposta.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    return resposta


def create_app(config: Config | None = None) -> FastAPI:
    cfg = config or Config.do_ambiente()
    app = FastAPI(
        title="janela-de-embarque",
        version=__version__,
        description=(
            "Hora recomendada de chegada ao aeroporto por aeroporto/dia, "
            "cruzando pico previsto, chuva no trajeto e horário do voo, "
            "com fonte, data e decomposição. Estimativa declarada sobre "
            "dados embarcados versionados e editáveis."
        ),
        docs_url="/docs" if cfg.docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if cfg.docs else None,
    )
    limite = RateLimit(cfg.rate_limit_por_minuto)

    @app.middleware("http")
    async def protecoes(request: Request, call_next):  # type: ignore[no-untyped-def]
        tamanho = request.headers.get("content-length")
        if tamanho and tamanho.isdigit() and int(tamanho) > cfg.max_body_bytes:
            return _com_headers(JSONResponse({"detail": "corpo grande demais"}, status_code=413))
        cliente = request.client.host if request.client else "desconhecido"
        if request.url.path.startswith("/v1/") and not limite.permitir(cliente):
            return _com_headers(
                JSONResponse(
                    {"detail": "muitas consultas; aguarde um minuto"},
                    status_code=429,
                )
            )
        return _com_headers(await call_next(request))

    def exigir_chave(x_api_key: str | None) -> None:
        if cfg.api_key and not hmac.compare_digest(
            (x_api_key or "").encode(), cfg.api_key.encode()
        ):
            raise HTTPException(status_code=401, detail="chave de API inválida ou ausente")

    @app.exception_handler(Exception)
    async def erro_generico(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse({"detail": "erro interno; tente de novo"}, status_code=500)

    async def ler_corpo(request: Request) -> bytes:
        partes: list[bytes] = []
        total = 0
        async for pedaco in request.stream():
            total += len(pedaco)
            if total > cfg.max_body_bytes:
                raise HTTPException(status_code=413, detail="corpo grande demais")
            partes.append(pedaco)
        return b"".join(partes)

    def janela_de(pedido: dict[str, Any]) -> dict[str, Any]:
        try:
            chuva_bruta = pedido.get("chuva_mm", 0)
            if isinstance(chuva_bruta, bool):
                raise HTTPException(status_code=422, detail="chuva_mm inválida")
            chuva = float(chuva_bruta or 0)
            trajeto_bruto = pedido.get("trajeto_min")
            if trajeto_bruto is not None and (
                isinstance(trajeto_bruto, bool) or not isinstance(trajeto_bruto, int)
            ):
                raise HTTPException(status_code=422, detail="trajeto_min deve ser inteiro")
            trajeto = trajeto_bruto
            return calcular_janela(
                aeroporto=str(pedido.get("aeroporto", "")),
                dia=_data(str(pedido.get("data", ""))),
                hora_voo=_hora(str(pedido.get("hora_voo", ""))),
                tipo=str(pedido.get("tipo", "domestico")),
                chuva_mm=chuva,
                trajeto_min=trajeto,
                bagagem_despachada=_bool(pedido.get("bagagem_despachada"), False),
                checkin_online=_bool(pedido.get("checkin_online"), True),
                mobilidade_reduzida=_bool(pedido.get("mobilidade_reduzida"), False),
            )
        except EntradaInvalida as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="parâmetros inválidos") from None

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "versao": __version__}

    @app.get("/")
    def raiz() -> dict[str, Any]:
        meta = metadados()
        return {
            "nome": "janela-de-embarque",
            "descricao": (
                "Hora recomendada de chegada ao aeroporto por aeroporto/dia, "
                "cruzando pico previsto, chuva no trajeto e horário do voo."
            ),
            "endpoints": [
                "GET /v1/janela?aeroporto=BSB&data=2026-12-22&hora_voo=10:30"
                "&tipo=domestico&chuva_mm=12&trajeto_min=50",
                "POST /v1/janela (JSON com os mesmos campos)",
                "GET /v1/aeroportos",
                "GET /v1/aeroportos/{iata}",
                "GET /v1/pico?data=2026-12-22",
                "GET /v1/metodologia",
                "GET /openapi.json",
                "GET /health",
            ],
            "versao_dados": meta["versao_dados"],
            "natureza": meta["natureza"],
            "aviso": AVISO,
        }

    @app.get("/v1/aeroportos")
    def listar_aeroportos() -> dict[str, Any]:
        meta = metadados()
        return {
            "aeroportos": aeroportos(),
            "versao_dados": meta["versao_dados"],
            "natureza": meta["natureza"],
            "fonte_dor": meta["fonte_dor"],
        }

    @app.get("/v1/aeroportos/{iata}")
    def um_aeroporto(iata: str) -> dict[str, Any]:
        encontrado = buscar_aeroporto(iata)
        if encontrado is None:
            raise HTTPException(status_code=404, detail="aeroporto fora da base embarcada")
        return {"aeroporto": encontrado, "versao_dados": metadados()["versao_dados"]}

    @app.get("/v1/pico")
    def pico(data: str = Query(...)) -> dict[str, Any]:
        return pico_do_dia(_data(data))

    @app.get("/v1/metodologia")
    def ver_metodologia() -> dict[str, Any]:
        return metodologia()

    @app.get("/v1/janela")
    def janela_get(
        aeroporto: str = Query(...),
        data: str = Query(...),
        hora_voo: str = Query(...),
        tipo: str = Query("domestico"),
        chuva_mm: float = Query(0.0),
        trajeto_min: int | None = Query(None),
        bagagem_despachada: bool = Query(False),
        checkin_online: bool = Query(True),
        mobilidade_reduzida: bool = Query(False),
        x_api_key: str | None = Header(default=None),
    ) -> dict[str, Any]:
        exigir_chave(x_api_key)
        return janela_de(
            {
                "aeroporto": aeroporto,
                "data": data,
                "hora_voo": hora_voo,
                "tipo": tipo,
                "chuva_mm": chuva_mm,
                "trajeto_min": trajeto_min,
                "bagagem_despachada": bagagem_despachada,
                "checkin_online": checkin_online,
                "mobilidade_reduzida": mobilidade_reduzida,
            }
        )

    @app.post("/v1/janela", openapi_extra=_SCHEMA_JANELA)
    async def janela_post(
        request: Request, x_api_key: str | None = Header(default=None)
    ) -> dict[str, Any]:
        exigir_chave(x_api_key)
        bruto = await ler_corpo(request)
        try:
            pedido = json.loads(bruto.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise HTTPException(status_code=422, detail="JSON inválido") from None
        if not isinstance(pedido, dict):
            raise HTTPException(status_code=422, detail="envie um objeto JSON")
        return janela_de(pedido)

    return app
