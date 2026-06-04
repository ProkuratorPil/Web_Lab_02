from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    DB_USER: str = "student"
    DB_PASSWORD: str = "student_secure_password"
    DB_NAME: str = "wp_labs"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432

    # Application
    PORT: int = 4200
    NODE_ENV: str = "development"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    class Config:
        env_file = ".env"


settings = Settings()