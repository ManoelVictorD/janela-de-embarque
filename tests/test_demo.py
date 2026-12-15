"""Demo estática: CSP, sem recursos externos, dados consistentes (A39)."""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DEMO = RAIZ / "demo"


def _ler(nome):
    return (DEMO / nome).read_text(encoding="utf-8")


def test_demo_sem_http_externo():
    for nome in ("index.html", "app.js", "styles.css"):
        assert "http://" not in _ler(nome)
    assert 'src="http' not in _ler("index.html")
    assert 'href="http' not in _ler("index.html").replace(
        "https://github.com/ManoelVictorD/janela-de-embarque", ""
    )


def test_demo_csp_sem_frame_ancestors_na_meta():
    html = _ler("index.html")
    assert "Content-Security-Policy" in html
    assert "frame-ancestors" not in html


def test_demo_sem_console():
    assert "console." not in _ler("app.js")
    assert "console." not in _ler("index.html")


def test_demo_identidade_propria():
    css = _ler("styles.css")
    assert "E4572E" in css  # coral próprio
    assert "166534" not in css  # não é a paleta do modelo
    assert "00D4B8" not in css  # não é a paleta Armadaine


def test_demo_dados_consistentes_com_a_base():
    demo = json.loads(_ler("demo-data.json"))
    base = json.loads((RAIZ / "data" / "aeroportos.json").read_text(encoding="utf-8"))
    assert demo["aeroportos"] == base["aeroportos"]
    assert demo["versao_dados"] == base["versao_dados"]


def test_demo_espelha_o_motor():
    js = _ler("app.js")
    for trecho in (
        "1.9",
        "pico máximo registrado (22/12)",
        "fatorChuva",
        "textContent",
        "demo-data.json",
    ):
        assert trecho in js
    assert "innerHTML" not in js


def test_security_txt_presente():
    txt = (DEMO / ".well-known" / "security.txt").read_text(encoding="utf-8")
    assert "Contact:" in txt and "Expires:" in txt
