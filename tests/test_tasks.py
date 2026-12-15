def criar_tarefa(client, title="Estudar FastAPI", description="Revisar rotas"):
    resposta = client.post(
        "/api/v1/tasks/",
        json={"title": title, "description": description},
    )
    assert resposta.status_code == 201
    return resposta.json()


def test_raiz_responde(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert "message" in resposta.json()


def test_criar_tarefa(client):
    tarefa = criar_tarefa(client)
    assert tarefa["id"] == 1
    assert tarefa["title"] == "Estudar FastAPI"
    assert tarefa["completed"] is False
    assert tarefa["created_at"]


def test_criar_tarefa_sem_titulo_da_erro(client):
    resposta = client.post("/api/v1/tasks/", json={"description": "sem título"})
    assert resposta.status_code == 422


def test_listar_tarefas_vazia(client):
    resposta = client.get("/api/v1/tasks/")
    assert resposta.status_code == 200
    assert resposta.json() == []


def test_listar_tarefas(client):
    criar_tarefa(client, title="Primeira")
    criar_tarefa(client, title="Segunda")

    resposta = client.get("/api/v1/tasks/")
    assert resposta.status_code == 200
    titulos = [tarefa["title"] for tarefa in resposta.json()]
    assert titulos == ["Primeira", "Segunda"]


def test_buscar_tarefa_por_id(client):
    criada = criar_tarefa(client)

    resposta = client.get(f"/api/v1/tasks/{criada['id']}")
    assert resposta.status_code == 200
    assert resposta.json()["title"] == criada["title"]


def test_buscar_tarefa_inexistente(client):
    resposta = client.get("/api/v1/tasks/999")
    assert resposta.status_code == 404


def test_atualizar_tarefa(client):
    criada = criar_tarefa(client)

    resposta = client.put(
        f"/api/v1/tasks/{criada['id']}",
        json={"title": "Estudar testes", "completed": True},
    )
    assert resposta.status_code == 200
    assert resposta.json()["title"] == "Estudar testes"
    assert resposta.json()["completed"] is True
    # A descrição não foi enviada, então continua a mesma.
    assert resposta.json()["description"] == "Revisar rotas"


def test_atualizar_tarefa_inexistente(client):
    resposta = client.put("/api/v1/tasks/999", json={"completed": True})
    assert resposta.status_code == 404


def test_remover_tarefa(client):
    criada = criar_tarefa(client)

    resposta = client.delete(f"/api/v1/tasks/{criada['id']}")
    assert resposta.status_code == 200

    resposta = client.get(f"/api/v1/tasks/{criada['id']}")
    assert resposta.status_code == 404


def test_remover_tarefa_inexistente(client):
    resposta = client.delete("/api/v1/tasks/999")
    assert resposta.status_code == 404
