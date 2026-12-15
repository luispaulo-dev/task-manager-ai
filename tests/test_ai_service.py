from unittest.mock import Mock, patch

import pytest
import requests

from app.core.config import settings
from app.services import ai_service
from app.services.ai_service import AIUnavailableError, ask_ai


def _resposta(json_data):
    resp = Mock()
    resp.json.return_value = json_data
    resp.raise_for_status.return_value = None
    return resp


def test_ollama_responde(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "ollama")
    fake = _resposta({"message": {"content": "  resposta da IA  "}})
    with patch.object(ai_service.requests, "post", return_value=fake) as post:
        assert ask_ai("oi") == "resposta da IA"
    url = post.call_args.args[0]
    assert url.endswith("/api/chat")
    assert post.call_args.kwargs["timeout"] == settings.AI_TIMEOUT


def test_api_externa_responde(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "api")
    monkeypatch.setattr(settings, "AI_API_KEY", "chave-de-teste")
    fake = _resposta({"choices": [{"message": {"content": "ok"}}]})
    with patch.object(ai_service.requests, "post", return_value=fake) as post:
        assert ask_ai("oi") == "ok"
    assert post.call_args.kwargs["headers"]["Authorization"] == "Bearer chave-de-teste"


def test_api_sem_chave(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "api")
    monkeypatch.setattr(settings, "AI_API_KEY", "")
    with pytest.raises(AIUnavailableError):
        ask_ai("oi")


def test_ia_desligada(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "off")
    with pytest.raises(AIUnavailableError):
        ask_ai("oi")


def test_timeout_vira_erro_amigavel(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "ollama")
    with patch.object(
        ai_service.requests, "post", side_effect=requests.Timeout("demorou")
    ):
        with pytest.raises(AIUnavailableError):
            ask_ai("oi")


def test_conexao_recusada_vira_erro_amigavel(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "ollama")
    with patch.object(
        ai_service.requests,
        "post",
        side_effect=requests.ConnectionError("sem ollama"),
    ):
        with pytest.raises(AIUnavailableError):
            ask_ai("oi")
