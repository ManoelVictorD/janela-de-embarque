"""Motor: pico por dia/aeroporto, chuva, antecedência e cálculo da hora."""

from datetime import date, time

import pytest

from janela_embarque.core.dados import aeroportos, buscar_aeroporto, metadados
from janela_embarque.core.janela import (
    EntradaInvalida,
    calcular_janela,
    extra_horario,
    fator_chuva,
    fator_pico_do_dia,
    metodologia,
    nivel_do_fator,
    pico_do_dia,
)

PICO_BSB = dict(aeroporto="BSB", dia=date(2026, 12, 22), hora_voo=time(10, 30))
DIA_NORMAL = dict(aeroporto="BSB", dia=date(2026, 11, 10), hora_voo=time(10, 30))


def test_base_tem_18_aeroportos_e_bsb():
    assert len(aeroportos()) == 18
    assert buscar_aeroporto("bsb")["cidade"] == "Brasília"
    assert buscar_aeroporto("XXX") is None


def test_metadados_declaram_estimativa_e_fonte():
    meta = metadados()
    assert meta["versao_dados"] == "2026.12.15-1"
    assert "estimativa" in meta["natureza"]
    assert "51 mil" in meta["fonte_dor"]["descricao"]


def test_22_12_e_o_pico_maximo():
    fator, rotulo = fator_pico_do_dia(date(2026, 12, 22))
    assert fator == 1.9
    assert "22/12" in rotulo
    assert nivel_do_fator(fator) == "pico_critico"


@pytest.mark.parametrize(
    "dia,fator",
    [
        (date(2026, 12, 20), 1.75),
        (date(2026, 12, 28), 1.6),
        (date(2026, 12, 24), 1.4),
        (date(2026, 12, 15), 1.3),
        (date(2027, 1, 3), 1.5),
        (date(2027, 1, 1), 1.2),
        (date(2026, 7, 15), 1.2),
        (date(2026, 11, 13), 1.15),  # sexta
        (date(2026, 11, 14), 1.05),  # sábado
        (date(2026, 11, 10), 1.0),  # terça normal
    ],
)
def test_fator_pico_calendario(dia, fator):
    assert fator_pico_do_dia(dia)[0] == fator


def test_pico_exige_mais_antecedencia_que_dia_normal():
    pico = calcular_janela(**PICO_BSB)
    normal = calcular_janela(**DIA_NORMAL)
    assert pico["antecedencia_recomendada_min"] > normal["antecedencia_recomendada_min"]
    assert pico["comparacao_dia_normal"]["diferenca_min"] > 40
    assert normal["comparacao_dia_normal"]["diferenca_min"] == 5  # horário intermediário


def test_hora_de_chegada_e_saida_no_pico():
    r = calcular_janela(**PICO_BSB, trajeto_min=50)
    # base hub 105 + pico min(75, round(0.9*60*1.15)=62) + horário 5 = 172
    assert r["antecedencia_recomendada_min"] == 172
    assert r["chegar_ao_aeroporto_ate"] == "07:38"
    assert r["sair_de_casa_ate"] == "06:38"  # 50 de trajeto + 10 de margem
    assert r["pico_do_dia"]["nivel"] == "pico_critico"


def test_internacional_tem_base_maior():
    dom = calcular_janela(**DIA_NORMAL)
    intl = calcular_janela(**DIA_NORMAL, tipo="internacional")
    assert intl["antecedencia_recomendada_min"] - dom["antecedencia_recomendada_min"] == 75


def test_porte_medio_tem_base_menor():
    hub = calcular_janela(aeroporto="GRU", dia=date(2026, 11, 10), hora_voo=time(12, 0))
    medio = calcular_janela(aeroporto="VIX", dia=date(2026, 11, 10), hora_voo=time(12, 0))
    assert hub["antecedencia_recomendada_min"] == 105
    assert medio["antecedencia_recomendada_min"] == 75


@pytest.mark.parametrize(
    "hora,extra",
    [
        (time(7, 0), 15),
        (time(18, 30), 15),
        (time(10, 30), 5),
        (time(15, 0), 5),
        (time(12, 30), 0),
        (time(23, 50), 0),
        (time(5, 30), 15),
        (time(20, 30), 0),
    ],
)
def test_extra_horario(hora, extra):
    assert extra_horario(hora)[0] == extra


@pytest.mark.parametrize(
    "mm,fator",
    [
        (0, 1.0),
        (1, 1.15),
        (2.4, 1.15),
        (5, 1.3),
        (9.9, 1.3),
        (10, 1.5),
        (24, 1.5),
        (25, 1.75),
        (100, 1.75),
    ],
)
def test_fator_chuva(mm, fator):
    assert fator_chuva(mm)[0] == fator


def test_chuva_estica_trajeto_nao_antecedencia():
    seco = calcular_janela(**PICO_BSB, trajeto_min=50, chuva_mm=0)
    molhado = calcular_janela(**PICO_BSB, trajeto_min=50, chuva_mm=18)
    assert molhado["antecedencia_recomendada_min"] == seco["antecedencia_recomendada_min"]
    assert molhado["trajeto"]["minutos_ajustados"] == 75  # 50 x 1,5
    assert molhado["trajeto"]["margem_imprevisto_min"] == 20
    assert molhado["sair_de_casa_ate"] < seco["sair_de_casa_ate"]


def test_bagagem_checkin_mobilidade_somam():
    base = calcular_janela(**DIA_NORMAL)["antecedencia_recomendada_min"]
    cheio = calcular_janela(
        **DIA_NORMAL,
        bagagem_despachada=True,
        checkin_online=False,
        mobilidade_reduzida=True,
    )["antecedencia_recomendada_min"]
    assert cheio - base == 20 + 15 + 30


def test_teto_de_antecedencia():
    r = calcular_janela(
        aeroporto="GRU",
        dia=date(2026, 12, 22),
        hora_voo=time(7, 0),
        tipo="internacional",
        bagagem_despachada=True,
        checkin_online=False,
        mobilidade_reduzida=True,
    )
    assert r["antecedencia_recomendada_min"] == 300


def test_trajeto_padrao_declarado_estimado():
    r = calcular_janela(**DIA_NORMAL)
    assert r["trajeto"]["minutos_base"] == 45
    assert r["trajeto"]["estimado"] is True
    r2 = calcular_janela(**DIA_NORMAL, trajeto_min=30)
    assert r2["trajeto"]["estimado"] is False


def test_voo_de_madrugada_cruza_a_vespera():
    r = calcular_janela(aeroporto="BSB", dia=date(2026, 12, 22), hora_voo=time(1, 0))
    assert r["chegada_data_hora"].startswith("2026-12-21T")
    assert r["saida_data_hora"] < r["chegada_data_hora"]


def test_decomposicao_soma_a_antecedencia():
    r = calcular_janela(**PICO_BSB, bagagem_despachada=True)
    soma = sum(i["minutos"] for i in r["decomposicao_antecedencia"])
    assert soma == r["antecedencia_recomendada_min"]


def test_resposta_carrega_fonte_e_aviso():
    r = calcular_janela(**PICO_BSB)
    assert r["versao_dados"] == "2026.12.15-1"
    assert "51 mil" in r["fonte_dor"]["descricao"]
    assert "não é recomendação oficial" in r["aviso"]


def test_pico_do_dia_endpoint_logico():
    r = pico_do_dia(date(2026, 12, 22))
    assert r["nivel"] == "pico_critico"
    assert r["fator"] == 1.9


def test_metodologia_transparente():
    m = metodologia()
    assert m["modelo"]["teto_min"] == 300
    assert "chuva" in m["modelo"]


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(aeroporto="XXX", dia=date(2026, 12, 22), hora_voo=time(10, 0)),
        dict(aeroporto="", dia=date(2026, 12, 22), hora_voo=time(10, 0)),
        dict(**PICO_BSB, tipo="regional"),
        dict(**PICO_BSB, chuva_mm=-1),
        dict(**PICO_BSB, chuva_mm=301),
        dict(**PICO_BSB, chuva_mm=float("nan")),
        dict(**PICO_BSB, trajeto_min=4),
        dict(**PICO_BSB, trajeto_min=601),
        dict(aeroporto="BSB", dia=date(1999, 1, 1), hora_voo=time(10, 0)),
    ],
)
def test_entrada_invalida_recusada(kwargs):
    with pytest.raises(EntradaInvalida):
        calcular_janela(**kwargs)
