"""Dados embarcados, versionados e editáveis (``data/aeroportos.json``).

Natureza declarada: estimativa. O único fato externo é a dor registrada
no próprio arquivo (pico de dezembro; Brasília com cerca de 1,5 milhão
de passageiros no mês e pico de cerca de 51 mil em 22/12). Todo o resto
é parâmetro do modelo, editável sem tocar no código.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

_CACHE: dict[str, Any] | None = None


def _caminho_dados() -> Path:
    explicito = os.environ.get("JANELA_DADOS", "").strip()
    if explicito:
        return Path(explicito)
    # src/janela_embarque/core/dados.py -> raiz do repo / data
    return Path(__file__).resolve().parents[3] / "data" / "aeroportos.json"


def carregar_dados() -> dict[str, Any]:
    """Lê e valida minimamente o arquivo de dados (cache em memória)."""
    global _CACHE
    if _CACHE is None:
        bruto = json.loads(_caminho_dados().read_text(encoding="utf-8"))
        if not isinstance(bruto, dict) or not isinstance(bruto.get("aeroportos"), list):
            raise ValueError("data/aeroportos.json inválido: falta a lista 'aeroportos'")
        vistos: set[str] = set()
        for item in bruto["aeroportos"]:
            iata = str(item.get("iata", "")).upper()
            if len(iata) != 3 or not iata.isalpha() or iata in vistos:
                raise ValueError(f"aeroporto inválido ou duplicado: {iata!r}")
            vistos.add(iata)
        _CACHE = bruto
    return _CACHE


def aeroportos() -> list[dict[str, Any]]:
    return list(carregar_dados()["aeroportos"])


def buscar_aeroporto(iata: str) -> dict[str, Any] | None:
    codigo = (iata or "").strip().upper()
    for item in aeroportos():
        if item["iata"] == codigo:
            return item
    return None


def metadados() -> dict[str, Any]:
    dados = carregar_dados()
    return {
        "versao_dados": dados.get("versao_dados"),
        "atualizado_em": dados.get("atualizado_em"),
        "natureza": dados.get("natureza"),
        "fonte_dor": dados.get("fonte_dor"),
        "metodologia_resumo": dados.get("metodologia_resumo"),
        "total_aeroportos": len(aeroportos()),
    }
