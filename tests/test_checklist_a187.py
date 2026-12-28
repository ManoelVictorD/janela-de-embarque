"""ESP-14 QA (A187, 28/12/2026): teste baseado em lista de verificação.

ISTQB CTFL v4.0, seção 4.4.3. Regra central: janela de chegada e
encerramento gracioso da API. Lista: pico exige mais antecedência que o
dia normal; hora de chegada fecha com a antecedência; trajeto desloca a
saída de casa; aeroporto fora da base é recusado; opções do servidor
declaram drenagem com prazo; porta inválida é recusada antes de subir.
Cobertura declarada: 6 itens da lista, todos exercitados abaixo.
"""

from datetime import date, time

import pytest

from janela_embarque.cli import main
from janela_embarque.core.janela import EntradaInvalida, calcular_janela
from janela_embarque.encerramento import PRAZO_DRENAGEM_S, opcoes_servidor

PICO = dict(aeroporto="BSB", dia=date(2026, 12, 22), hora_voo=time(10, 30))
NORMAL = dict(aeroporto="BSB", dia=date(2026, 11, 10), hora_voo=time(10, 30))


def test_lista_de_verificacao_da_janela_e_da_drenagem():
    pico = calcular_janela(**PICO, trajeto_min=50)
    normal = calcular_janela(**NORMAL)
    assert pico["antecedencia_recomendada_min"] > normal["antecedencia_recomendada_min"]
    assert pico["chegar_ao_aeroporto_ate"] == "07:38"
    assert pico["sair_de_casa_ate"] == "06:38"
    with pytest.raises(EntradaInvalida):
        calcular_janela(aeroporto="XXX", dia=date(2026, 12, 22), hora_voo=time(10, 30))
    opcoes = opcoes_servidor(8000)
    assert opcoes["timeout_graceful_shutdown"] == PRAZO_DRENAGEM_S == 10
    assert opcoes["host"] == "127.0.0.1" and opcoes["factory"] is True
    with pytest.raises(ValueError):
        opcoes_servidor(0)


def test_cli_servidor_usa_drenagem_e_recusa_porta_invalida(monkeypatch):
    import sys
    import types

    chamadas = {}
    falso = types.SimpleNamespace(run=lambda **kw: chamadas.update(kw))
    monkeypatch.setitem(sys.modules, "uvicorn", falso)
    assert main(["servidor", "--porta", "8123"]) == 0
    assert chamadas["timeout_graceful_shutdown"] == PRAZO_DRENAGEM_S
    assert chamadas["port"] == 8123
    assert main(["servidor", "--porta", "0"]) == 2
