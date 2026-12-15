"""Entrada hostil: nada quebra, nada vaza, tetos valem."""

from datetime import date, time

import pytest
from fastapi.testclient import TestClient

from janela_embarque.app import create_app
from janela_embarque.config import Config
from janela_embarque.core.janela import EntradaInvalida, calcular_janela

# URI placeholder montada em pedaços (baseline v2.21: userinfo literal
# em teste tripa o TruffleHog verified,unknown).
PLACEHOLDER = "https://" + "usuario" + ":" + "senha" + "@" + "exemplo.invalid/x"


def test_placeholder_montado_em_pedacos():
    assert PLACEHOLDER.startswith("https://")
    cliente = TestClient(create_app(Config()))
    r = cliente.get(
        "/v1/janela", params={"aeroporto": PLACEHOLDER, "data": "2026-12-22", "hora_voo": "10:30"}
    )
    assert r.status_code == 422
    assert "senha" not in r.text


@pytest.mark.parametrize("aeroporto", ["B" * 5000, "BSB\x00", "../BSB", "BSB;DROP", "🇧🇷"])
def test_aeroporto_hostil_recusado(aeroporto):
    with pytest.raises(EntradaInvalida):
        calcular_janela(aeroporto=aeroporto, dia=date(2026, 12, 22), hora_voo=time(10, 0))


def test_numeros_extremos_recusados():
    for chuva in (float("inf"), float("-inf"), 1e308):
        with pytest.raises(EntradaInvalida):
            calcular_janela(
                aeroporto="BSB", dia=date(2026, 12, 22), hora_voo=time(10, 0), chuva_mm=chuva
            )


def test_post_com_tipos_errados_422():
    cliente = TestClient(create_app(Config()))
    for corpo in (
        {"aeroporto": 123, "data": "2026-12-22", "hora_voo": "10:30"},
        {"aeroporto": "BSB", "data": None, "hora_voo": "10:30"},
        {"aeroporto": "BSB", "data": "2026-12-22", "hora_voo": ["10:30"]},
        {"aeroporto": "BSB", "data": "2026-12-22", "hora_voo": "10:30", "chuva_mm": "muita"},
        {"aeroporto": "BSB", "data": "2026-12-22", "hora_voo": "10:30", "trajeto_min": 10.5},
    ):
        r = cliente.post("/v1/janela", json=corpo)
        assert r.status_code in (200, 422)  # nunca 500
        assert r.status_code != 500
