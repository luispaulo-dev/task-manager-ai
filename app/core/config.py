from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Task Manager AI"
    # Padrao apenas para desenvolvimento local via Docker Compose.
    # Em qualquer outro ambiente, defina DATABASE_URL no .env.
    DATABASE_URL: str = (
        "postgresql://postgres:task_manager_dev@db:5432/task_manager_db"
    )

    # IA opcional: "ollama" (local), "api" (externa compativel com
    # OpenAI) ou "off". Sem IA, o CRUD funciona normalmente.
    AI_PROVIDER: str = "ollama"
    AI_MODEL: str = "llama3.2:3b"
    AI_TIMEOUT: float = 30.0
    OLLAMA_BASE_URL: str = "http://ollama:11434"
    AI_BASE_URL: str = "https://api.openai.com/v1"
    AI_API_KEY: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
