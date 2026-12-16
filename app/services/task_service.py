import json
import re
import unicodedata

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.repositories.task_repository import TaskRepository
from app.schemas.task import (
    TaskCreate,
    TaskSuggestionResponse,
    TaskUpdate,
    TaskResponse,
)
from app.services.ai_service import AIUnavailableError, ask_ai


class TaskService:
    def __init__(self, db: Session):
        self.repository = TaskRepository(db)

    def create_task(self, task_data: TaskCreate) -> TaskResponse:
        return self.repository.create(task_data)

    def get_task(self, task_id: int) -> TaskResponse:
        task = self.repository.get_by_id(task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tarefa com ID {task_id} não encontrada."
            )
        return task

    def list_tasks(self, skip: int = 0, limit: int = 100) -> List[TaskResponse]:
        return self.repository.get_all(skip=skip, limit=limit)

    def update_task(self, task_id: int, task_data: TaskUpdate) -> TaskResponse:
        db_task = self.repository.get_by_id(task_id)
        if not db_task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tarefa com ID {task_id} não encontrada."
            )
        return self.repository.update(db_task, task_data)

    def delete_task(self, task_id: int) -> dict:
        db_task = self.repository.get_by_id(task_id)
        if not db_task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tarefa com ID {task_id} não encontrada."
            )
        self.repository.delete(db_task)
        return {"message": f"Tarefa {task_id} removida com sucesso."}

    def suggest_task(self, task_id: int) -> TaskSuggestionResponse:
        task = self.get_task(task_id)
        prompt = (
            "Analise a tarefa abaixo e sugira uma prioridade e uma categoria.\n"
            f"Titulo: {task.title}\n"
            f"Descricao: {task.description or 'sem descricao'}\n\n"
            "Responda apenas com um JSON neste formato, sem texto fora dele:\n"
            '{"priority": "alta, media ou baixa", "category": "categoria curta", '
            '"reason": "motivo em uma frase"}'
        )
        try:
            resposta = ask_ai(prompt)
        except AIUnavailableError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="IA indisponível no momento. O restante da API segue normal.",
            )

        # A IA as vezes envolve o JSON em texto ou cerca de codigo.
        trecho = re.search(r"\{.*\}", resposta, re.DOTALL)
        try:
            dados = json.loads(trecho.group()) if trecho else {}
        except ValueError:
            dados = {}

        priority = _sem_acento(str(dados.get("priority", "")))
        category = str(dados.get("category", "")).strip()
        if priority not in ("alta", "media", "baixa") or not category:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="A IA retornou uma sugestão inválida. Tente de novo.",
            )

        return TaskSuggestionResponse(
            task_id=task.id,
            priority=priority,
            category=category,
            reason=str(dados.get("reason", "")).strip(),
        )


def _sem_acento(texto: str) -> str:
    normalizado = unicodedata.normalize("NFKD", texto.strip().lower())
    return "".join(c for c in normalizado if not unicodedata.combining(c))

