"""Encerramento gracioso da API (ESP-10, A187 em 28/12/2026).

Referência: Kubernetes, Termination of Pods. Ao receber SIGTERM ou
SIGINT, o uvicorn para de aceitar conexões novas e drena as que estão
em andamento; o prazo abaixo limita essa drenagem para o processo não
ficar preso além da janela de encerramento do orquestrador.
"""

from __future__ import annotations

PRAZO_DRENAGEM_S = 10


def opcoes_servidor(porta: int) -> dict:
    """Opções aprovadas do servidor local, com drenagem declarada."""
    if isinstance(porta, bool) or not isinstance(porta, int) or not 1 <= porta <= 65535:
        raise ValueError("porta fora da faixa 1 a 65535")
    return {
        "app": "janela_embarque.app:create_app",
        "factory": True,
        "host": "127.0.0.1",
        "port": porta,
        "timeout_graceful_shutdown": PRAZO_DRENAGEM_S,
    }
