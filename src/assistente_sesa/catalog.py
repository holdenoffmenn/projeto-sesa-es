"""Catálogo estático dos recursos CKAN consultáveis ao vivo (validado 13/08/2026)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

DatasetKind = Literal["agravo", "leitos", "hemoes", "covid_contratos", "covid_casos"]


@dataclass(frozen=True, slots=True)
class ResourceSpec:
    kind: DatasetKind
    name: str
    resource_id: str
    package_url: str
    description: str
    aliases: tuple[str, ...] = ()


PACKAGE_AGRAVOS = "https://dados.es.gov.br/dataset/doencas-e-agravos-de-notificacao"
PACKAGE_LEITOS = "https://dados.es.gov.br/dataset/regulacao-de-leitos"
PACKAGE_HEMOES = "https://dados.es.gov.br/dataset/estoque-de-sangue-hemoes"
PACKAGE_COVID = "https://dados.es.gov.br/dataset/dados-sobre-pandemia-covid-19"

# resource_ids confirmados via API CKAN (organização SESA).
AGRAVO_RESOURCES: dict[str, ResourceSpec] = {
    "dengue": ResourceSpec(
        kind="agravo",
        name="Dengue",
        resource_id="2aa339ae-b1b3-437f-b1d4-cc00239fbbbe",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de dengue (estado).",
        aliases=("dengue",),
    ),
    "chikungunya": ResourceSpec(
        kind="agravo",
        name="Chikungunya",
        resource_id="271fdb67-bace-48fa-8100-f17d96cc8e65",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de chikungunya (estado).",
        aliases=("chik", "chikungunya"),
    ),
    "zika": ResourceSpec(
        kind="agravo",
        name="Zika",
        resource_id="f1ad3405-c4ea-495b-935e-b9a889cb4915",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de zika (estado).",
        aliases=("zika", "zika virus"),
    ),
    "tuberculose": ResourceSpec(
        kind="agravo",
        name="Tuberculose",
        resource_id="d2eaffe2-513b-48d3-aa9e-527cf92b9e94",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de tuberculose (estado).",
        aliases=("tb", "tuberculose"),
    ),
    "leptospirose": ResourceSpec(
        kind="agravo",
        name="Leptospirose",
        resource_id="77da12be-cfb1-45e2-8344-cda6ef4c4b95",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de leptospirose (estado).",
        aliases=("lepto", "leptospirose"),
    ),
    "covid_agravo": ResourceSpec(
        kind="agravo",
        name="COVID-19 (agravo de notificação)",
        resource_id="94c4d756-0a1b-4868-a416-83f15477b029",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de COVID-19 no dataset de agravos.",
        aliases=("covid", "covid-19", "coronavirus", "coronavírus"),
    ),
    "sifilis_adquirida": ResourceSpec(
        kind="agravo",
        name="Sífilis Adquirida",
        resource_id="2485c169-145d-471d-af8c-f5e20ff97953",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de sífilis adquirida.",
        aliases=("sifilis", "sífilis", "sifilis adquirida"),
    ),
    "sifilis_gestante": ResourceSpec(
        kind="agravo",
        name="Sífilis em Gestante",
        resource_id="6d0777c3-2b59-4b1a-b3ec-5c20ea8f1886",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de sífilis em gestante.",
        aliases=(
            "sifilis gestante",
            "sífilis gestante",
            "sifilis em gestante",
            "sífilis em gestante",
        ),
    ),
    "hanseniase": ResourceSpec(
        kind="agravo",
        name="Hanseníase",
        resource_id="d59d219f-8774-4584-8cd0-4d3dedbee07b",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de hanseníase.",
        aliases=("hanseniase", "hanseníase"),
    ),
    "hepatites": ResourceSpec(
        kind="agravo",
        name="Hepatites Virais",
        resource_id="d970d3bc-5ac1-43bc-bc00-b7a7d31422af",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de hepatites virais.",
        aliases=("hepatite", "hepatites"),
    ),
    "violencia": ResourceSpec(
        kind="agravo",
        name="Violência Interpessoal/Autoprovocada",
        resource_id="87e9f4fe-7bbd-4565-9122-d200937673d3",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de violência.",
        aliases=("violencia", "violência"),
    ),
    "aids_adulto": ResourceSpec(
        kind="agravo",
        name="Aids Adulto",
        resource_id="f8811aef-a217-4cd9-a3a8-b662a18ad1cd",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de aids em adultos.",
        aliases=("aids", "hiv adulto"),
    ),
    "coqueluche": ResourceSpec(
        kind="agravo",
        name="Coqueluche",
        resource_id="76eabbeb-94c7-4cc7-889a-ef0da0cdea7f",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de coqueluche.",
        aliases=("coqueluche",),
    ),
    "varicela": ResourceSpec(
        kind="agravo",
        name="Varicela",
        resource_id="43fe649d-5e81-4953-83d5-48610e4f0620",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de varicela.",
        aliases=("varicela", "catapora"),
    ),
    "meningites": ResourceSpec(
        kind="agravo",
        name="Meningites",
        resource_id="92257c65-bbf4-4ea2-aaa2-7115bd4202a3",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de meningites.",
        aliases=("meningite", "meningites"),
    ),
    "mpox": ResourceSpec(
        kind="agravo",
        name="Monkeypox / Mpox",
        resource_id="5b238c82-91a9-43fd-a621-b236bd08db5c",
        package_url=PACKAGE_AGRAVOS,
        description="Notificações mensais de mpox.",
        aliases=("mpox", "monkeypox"),
    ),
}

LEITOS_RESOURCES: dict[str, ResourceSpec] = {
    "solicitacoes": ResourceSpec(
        kind="leitos",
        name="Solicitações de Leitos",
        resource_id="c2b4993f-d4ba-4d01-9baf-ac9c3346ac03",
        package_url=PACKAGE_LEITOS,
        description="Total mensal de solicitações de leitos hospitalares.",
        aliases=("solicitacoes", "solicitações", "pedidos de leito"),
    ),
    "internacoes": ResourceSpec(
        kind="leitos",
        name="Internações Reguladas",
        resource_id="4d84ab6d-576b-4855-9956-9a974dfa1648",
        package_url=PACKAGE_LEITOS,
        description="Total mensal de internações reguladas.",
        aliases=("internacoes", "internações", "internacoes reguladas"),
    ),
    "tempo_fila": ResourceSpec(
        kind="leitos",
        name="Tempo Médio em Fila",
        resource_id="42579625-7cab-44f2-a940-350556d1932c",
        package_url=PACKAGE_LEITOS,
        description="Tempo médio (horas) de espera por leito.",
        aliases=("tempo", "fila", "espera", "tempo medio", "tempo médio"),
    ),
}

HEMOES_RESOURCE = ResourceSpec(
    kind="hemoes",
    name="Estoque de Sangue HEMOES",
    resource_id="d73f9335-f454-4d1a-bfba-51ed2dac9cb6",
    package_url=PACKAGE_HEMOES,
    description="Status diário por tipagem (Crítico / Alerta / Estável).",
    aliases=("sangue", "hemoes", "estoque de sangue"),
)

COVID_CONTRACT_RESOURCES: dict[str, ResourceSpec] = {
    "contratos": ResourceSpec(
        kind="covid_contratos",
        name="Contratos Emergenciais COVID-19",
        resource_id="2eb3505a-6d70-4417-91b9-3471f46f2b3f",
        package_url=PACKAGE_COVID,
        description="Contratos emergenciais da pandemia.",
        aliases=("contratos", "contrato covid"),
    ),
    "alteracoes": ResourceSpec(
        kind="covid_contratos",
        name="Alterações de Contratos COVID-19",
        resource_id="174bc01f-e133-457d-88e3-29d39759f0ad",
        package_url=PACKAGE_COVID,
        description="Aditivos e alterações contratuais.",
        aliases=("alteracoes", "aditivos"),
    ),
    "execucao": ResourceSpec(
        kind="covid_contratos",
        name="Execução de Contratos COVID-19",
        resource_id="8dc040f8-e710-414a-b333-0e18e86c4427",
        package_url=PACKAGE_COVID,
        description="Empenhos, liquidados e pagos.",
        aliases=("execucao", "execução", "empenho"),
    ),
}


def _fold(text: str) -> str:
    """Lowercase sem acentos para matching estável."""
    import unicodedata

    normalized = unicodedata.normalize("NFKD", text.strip().lower())
    return "".join(c for c in normalized if not unicodedata.combining(c))


def resolve_agravo_key(text: str) -> str | None:
    """Mapeia texto livre para a chave do catálogo de agravos.

    Prefere o alias/nome **mais longo** que casar, evitando que
    "sífilis em gestante" caia em sífilis adquirida só por conter "sífilis".
    """
    normalized = _fold(text)
    if not normalized:
        return None

    # match exato de chave
    for key in AGRAVO_RESOURCES:
        if _fold(key) == normalized:
            return key

    best_key: str | None = None
    best_score = -1
    for key, spec in AGRAVO_RESOURCES.items():
        candidates = (spec.name, key, *spec.aliases)
        for candidate in candidates:
            folded = _fold(candidate)
            if not folded:
                continue
            if normalized == folded:
                score = 10_000 + len(folded)
            elif folded in normalized or normalized in folded:
                # exige token razoável (≥3) para evitar falso positivo
                if len(folded) < 3 and normalized != folded:
                    continue
                score = len(folded)
            else:
                continue
            if score > best_score:
                best_score = score
                best_key = key
    return best_key


def catalog_summary() -> str:
    agravos = ", ".join(sorted(s.name for s in AGRAVO_RESOURCES.values()))
    leitos = ", ".join(s.name for s in LEITOS_RESOURCES.values())
    contratos = ", ".join(s.name for s in COVID_CONTRACT_RESOURCES.values())
    return (
        "Fontes consultáveis ao vivo no Portal Dados Abertos ES (sem índice local):\n"
        f"- Agravos (série mensal estadual): {agravos}\n"
        f"- Leitos: {leitos}\n"
        f"- HEMOES: {HEMOES_RESOURCE.name}\n"
        f"- COVID contratos: {contratos}\n"
        "Fora do escopo v1: município/bairro/semana de arboviroses, SIM/SINASC ao vivo, "
        "TabNet, judicialização, orientação clínica."
    )
