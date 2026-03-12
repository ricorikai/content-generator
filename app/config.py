from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = ""
    stability_api_key: str = ""
    replicate_api_token: str = ""
    output_dir: str = "outputs"

    class Config:
        env_file = ".env"


settings = Settings()
