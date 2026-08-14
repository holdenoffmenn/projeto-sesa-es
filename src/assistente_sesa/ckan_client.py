"""Cliente CKAN — consultas ao vivo, sem persistir bases."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import Any

import httpx

from assistente_sesa.config import Settings, get_settings

logger = logging.getLogger(__name__)


class CkanError(RuntimeError):
    """Falha ao consultar o portal CKAN."""


class CkanClient:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def _client(self) -> httpx.Client:
        import os

        # Por padrão não herda HTTP_PROXY do ambiente (sandbox/dev).
        # Em rede corporativa: export CKAN_TRUST_ENV=true
        trust_env = os.getenv("CKAN_TRUST_ENV", "false").lower() in {"1", "true", "yes"}
        return httpx.Client(
            base_url=self.settings.ckan_base_url,
            timeout=self.settings.ckan_timeout_s,
            headers={"User-Agent": self.settings.http_user_agent},
            follow_redirects=True,
            trust_env=trust_env,
        )

    def datastore_search(
        self,
        resource_id: str,
        *,
        filters: dict[str, Any] | None = None,
        limit: int | None = None,
        offset: int = 0,
        sort: str | None = None,
    ) -> dict[str, Any]:
        """GET /api/3/action/datastore_search — retorna records + metadados da consulta."""
        params: dict[str, Any] = {
            "resource_id": resource_id,
            "limit": min(limit or self.settings.datastore_max_rows, self.settings.datastore_max_rows),
            "offset": offset,
        }
        if filters:
            # CKAN espera JSON no querystring; httpx serializa dict como str feia —
            # usamos json.dumps via parâmetro explícito.
            import json

            params["filters"] = json.dumps(filters, ensure_ascii=False)
        if sort:
            params["sort"] = sort

        consulted_at = datetime.now(UTC).isoformat()
        with self._client() as client:
            response = client.get("/api/3/action/datastore_search", params=params)
            response.raise_for_status()
            payload = response.json()

        if not payload.get("success"):
            raise CkanError(f"CKAN retornou success=false: {payload}")

        result = payload["result"]
        return {
            "resource_id": resource_id,
            "consulted_at": consulted_at,
            "total": result.get("total"),
            "fields": [f.get("id") for f in result.get("fields", [])],
            "records": result.get("records", []),
            "source_url": f"{self.settings.ckan_base_url}/dataset/_/resource/{resource_id}",
        }

    def datastore_search_sql(self, sql: str) -> dict[str, Any]:
        """Consulta SQL read-only do datastore (quando habilitada no portal)."""
        consulted_at = datetime.now(UTC).isoformat()
        with self._client() as client:
            response = client.get(
                "/api/3/action/datastore_search_sql",
                params={"sql": sql},
            )
            response.raise_for_status()
            payload = response.json()
        if not payload.get("success"):
            raise CkanError(f"CKAN SQL falhou: {payload}")
        result = payload["result"]
        return {
            "consulted_at": consulted_at,
            "fields": [f.get("id") for f in result.get("fields", [])],
            "records": result.get("records", []),
            "sql": sql,
        }


def fetch_all_records(resource_id: str, *, page_size: int = 32000) -> dict[str, Any]:
    """Pagina o datastore até esgotar (séries SESA são pequenas; COVID casos NÃO usar aqui)."""
    client = CkanClient()
    first = client.datastore_search(resource_id, limit=page_size, offset=0)
    records = list(first["records"])
    total = int(first.get("total") or len(records))
    offset = len(records)
    while offset < total and offset < client.settings.datastore_max_rows:
        page = client.datastore_search(resource_id, limit=page_size, offset=offset)
        batch = page["records"]
        if not batch:
            break
        records.extend(batch)
        offset += len(batch)
    return {
        **first,
        "records": records,
        "total": total,
        "fetched": len(records),
    }
