"""Regressão ESP-11 (18/12/2026): fail-open por apelido de ambiente.

Antes, só o literal ``prod`` era reconhecido como produção:
``JANELA_ENV=production`` subia sem ``JANELA_API_KEY`` e com /docs
ligado. Agora vale allowlist com apelidos canonizados e ambiente
desconhecido recusando a subida (molde med-prazo-api/matricula-prazo-api).
"""

import pytest

from janela_embarque.config import Config

APELIDOS_PRODUCAO = ["prod", "production", "PRODUCTION", "producao", "produção", "prd", "live"]
APELIDOS_FORA_DE_DEV = ["test", "testing", "teste", "staging", "homologacao", "hml", "qa"]


@pytest.mark.parametrize("apelido", APELIDOS_PRODUCAO)
def test_apelido_de_producao_sem_chave_nao_sobe(monkeypatch, apelido):
    monkeypatch.setenv("JANELA_ENV", apelido)
    monkeypatch.delenv("JANELA_API_KEY", raising=False)
    monkeypatch.delenv("JANELA_DOCS", raising=False)
    with pytest.raises(RuntimeError, match="JANELA_API_KEY"):
        Config.do_ambiente()


@pytest.mark.parametrize("apelido", APELIDOS_PRODUCAO)
def test_apelido_de_producao_com_chave_nasce_sem_docs(monkeypatch, apelido):
    monkeypatch.setenv("JANELA_ENV", apelido)
    monkeypatch.setenv("JANELA_API_KEY", "chave-de-teste")
    monkeypatch.delenv("JANELA_DOCS", raising=False)
    cfg = Config.do_ambiente()
    assert cfg.ambiente == "prod"
    assert cfg.docs is False


def test_producao_docs_explicito_true_continua_desligado(monkeypatch):
    monkeypatch.setenv("JANELA_ENV", "production")
    monkeypatch.setenv("JANELA_API_KEY", "chave-de-teste")
    monkeypatch.setenv("JANELA_DOCS", "true")
    assert Config.do_ambiente().docs is False


@pytest.mark.parametrize("apelido", APELIDOS_FORA_DE_DEV)
def test_fora_de_dev_docs_desligado_mesmo_com_flag(monkeypatch, apelido):
    monkeypatch.setenv("JANELA_ENV", apelido)
    monkeypatch.delenv("JANELA_API_KEY", raising=False)
    monkeypatch.setenv("JANELA_DOCS", "true")
    assert Config.do_ambiente().docs is False


@pytest.mark.parametrize("desconhecido", ["prodution", "produçao", "", "qualquer-coisa"])
def test_ambiente_desconhecido_nao_sobe(monkeypatch, desconhecido):
    monkeypatch.setenv("JANELA_ENV", desconhecido)
    monkeypatch.setenv("JANELA_API_KEY", "chave-de-teste")
    with pytest.raises(RuntimeError, match="não é um ambiente conhecido"):
        Config.do_ambiente()


@pytest.mark.parametrize("apelido", ["dev", "development", "desenvolvimento", "local"])
def test_dev_explicito_mantem_docs_por_padrao(monkeypatch, apelido):
    monkeypatch.setenv("JANELA_ENV", apelido)
    monkeypatch.delenv("JANELA_API_KEY", raising=False)
    monkeypatch.delenv("JANELA_DOCS", raising=False)
    cfg = Config.do_ambiente()
    assert cfg.ambiente == "dev"
    assert cfg.docs is True


def test_construcao_direta_tambem_e_fail_closed():
    with pytest.raises(RuntimeError, match="JANELA_API_KEY"):
        Config(ambiente="production")
    with pytest.raises(RuntimeError, match="não é um ambiente conhecido"):
        Config(ambiente="prodution")
    cfg = Config(ambiente="PRODUCTION", api_key="chave-de-teste", docs=True)
    assert cfg.ambiente == "prod"
    assert cfg.docs is False
