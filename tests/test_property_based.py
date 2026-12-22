"""Property-based do motor com gerador semeado (ESP-14, 22/12/2026).

Executa na suite do CI (pytest) sem biblioteca nova: a semente fixa
reexecuta a mesma sequencia de casos, entao qualquer falha reproduz.
Invariantes do dominio: antecedencia entre piso e teto, monotonicidade
de bagagem, check-in, mobilidade e chuva, ordem sair antes de chegar
antes do voo e decomposicao somando a antecedencia (com teto).
"""

from __future__ import annotations

import re
from datetime import date, datetime, time, timedelta

from janela_embarque.core.dados import aeroportos
from janela_embarque.core.janela import (
    MINIMO_MIN,
    TETO_MIN,
    calcular_janela,
    fator_chuva,
    fator_pico_do_dia,
)

CASOS = 400


class Gerador:
    """PRNG com semente (LCG) so para gerar casos de teste reproduziveis."""

    def __init__(self, semente: int) -> None:
        self._estado = semente & 0xFFFFFFFF

    def _proximo(self) -> int:
        self._estado = (self._estado * 1664525 + 1013904223) & 0xFFFFFFFF
        return self._estado

    def random(self) -> float:
        return self._proximo() / 0x100000000

    def randrange(self, *args: int) -> int:
        inicio, fim = (0, args[0]) if len(args) == 1 else args
        return inicio + self._proximo() % (fim - inicio)

    def choice(self, opcoes):
        return opcoes[self.randrange(len(opcoes))]

    def uniform(self, inicio: float, fim: float) -> float:
        return inicio + self.random() * (fim - inicio)


HORA_RE = re.compile(r"^\d{2}:\d{2}$")


def _caso(rand: Gerador) -> dict:
    iatas = [a["iata"] for a in aeroportos()]
    return {
        "aeroporto": rand.choice(iatas),
        "dia": date(2026, 1, 1) + timedelta(days=rand.randrange(730)),
        "hora_voo": time(rand.randrange(24), rand.choice([0, 5, 15, 30, 45, 55])),
        "tipo": rand.choice(["domestico", "internacional"]),
        "chuva_mm": round(rand.uniform(0, 80), 1),
        "trajeto_min": rand.randrange(5, 301),
        "bagagem_despachada": rand.random() < 0.5,
        "checkin_online": rand.random() < 0.5,
        "mobilidade_reduzida": rand.random() < 0.3,
    }


def test_antecedencia_entre_piso_e_teto_e_horarios_coerentes() -> None:
    rand = Gerador(20261222)
    for _ in range(CASOS):
        caso = _caso(rand)
        r = calcular_janela(**caso)
        antecedencia = r["antecedencia_recomendada_min"]
        assert MINIMO_MIN[caso["tipo"]] <= antecedencia <= TETO_MIN
        assert HORA_RE.match(r["chegar_ao_aeroporto_ate"])
        assert HORA_RE.match(r["sair_de_casa_ate"])
        voo = datetime.combine(caso["dia"], caso["hora_voo"])
        chegada = datetime.fromisoformat(r["chegada_data_hora"])
        saida = datetime.fromisoformat(r["saida_data_hora"])
        assert saida < chegada < voo
        assert voo - chegada == timedelta(minutes=antecedencia)
        soma = sum(item["minutos"] for item in r["decomposicao_antecedencia"])
        assert soma >= antecedencia
        if soma <= TETO_MIN:
            assert antecedencia == max(MINIMO_MIN[caso["tipo"]], soma)


def test_monotonicidade_bagagem_checkin_mobilidade_e_chuva() -> None:
    rand = Gerador(20261223)
    for _ in range(CASOS):
        caso = _caso(rand)
        base = calcular_janela(**caso)
        com_bagagem = calcular_janela(**{**caso, "bagagem_despachada": True})
        sem_checkin = calcular_janela(**{**caso, "checkin_online": False})
        com_mobilidade = calcular_janela(**{**caso, "mobilidade_reduzida": True})
        mais_chuva = calcular_janela(**{**caso, "chuva_mm": min(300.0, caso["chuva_mm"] + 20.0)})
        assert com_bagagem["antecedencia_recomendada_min"] >= base["antecedencia_recomendada_min"]
        assert sem_checkin["antecedencia_recomendada_min"] >= base["antecedencia_recomendada_min"]
        assert (
            com_mobilidade["antecedencia_recomendada_min"] >= base["antecedencia_recomendada_min"]
        )
        # Chuva alonga o trajeto, nunca encurta a saida de casa.
        assert mais_chuva["trajeto"]["minutos_ajustados"] >= base["trajeto"]["minutos_ajustados"]
        assert datetime.fromisoformat(mais_chuva["saida_data_hora"]) <= datetime.fromisoformat(
            base["saida_data_hora"]
        )


def test_fatores_em_faixa_valida_e_monotonicos_na_chuva() -> None:
    rand = Gerador(20261224)
    for _ in range(CASOS):
        dia = date(2026, 1, 1) + timedelta(days=rand.randrange(730))
        fator, rotulo = fator_pico_do_dia(dia)
        assert 1.0 <= fator <= 1.9
        assert rotulo
        chuvas = sorted(round(rand.uniform(0, 100), 1) for _ in range(5))
        fatores = [fator_chuva(c)[0] for c in chuvas]
        assert fatores == sorted(fatores)
        assert all(1.0 <= f <= 1.75 for f in fatores)


def test_internacional_nunca_pede_menos_que_domestico_no_mesmo_caso() -> None:
    rand = Gerador(20261225)
    for _ in range(CASOS):
        caso = _caso(rand)
        domestico = calcular_janela(**{**caso, "tipo": "domestico"})
        internacional = calcular_janela(**{**caso, "tipo": "internacional"})
        assert (
            internacional["antecedencia_recomendada_min"]
            >= domestico["antecedencia_recomendada_min"]
        )
