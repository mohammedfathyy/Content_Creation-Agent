from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    revision_threshold: float = Field(...)
    approval_threshold: float = Field(...)
    no_keywords: int = Field(...)
    score_th: float = Field(...)
    max_results_per_query: int = Field(...)
    min_word_count: int = Field(...)
    max_delegations: int = Field(...)

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()