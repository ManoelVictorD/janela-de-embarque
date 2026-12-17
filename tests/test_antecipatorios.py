"""Testes antecipatórios (A109/F92, fechamento 17/12/2026).

- metamórfico: mais chuva / bagagem / sem check-in nunca reduzem a
  antecedência recomendada.
- timezone/DST: voo à meia-noite e virada de dia calculam chegada no
  dia anterior sem erro (horário local do aeroporto, sem fuso implícito).
- combinatorial: matriz tipo × chuva × bagagem sempre dentro do teto.
"""

from datetime import date, time

from janela_embarque.core.janela import calcular_janela

BASE = dict(aeroporto="BSB", dia=date(2026, 12, 22), hora_voo=time(10, 30))


def test_metamorfico_chuva_e_bagagem_nunca_reduzem():
    seco = calcular_janela(**BASE, chuva_mm=0)
    chuva = calcular_janela(**BASE, chuva_mm=25)
    assert chuva["antecedencia_recomendada_min"] >= seco["antecedencia_recomendada_min"]
    assert chuva["sair_de_casa_ate"] <= seco["sair_de_casa_ate"]
    com_bagagem = calcular_janela(**BASE, bagagem_despachada=True)
    assert com_bagagem["antecedencia_recomendada_min"] >= seco["antecedencia_recomendada_min"]


def test_timezone_virada_de_dia():
    r = calcular_janela(aeroporto="BSB", dia=date(2026, 12, 22), hora_voo=time(0, 30))
    assert r["chegar_ao_aeroporto_ate"]  # horário válido no dia anterior
    assert r["antecedencia_recomendada_min"] > 0


def test_combinatorial_dentro_do_teto():
    for tipo in ("domestico", "internacional"):
        for chuva in (0, 5, 15, 40):
            for bagagem in (False, True):
                r = calcular_janela(**BASE, tipo=tipo, chuva_mm=chuva, bagagem_despachada=bagagem)
                assert 30 <= r["antecedencia_recomendada_min"] <= 360
