"""CLI: aeroportos, janela, metodologia e erros."""

import json

from janela_embarque.cli import main


def test_cli_aeroportos(capsys):
    assert main(["aeroportos"]) == 0
    saida = capsys.readouterr().out
    assert "BSB" in saida and "GRU" in saida


def test_cli_janela_texto(capsys):
    codigo = main(
        [
            "janela",
            "--aeroporto",
            "BSB",
            "--data",
            "2026-12-22",
            "--hora-voo",
            "10:30",
            "--chuva-mm",
            "12",
            "--trajeto-min",
            "50",
        ]
    )
    assert codigo == 0
    saida = capsys.readouterr().out
    assert "07:38" in saida
    assert "não é recomendação oficial" in saida


def test_cli_janela_json(capsys):
    assert (
        main(
            [
                "janela",
                "--aeroporto",
                "BSB",
                "--data",
                "2026-12-22",
                "--hora-voo",
                "10:30",
                "--json",
            ]
        )
        == 0
    )
    corpo = json.loads(capsys.readouterr().out)
    assert corpo["antecedencia_recomendada_min"] == 172


def test_cli_metodologia(capsys):
    assert main(["metodologia"]) == 0
    assert "modelo" in json.loads(capsys.readouterr().out)


def test_cli_erro_retorna_2(capsys):
    assert (
        main(["janela", "--aeroporto", "XXX", "--data", "2026-12-22", "--hora-voo", "10:30"]) == 2
    )
    assert "Erro" in capsys.readouterr().err
