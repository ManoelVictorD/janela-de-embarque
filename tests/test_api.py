"""API: endpoints, validação, headers, rate limit e fail-closed."""

import pytest
from fastapi.testclient import TestClient

from janela_embarque.app import create_app
from janela_embarque.config import Config

PEDIDO = {
    "aeroporto": "BSB",
    "data": "2026-12-22",
    "hora_voo": "10:30",
    "chuva_mm": 12,
    "trajeto_min": 50,
}


@pytest.fixture()
def cliente():
    return TestClient(create_app(Config()))


def test_health(cliente):
    r = cliente.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_raiz_lista_endpoints(cliente):
    corpo = cliente.get("/").json()
    assert corpo["nome"] == "janela-de-embarque"
    assert any("/v1/janela" in e for e in corpo["endpoints"])


def test_openapi_publicado():
    # Docs são opt-in explícito: Config() nasce com docs=False e em
    # prod o padrão também é desligado (15/12). Publicar o OpenAPI
    # exige docs=True deliberado, como aqui.
    cliente = TestClient(create_app(Config(docs=True)))
    resposta = cliente.get("/openapi.json")
    assert resposta.status_code == 200
    spec = resposta.json()
    assert "/v1/janela" in spec["paths"]
    assert "/v1/aeroportos" in spec["paths"]


def test_openapi_desligado_por_padrao_e_em_prod(monkeypatch):
    padrao = TestClient(create_app(Config()))
    assert padrao.get("/openapi.json").status_code == 404
    assert padrao.get("/docs").status_code == 404
    monkeypatch.setenv("JANELA_ENV", "prod")
    monkeypatch.setenv("JANELA_API_KEY", "chave-de-teste-prod")
    monkeypatch.delenv("JANELA_DOCS", raising=False)
    cfg_prod = Config.do_ambiente()
    assert cfg_prod.docs is False
    prod = TestClient(create_app(cfg_prod))
    assert prod.get("/openapi.json").status_code == 404
    monkeypatch.setenv("JANELA_ENV", "dev")
    monkeypatch.delenv("JANELA_API_KEY", raising=False)
    assert Config.do_ambiente().docs is True


def test_janela_get_no_pico(cliente):
    r = cliente.get("/v1/janela", params=PEDIDO)
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["chegar_ao_aeroporto_ate"] == "07:38"
    assert corpo["trajeto"]["minutos_ajustados"] == 75
    assert corpo["pico_do_dia"]["nivel"] == "pico_critico"


def test_janela_post_equivale_ao_get(cliente):
    get = cliente.get("/v1/janela", params=PEDIDO).json()
    post = cliente.post("/v1/janela", json=PEDIDO).json()
    assert get == post


def test_aeroportos_e_um_aeroporto(cliente):
    lista = cliente.get("/v1/aeroportos").json()
    assert len(lista["aeroportos"]) == 18
    um = cliente.get("/v1/aeroportos/gru").json()
    assert um["aeroporto"]["iata"] == "GRU"
    assert cliente.get("/v1/aeroportos/XXX").status_code == 404


def test_pico_e_metodologia(cliente):
    assert cliente.get("/v1/pico", params={"data": "2026-12-22"}).json()["fator"] == 1.9
    assert cliente.get("/v1/metodologia").json()["modelo"]["teto_min"] == 300


@pytest.mark.parametrize(
    "params",
    [
        {"aeroporto": "XXX", "data": "2026-12-22", "hora_voo": "10:30"},
        {"aeroporto": "BSB", "data": "22/12/2026", "hora_voo": "10:30"},
        {"aeroporto": "BSB", "data": "2026-12-22", "hora_voo": "25:99"},
        {"aeroporto": "BSB", "data": "2026-12-22", "hora_voo": "10:30", "tipo": "x"},
        {"aeroporto": "BSB", "data": "2026-12-22", "hora_voo": "10:30", "chuva_mm": -5},
        {"aeroporto": "BSB", "data": "2026-12-22"},
    ],
)
def test_janela_invalida_422(cliente, params):
    assert cliente.get("/v1/janela", params=params).status_code == 422


def test_post_json_invalido_422(cliente):
    r = cliente.post(
        "/v1/janela", content=b"{nao-e-json", headers={"Content-Type": "application/json"}
    )
    assert r.status_code == 422
    r2 = cliente.post("/v1/janela", json=["lista"])
    assert r2.status_code == 422
    r3 = cliente.post("/v1/janela", json={**PEDIDO, "bagagem_despachada": "sim"})
    assert r3.status_code == 422


def test_headers_de_seguranca(cliente):
    r = cliente.get("/health")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in r.headers["content-security-policy"]


def test_corpo_grande_413():
    cliente = TestClient(create_app(Config(max_body_bytes=1024)))
    r = cliente.post(
        "/v1/janela", content=b"x" * 2048, headers={"Content-Type": "application/json"}
    )
    assert r.status_code == 413


def test_rate_limit_429():
    cliente = TestClient(create_app(Config(rate_limit_por_minuto=3)))
    for _ in range(3):
        assert cliente.get("/v1/pico", params={"data": "2026-12-22"}).status_code == 200
    assert cliente.get("/v1/pico", params={"data": "2026-12-22"}).status_code == 429


def test_chave_exigida_quando_configurada():
    cliente = TestClient(create_app(Config(api_key="segredo-de-teste")))
    assert cliente.get("/v1/janela", params=PEDIDO).status_code == 401
    ok = cliente.get("/v1/janela", params=PEDIDO, headers={"X-API-Key": "segredo-de-teste"})
    assert ok.status_code == 200


def test_prod_sem_chave_nao_sobe(monkeypatch):
    monkeypatch.setenv("JANELA_ENV", "prod")
    monkeypatch.delenv("JANELA_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        Config.do_ambiente()


def test_erro_nao_ecoa_entrada(cliente):
    r = cliente.get("/v1/janela", params={**PEDIDO, "aeroporto": "<script>alert(1)</script>"})
    assert r.status_code == 422
    assert "<script>" not in r.text
