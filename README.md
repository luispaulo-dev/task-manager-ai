# Task Manager AI

API REST de gerenciamento de tarefas desenvolvida com **FastAPI**, **PostgreSQL** e **Docker**, com arquitetura em camadas (rotas → serviços → repositórios). A integração com IA está no roadmap e ainda não é uma funcionalidade entregue.

## Tecnologias

- **Python 3.11** / **FastAPI**
- **PostgreSQL** + **SQLAlchemy** (ORM)
- **Alembic** (migrações)
- **Pydantic** (validação de contratos)
- **Docker & Docker Compose**

## Arquitetura

```text
task-manager-ai/
├── alembic/              # Migrações de banco de dados
├── app/
│   ├── api/v1/           # Rotas do CRUD
│   ├── core/             # Configurações e variáveis de ambiente
│   ├── db/               # Sessão e conexão com o banco
│   ├── models/           # Modelos ORM (SQLAlchemy)
│   ├── repositories/     # Acesso aos dados
│   ├── schemas/          # Contratos Pydantic
│   ├── services/         # Regras de negócio
│   └── main.py           # Entrada da aplicação FastAPI
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/api/v1/tasks/` | Cria uma tarefa (201) |
| `GET` | `/api/v1/tasks/` | Lista tarefas (`skip`/`limit`) |
| `GET` | `/api/v1/tasks/{id}` | Busca uma tarefa |
| `PUT` | `/api/v1/tasks/{id}` | Atualiza uma tarefa |
| `DELETE` | `/api/v1/tasks/{id}` | Remove uma tarefa |

## Como executar

Pré-requisito: Docker com Docker Compose.

```bash
git clone https://github.com/luispaulo-dev/task-manager-ai.git
cd task-manager-ai
cp .env.example .env   # valores de desenvolvimento local; ajuste se quiser
docker compose up -d --build
docker compose exec web alembic upgrade head
```

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

## Roadmap

- [x] Infraestrutura com Docker e PostgreSQL
- [x] ORM e migrações com Alembic
- [x] Schemas e validação com Pydantic
- [x] CRUD completo de tarefas
- [ ] Integração com IA para análise inteligente de tarefas
- [ ] Testes automatizados
- [ ] Autenticação

## Autor

Desenvolvido por Luís Paulo Andrade Silva — [github.com/luispaulo-dev](https://github.com/luispaulo-dev)
