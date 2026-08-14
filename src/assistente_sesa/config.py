"""Configuração do MVP — autenticação via Application Default Credentials (gcloud)."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    gcp_project: str = Field(default="codeiard", validation_alias="GCP_PROJECT")
    gcp_location: str = Field(default="us-central1", validation_alias="GCP_LOCATION")
    gemini_model: str = Field(default="gemini-2.5-flash", validation_alias="GEMINI_MODEL")

    ckan_base_url: str = Field(
        default="https://dados.es.gov.br",
        validation_alias="CKAN_BASE_URL",
    )
    ckan_timeout_s: float = 45.0
    http_user_agent: str = "SESA-OpenData-Assistant/0.1 (+pesquisa-dados-publicos)"

    # Limite de linhas puxadas do datastore por chamada (sem espelhar a base).
    datastore_max_rows: int = 32_000


@lru_cache
def get_settings() -> Settings:
    return Settings()
