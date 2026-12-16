"""Regressões design 16/12/2026 (janela-de-embarque).

1. Overflow horizontal em todos os tamanhos (desktop +541px, tablet
   +1196px, mobile +389px): o <main> em grid sem coluna definida
   esticava pelo min-content do <pre> JSON e do formulário.
2. Data mm/dd/yyyy e hora AM/PM (locale do navegador) em produto pt-BR.
3. Matriz registrou "dataset não carrega + JSON {} vazio": na captura
   com JS o dataset carrega e calcula; o {} inicial é o estado pré-JS —
   o resultado pré-calculado do cenário padrão entra no HTML.
"""

from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "demo"


def test_main_grid_com_coluna_minmax_zero():
    css = (DEMO / "styles.css").read_text(encoding="utf-8")
    assert "grid-template-columns: minmax(0, 1fr)" in css
    assert "minmax(min(180px, 100%), 1fr)" in css


def test_data_e_hora_ptbr_sem_input_nativo():
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    assert 'type="date"' not in html
    assert 'type="time"' not in html
    assert 'placeholder="dd/mm/aaaa"' in html
    assert 'placeholder="hh:mm"' in html
    js = (DEMO / "app.js").read_text(encoding="utf-8")
    assert "function isoDeBr" in js and "function horaValida" in js
