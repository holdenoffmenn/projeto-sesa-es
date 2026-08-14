"""Configuração do MVP.

Autenticação do Gemini (em ordem de preferência):
1. ``GOOGLE_API_KEY`` — Google AI Studio (ideal para Streamlit Cloud)
2. Vertex AI + Application Default Credentials (``gcloud auth application-default login``)
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field, SecretStr, field_validator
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

    # Google AI Studio — se preenchida, desliga Vertex e usa a API key.
    google_api_key: SecretStr | None = Field(default=None, validation_alias="GOOGLE_API_KEY")

    # Força Vertex mesmo com key (raro); default: auto (key → API Studio).
    use_vertex_ai: bool | None = Field(default=None, validation_alias="USE_VERTEX_AI")

    ckan_base_url: str = Field(
        default="https://dados.es.gov.br",
        validation_alias="CKAN_BASE_URL",
    )
    ckan_timeout_s: float = 45.0
    http_user_agent: str = "SESA-OpenData-Assistant/0.1 (+pesquisa-dados-publicos)"

    # Limite de linhas puxadas do datastore por chamada (sem espelhar a base).
    datastore_max_rows: int = 32_000

    @field_validator("google_api_key", mode="before")
    @classmethod
    def _empty_key_as_none(cls, value: object) -> object:
        if value is None:
            return None
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @property
    def uses_vertex_ai(self) -> bool:
        """True = Vertex + ADC; False = Google AI Studio (API key)."""
        if self.use_vertex_ai is not None:
            return self.use_vertex_ai
        return self.google_api_key is None

    def require_google_api_key(self) -> str:
        if self.google_api_key is None:
            raise RuntimeError(
                "GOOGLE_API_KEY não configurada. Defina no .env ou em "
                "Streamlit Secrets (Settings → Secrets)."
            )
        return self.google_api_key.get_secret_value()


@lru_cache
def get_settings() -> Settings:
    return Settings()


def clear_settings_cache() -> None:
    """Útil após hidratar secrets do Streamlit em os.environ."""
    get_settings.cache_clear()
