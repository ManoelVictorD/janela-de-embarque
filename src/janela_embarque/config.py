"""Configuração por variável de ambiente (segredo nunca no código).

Fail-closed de ambiente (ESP-11, 18/12/2026): só ambientes conhecidos
sobem, com apelidos canonizados. Antes só o literal ``prod`` era
reconhecido e ``JANELA_ENV=production`` subia sem ``JANELA_API_KEY`` e
com /docs ligado. Ambiente desconhecido é erro de configuração e a
API não sobe, em vez de cair no modo dev permissivo. /docs e OpenAPI
só nascem ligados em desenvolvimento explícito — fora de dev ficam
desligados mesmo com ``JANELA_DOCS=true``.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# Apelidos aceitos por classe de ambiente, canonizados para a chave.
# Fora desta allowlist, não sobe.
_AMBIENTES: dict[str, frozenset[str]] = {
    "prod": frozenset({"prod", "production", "producao", "produção", "prd", "live"}),
    "dev": frozenset({"dev", "development", "desenvolvimento", "local"}),
    "test": frozenset({"test", "testing", "teste"}),
    "homologacao": frozenset(
        {"staging", "stage", "homolog", "homologacao", "homologação", "hml", "qa"}
    ),
}
AMBIENTES_CONHECIDOS = frozenset().union(*_AMBIENTES.values())


def _inteiro(nome: str, padrao: int, minimo: int, maximo: int) -> int:
    bruto = os.environ.get(nome, "").strip()
    if not bruto:
        return padrao
    try:
        valor = int(bruto)
    except ValueError:
        return padrao
    return max(minimo, min(maximo, valor))


def _canonizar_ambiente(bruto: str) -> str:
    normalizado = (bruto or "").strip().lower()
    for canonico, apelidos in _AMBIENTES.items():
        if normalizado in apelidos:
            return canonico
    raise RuntimeError(
        f"JANELA_ENV={bruto!r} não é um ambiente conhecido "
        f"({', '.join(sorted(AMBIENTES_CONHECIDOS))}); "
        "fail-closed: a API não sobe com ambiente não reconhecido."
    )


def _docs(ambiente: str) -> bool:
    """Docs só em dev explícito: em dev, ``JANELA_DOCS`` explícito manda
    e o padrão é ligado; fora de dev, desligado sempre."""
    if ambiente != "dev":
        return False
    bruto = os.environ.get("JANELA_DOCS")
    if bruto is not None:
        return bruto.strip().lower() == "true"
    return True


@dataclass(frozen=True)
class Config:
    ambiente: str = "dev"
    api_key: str = ""
    rate_limit_por_minuto: int = 120
    max_body_bytes: int = 65_536
    docs: bool = False

    def __post_init__(self) -> None:
        # A trava vale também para construção direta (testes, embed),
        # não só para Config.do_ambiente().
        ambiente = _canonizar_ambiente(self.ambiente)
        object.__setattr__(self, "ambiente", ambiente)
        if ambiente != "dev" and self.docs:
            object.__setattr__(self, "docs", False)
        if ambiente == "prod" and not self.api_key.strip():
            raise RuntimeError(
                "JANELA_ENV de produção exige JANELA_API_KEY "
                "(fail-closed: API pública sem chave não sobe)."
            )

    @property
    def producao(self) -> bool:
        return self.ambiente == "prod"

    @classmethod
    def do_ambiente(cls) -> Config:
        ambiente = _canonizar_ambiente(os.environ.get("JANELA_ENV", "dev"))
        return cls(
            ambiente=ambiente,
            api_key=os.environ.get("JANELA_API_KEY", "").strip(),
            rate_limit_por_minuto=_inteiro("JANELA_RATE_LIMIT_PER_MINUTE", 120, 1, 10_000),
            max_body_bytes=_inteiro("JANELA_MAX_BODY_BYTES", 65_536, 1_024, 1_048_576),
            docs=_docs(ambiente),
        )
