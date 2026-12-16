from unittest.mock import patch

from app.services import task_service
from app.services.ai_service import AIUnavailableError


def criar_tarefa(client):
    resposta = client.post(
        "/api/v1/tasks/",
        json={"title": "Pagar boleto", "description": "Vence amanhã"},
    )
    assert resposta.status_code == 201
    return resposta.json()


def test_sugerir_prioridade_e_categoria(client):
    tarefa = criar_tarefa(client)
    resposta_ia = (
        '{"priority": "alta", "category": "financeiro", '
        '"reason": "O boleto vence amanhã."}'
    )
    with patch.object(task_service, "ask_ai", return_value=resposta_ia) as ask:
        resposta = client.post(f"/api/v1/tasks/{tarefa['id']}/suggest")

    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["task_id"] == tarefa["id"]
    assert dados["priority"] == "alta"
    assert dados["category"] == "financeiro"
    assert dados["reason"] == "O boleto vence amanhã."
    # O prompt leva título e descrição da tarefa.
    prompt = ask.call_args.args[0]
    assert "Pagar boleto" in prompt
    assert "Vence amanhã" in prompt


def test_sugerir_aceita_json_com_texto_ao_redor(client):
    tarefa = criar_tarefa(client)
    resposta_ia = (
        "Claro! ```json\n"
        '{"priority": "média", "category": "estudos"}\n'
        "```"
    )
    with patch.object(task_service, "ask_ai", return_value=resposta_ia):
        resposta = client.post(f"/api/v1/tasks/{tarefa['id']}/suggest")

    assert resposta.status_code == 200
    assert resposta.json()["priority"] == "media"
    assert resposta.json()["category"] == "estudos"
    assert resposta.json()["reason"] == ""


def test_sugerir_tarefa_inexistente(client):
    with patch.object(task_service, "ask_ai") as ask:
        resposta = client.post("/api/v1/tasks/999/suggest")

    assert resposta.status_code == 404
    ask.assert_not_called()


def test_sugerir_sem_ia_da_erro_amigavel(client):
    tarefa = criar_tarefa(client)
    with patch.object(
        task_service, "ask_ai", side_effect=AIUnavailableError("sem ollama")
    ):
        resposta = client.post(f"/api/v1/tasks/{tarefa['id']}/suggest")

    assert resposta.status_code == 503
    assert "IA indisponível" in resposta.json()["detail"]
    # O CRUD continua funcionando sem IA.
    assert client.get("/api/v1/tasks/").status_code == 200


def test_sugerir_resposta_invalida_da_erro(client):
    tarefa = criar_tarefa(client)
    with patch.object(task_service, "ask_ai", return_value="não sei dizer"):
        resposta = client.post(f"/api/v1/tasks/{tarefa['id']}/suggest")

    assert resposta.status_code == 502
