"""Servico de IA opcional.

A IA e um bonus: sem Ollama rodando e sem chave de API, o restante
da aplicacao continua funcionando normalmente. Quem chama este servico
deve tratar AIUnavailableError e responder de forma amigavel.
"""

import requests

from app.core.config import settings


class AIUnavailableError(Exception):
    """IA desligada, nao configurada ou fora do ar."""


def _chat_ollama(prompt: str) -> str:
    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat"
    payload = {
        "model": settings.AI_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }
    response = requests.post(url, json=payload, timeout=settings.AI_TIMEOUT)
    response.raise_for_status()
    return response.json()["message"]["content"].strip()


def _chat_api(prompt: str) -> str:
    if not settings.AI_API_KEY:
        raise AIUnavailableError("AI_API_KEY nao configurada")
    url = f"{settings.AI_BASE_URL.rstrip('/')}/chat/completions"
    headers = {"Authorization": f"Bearer {settings.AI_API_KEY}"}
    payload = {
        "model": settings.AI_MODEL,
        "messages": [{"role": "user", "content": prompt}],
    }
    response = requests.post(
        url, json=payload, headers=headers, timeout=settings.AI_TIMEOUT
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def ask_ai(prompt: str) -> str:
    """Envia um prompt para a IA configurada e devolve o texto.

    Levanta AIUnavailableError se a IA estiver desligada ou inacessivel.
    """
    provider = settings.AI_PROVIDER.lower()
    if provider == "off":
        raise AIUnavailableError("IA desligada (AI_PROVIDER=off)")

    try:
        if provider == "api":
            return _chat_api(prompt)
        return _chat_ollama(prompt)
    except AIUnavailableError:
        raise
    except (requests.RequestException, KeyError, IndexError, ValueError) as exc:
        raise AIUnavailableError(f"IA indisponivel: {exc}") from exc
