from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Task Manager AI"
    # Padrao apenas para desenvolvimento local via Docker Compose.
    # Em qualquer outro ambiente, defina DATABASE_URL no .env.
    DATABASE_URL: str = (
        "postgresql://postgres:task_manager_dev@db:5432/task_manager_db"
    )

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
