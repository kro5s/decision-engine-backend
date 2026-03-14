from pydantic import PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    app_name: str = "DecisionEngine"
    app_version: str = "0.1.0"

    pg_host: str = "localhost"
    pg_port: int = 5432
    pg_user: str = "postgres"
    pg_password: str = ""
    pg_database: str = "decision_engine"

    model_config = SettingsConfigDict(env_file=".env")

    @computed_field
    @property
    def postgres_dsn(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=self.pg_user,
            password=self.pg_password or None,
            host=self.pg_host,
            port=self.pg_port,
            path=self.pg_database,
        )

    google_client_id: str = "56382449489-70qnlb2n1c6f0ca6pik6dtfsth51ueea.apps.googleusercontent.com"
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:5173/auth/login"

    jwt_secret: str = ""
    jwt_algorithm: str = "HS256"

    openrouter_api_key: str = ""
    openrouter_model: str = "openai/gpt-oss-120b:free"


config = Config()
