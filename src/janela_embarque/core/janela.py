"""Motor da janela de embarque: hora recomendada de chegada e de saída.

Modelo transparente e determinístico (estimativa declarada):

1. Antecedência base por tipo de voo (doméstico/internacional) e porte
   do aeroporto.
2. Extra de pico do dia: calendário de dezembro/janeiro (festas e
   férias) e fins de semana — é o que a recomendação genérica ignora.
   Em 22/12, dia do pico registrado em Brasília (cerca de 51 mil
   passageiros), o extra é o maior do ano.
3. Extra de horário de pico (manhã cedo e fim de tarde).
4. Bagagem despachada e ausência de check-in on-line somam tempo.
5. A chuva NÃO muda a antecedência dentro do aeroporto: ela estica o
   trajeto até lá, e é sobre o trajeto que o fator de chuva incide.

Nada aqui é dado oficial: a resposta carrega a natureza de estimativa,
a versão dos dados e a fonte da dor.
"""

from __future__ import annotations

import math
from datetime import date, datetime, time, timedelta
from typing import Any

from .dados import buscar_aeroporto, metadados

BASE_MIN = {
    ("domestico", "hub"): 105,
    ("domestico", "grande"): 90,
    ("domestico", "medio"): 75,
    ("internacional", "hub"): 180,
    ("internacional", "grande"): 165,
    ("internacional", "medio"): 150,
}
MINIMO_MIN = {"domestico": 60, "internacional": 120}
TETO_MIN = 300
TRAJETO_PADRAO_MIN = 45

AVISO = (
    "Estimativa declarada a partir de dados embarcados versionados e "
    "editáveis — não é recomendação oficial do aeroporto nem da "
    "companhia aérea. Confirme sempre o horário limite de check-in e "
    "de embarque no seu bilhete."
)


class EntradaInvalida(ValueError):
    """Entrada fora do domínio aceito (vira HTTP 422 na API)."""


def fator_pico_do_dia(dia: date) -> tuple[float, str]:
    """Fator de movimento do dia (1.0 = dia normal) e o rótulo do nível."""
    mes, d = dia.month, dia.day
    if mes == 12 and d == 22:
        fator, rotulo = 1.9, "pico máximo registrado (22/12)"
    elif mes == 12 and 19 <= d <= 23:
        fator, rotulo = 1.75, "pico de Natal"
    elif mes == 12 and 26 <= d <= 30:
        fator, rotulo = 1.6, "pico de Ano Novo"
    elif mes == 12 and d in (18, 24, 25, 31):
        fator, rotulo = 1.4, "véspera/feriado de festas"
    elif mes == 12 and d >= 12:
        fator, rotulo = 1.3, "dezembro movimentado"
    elif mes == 1 and 2 <= d <= 5:
        fator, rotulo = 1.5, "retorno de Ano Novo"
    elif mes == 1 and d == 1:
        fator, rotulo = 1.2, "feriado de Ano Novo"
    elif mes in (1, 7):
        fator, rotulo = 1.2, "férias escolares"
    elif dia.weekday() in (4, 6):  # sexta e domingo
        fator, rotulo = 1.15, "sexta/domingo movimentado"
    elif dia.weekday() == 5:  # sábado
        fator, rotulo = 1.05, "sábado"
    else:
        fator, rotulo = 1.0, "dia normal"
    return fator, rotulo


def nivel_do_fator(fator: float) -> str:
    if fator >= 1.7:
        return "pico_critico"
    if fator >= 1.4:
        return "pico"
    if fator >= 1.15:
        return "movimentado"
    return "normal"


def extra_horario(hora_voo: time) -> tuple[int, str]:
    """Extra (min) pelo horário do voo: manhã cedo e fim de tarde lotam."""
    h = hora_voo.hour + hora_voo.minute / 60
    if 5.5 <= h < 9.5:
        return 15, "voo no pico da manhã (05:30–09:30)"
    if 16.5 <= h < 20.5:
        return 15, "voo no pico do fim de tarde (16:30–20:30)"
    if 9.5 <= h < 11.5 or 13.5 <= h < 16.5:
        return 5, "voo em horário intermediário movimentado"
    return 0, "voo fora dos horários de pico"


def fator_chuva(chuva_mm: float) -> tuple[float, str]:
    """Fator multiplicador do trajeto conforme a chuva prevista (mm)."""
    if chuva_mm <= 0:
        return 1.0, "sem chuva prevista no trajeto"
    if chuva_mm < 2.5:
        return 1.15, "chuva fraca no trajeto"
    if chuva_mm < 10:
        return 1.3, "chuva moderada no trajeto"
    if chuva_mm < 25:
        return 1.5, "chuva forte no trajeto"
    return 1.75, "chuva muito forte no trajeto"


def _validar(
    aeroporto: str,
    dia: date,
    hora_voo: time,
    tipo: str,
    chuva_mm: float,
    trajeto_min: int | None,
) -> dict[str, Any]:
    if tipo not in ("domestico", "internacional"):
        raise EntradaInvalida("tipo deve ser 'domestico' ou 'internacional'")
    if not (math.isfinite(chuva_mm) and 0 <= chuva_mm <= 300):
        raise EntradaInvalida("chuva_mm deve estar entre 0 e 300")
    if trajeto_min is not None and not (5 <= trajeto_min <= 600):
        raise EntradaInvalida("trajeto_min deve estar entre 5 e 600")
    if not (2000 <= dia.year <= 2100):
        raise EntradaInvalida("data fora do intervalo suportado (2000–2100)")
    _ = hora_voo
    encontrado = buscar_aeroporto(aeroporto)
    if encontrado is None:
        raise EntradaInvalida(
            "aeroporto fora da base embarcada; "
            "consulte GET /v1/aeroportos ou edite data/aeroportos.json"
        )
    return encontrado


def calcular_janela(
    aeroporto: str,
    dia: date,
    hora_voo: time,
    tipo: str = "domestico",
    chuva_mm: float = 0.0,
    trajeto_min: int | None = None,
    bagagem_despachada: bool = False,
    checkin_online: bool = True,
    mobilidade_reduzida: bool = False,
) -> dict[str, Any]:
    """Devolve a janela recomendada com a decomposição completa."""
    aero = _validar(aeroporto, dia, hora_voo, tipo, chuva_mm, trajeto_min)
    fator_dia, rotulo_dia = fator_pico_do_dia(dia)
    fator_aero = float(aero.get("fator_pico", 1.0))
    base = BASE_MIN[(tipo, aero["porte"])]
    extra_pico = min(75, round((fator_dia - 1.0) * 60 * fator_aero))
    extra_hora, rotulo_hora = extra_horario(hora_voo)
    extra_bagagem = 20 if bagagem_despachada else 0
    extra_checkin = 0 if checkin_online else 15
    extra_mobilidade = 30 if mobilidade_reduzida else 0

    antecedencia = base + extra_pico + extra_hora + extra_bagagem + extra_checkin + extra_mobilidade
    antecedencia = max(MINIMO_MIN[tipo], min(TETO_MIN, antecedencia))

    trajeto_base = TRAJETO_PADRAO_MIN if trajeto_min is None else trajeto_min
    trajeto_estimado = trajeto_min is None
    fator_c, rotulo_chuva = fator_chuva(chuva_mm)
    trajeto_ajustado = math.ceil(trajeto_base * fator_c)
    # Margem de imprevisto do trajeto: 10 min, ou 20 em chuva forte.
    margem_trajeto = 20 if chuva_mm >= 10 else 10

    voo = datetime.combine(dia, hora_voo)
    chegada = voo - timedelta(minutes=antecedencia)
    sair = chegada - timedelta(minutes=trajeto_ajustado + margem_trajeto)

    decomposicao = [
        {"item": f"base {tipo} em aeroporto {aero['porte']}", "minutos": base},
        {"item": f"pico do dia — {rotulo_dia} (fator {fator_dia:.2f})", "minutos": extra_pico},
        {"item": rotulo_hora, "minutos": extra_hora},
        {"item": "bagagem despachada", "minutos": extra_bagagem},
        {"item": "check-in no balcão (sem check-in on-line)", "minutos": extra_checkin},
        {"item": "assistência de mobilidade reduzida", "minutos": extra_mobilidade},
    ]
    meta = metadados()
    return {
        "aeroporto": {
            "iata": aero["iata"],
            "nome": aero["nome"],
            "cidade": aero["cidade"],
            "uf": aero["uf"],
            "porte": aero["porte"],
        },
        "voo": {"data": dia.isoformat(), "hora": hora_voo.strftime("%H:%M"), "tipo": tipo},
        "pico_do_dia": {
            "fator": fator_dia,
            "rotulo": rotulo_dia,
            "nivel": nivel_do_fator(fator_dia),
        },
        "antecedencia_recomendada_min": antecedencia,
        "chegar_ao_aeroporto_ate": chegada.strftime("%H:%M"),
        "chegada_data_hora": chegada.isoformat(timespec="minutes"),
        "trajeto": {
            "minutos_base": trajeto_base,
            "estimado": trajeto_estimado,
            "chuva_mm": chuva_mm,
            "rotulo_chuva": rotulo_chuva,
            "fator_chuva": fator_c,
            "minutos_ajustados": trajeto_ajustado,
            "margem_imprevisto_min": margem_trajeto,
        },
        "sair_de_casa_ate": sair.strftime("%H:%M"),
        "saida_data_hora": sair.isoformat(timespec="minutes"),
        "decomposicao_antecedencia": decomposicao,
        "comparacao_dia_normal": _comparacao_dia_normal(base, antecedencia),
        "natureza": meta["natureza"],
        "versao_dados": meta["versao_dados"],
        "dados_atualizados_em": meta["atualizado_em"],
        "fonte_dor": meta["fonte_dor"],
        "aviso": AVISO,
    }


def _comparacao_dia_normal(base: int, antecedencia: int) -> dict[str, Any]:
    """Quanto a mais que a recomendação genérica (só a base)."""
    return {
        "recomendacao_generica_min": base,
        "diferenca_min": antecedencia - base,
        "leitura": (
            "minutos a mais que a recomendação genérica, por causa do dia, "
            "do horário e das suas condições"
            if antecedencia > base
            else "igual à recomendação genérica: dia e horário sem pico"
        ),
    }


def pico_do_dia(dia: date) -> dict[str, Any]:
    fator, rotulo = fator_pico_do_dia(dia)
    return {
        "data": dia.isoformat(),
        "fator": fator,
        "rotulo": rotulo,
        "nivel": nivel_do_fator(fator),
        "natureza": metadados()["natureza"],
        "versao_dados": metadados()["versao_dados"],
    }


def metodologia() -> dict[str, Any]:
    meta = metadados()
    return {
        **meta,
        "modelo": {
            "base_min": {f"{k[0]}/{k[1]}": v for k, v in sorted(BASE_MIN.items())},
            "minimo_min": MINIMO_MIN,
            "teto_min": TETO_MIN,
            "extra_pico_do_dia": "min(75, round((fator_dia - 1) * 60 * fator_pico_aeroporto))",
            "extra_horario": "15 min nos picos 05:30–09:30 e 16:30–20:30; 5 min nos intermediários",
            "bagagem_despachada_min": 20,
            "sem_checkin_online_min": 15,
            "mobilidade_reduzida_min": 30,
            "chuva": "multiplica o trajeto: <2,5 mm ×1,15; <10 ×1,30; <25 ×1,50; ≥25 ×1,75",
            "trajeto_padrao_min": TRAJETO_PADRAO_MIN,
            "margem_trajeto_min": "10, ou 20 com chuva ≥ 10 mm",
        },
        "aviso": AVISO,
    }
