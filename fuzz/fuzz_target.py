"""Fuzzing (A46): entrada arbitrária nunca quebra o motor da janela."""

import sys
from datetime import date, time

import atheris

sys.path.insert(0, "src")

from janela_embarque.core.janela import EntradaInvalida, calcular_janela  # noqa: E402

AEROPORTOS = ["BSB", "GRU", "CGH", "XXX", "", "bsb", "B" * 50]


def testar(dados: bytes) -> None:
    if len(dados) < 8:
        return
    aeroporto = AEROPORTOS[dados[0] % len(AEROPORTOS)]
    try:
        dia = date(2000 + dados[1] % 101, dados[2] % 12 + 1, dados[3] % 28 + 1)
        resultado = calcular_janela(
            aeroporto=aeroporto,
            dia=dia,
            hora_voo=time(dados[4] % 24, dados[5] % 60),
            tipo="internacional" if dados[6] % 2 else "domestico",
            chuva_mm=float(dados[7]) - 20.0,
            trajeto_min=int(dados[0]) * 3,
            bagagem_despachada=bool(dados[1] % 2),
            checkin_online=bool(dados[2] % 2),
        )
    except EntradaInvalida:
        return
    assert 60 <= resultado["antecedencia_recomendada_min"] <= 300
    assert len(resultado["chegar_ao_aeroporto_ate"]) == 5


if __name__ == "__main__":
    atheris.Setup(sys.argv, testar)
    atheris.Fuzz()
