"""Configuração por variável de ambiente (segredo nunca no código)."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _inteiro(nome: str, padrao: int, minimo: int, maximo: int) -> int:
    bruto = os.environ.get(nome, "").strip()
    if not bruto:
        return padrao
    try:
        valor = int(bruto)
    except ValueError:
        return padrao
    return max(minimo, min(maximo, valor))


@dataclass(frozen=True)
class Config:
    ambiente: str = "dev"
    api_key: str = ""
    rate_limit_por_minuto: int = 120
    max_body_bytes: int = 65_536
    docs: bool = False

    @classmethod
    def do_ambiente(cls) -> Config:
        ambiente = os.environ.get("JANELA_ENV", "dev").strip().lower()
        api_key = os.environ.get("JANELA_API_KEY", "").strip()
        if ambiente == "prod" and not api_key:
            raise RuntimeError(
                "JANELA_ENV=prod exige JANELA_API_KEY "
                "(fail-closed: API pública sem chave não sobe)."
            )
        return cls(
            ambiente=ambiente,
            api_key=api_key,
            rate_limit_por_minuto=_inteiro("JANELA_RATE_LIMIT_PER_MINUTE", 120, 1, 10_000),
            max_body_bytes=_inteiro("JANELA_MAX_BODY_BYTES", 65_536, 1_024, 1_048_576),
            # OpenAPI desligada em prod por padrão (15/12); JANELA_DOCS
            # explícito (true/false) sempre prevalece sobre o padrão.
            docs=(
                os.environ.get(
                    "JANELA_DOCS", "true" if ambiente != "prod" else "false"
                )
                .strip()
                .lower()
                == "true"
            ),
        )
