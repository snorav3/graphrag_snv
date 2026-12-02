import json

from dotenv import load_dotenv

from gr4globalsearch.communities.create_comms import (
    children_of,
    leiden_hierarchy,
    levels,
    members_by_community,
)
from gr4globalsearch.communities.summarize_comms import summarize_community
from gr_commons.connections.graphs.basic.read.query import get_graph
from gr_commons.connections.graphs.connection import get_driver
from gr_searches.context.context_4_gs import build_community_context
from gr_searches.graphs.advanced.write_4_gs.upsert_communities import (
    store_community_report,
    store_hierarchy,
)
from gr_searches.model.models_4_gs import (
    MAX_CLUSTER_SIZE,
    MAX_CONTEXT_TOKENS_GS,
    RESOLUTION,
    SEED,
    Cluster,
)
from neo4j import Driver

load_dotenv()


def _entities_in(entities: list[dict], texts: set[str]) -> list[dict]:
    return [e for e in entities if e["text"] in texts]


def _relationships_in(relationships: list[dict], texts: set[str]) -> list[dict]:
    return [r for r in relationships if r["source"] in texts and r["target"] in texts]


def _for_neo4j(report: dict) -> dict:

    stored = dict(report)
    stored["findings_json"] = json.dumps(stored.pop("findings"))
    return stored


def summarize_hierarchy(
    hierarchy: list[Cluster],
    entities: list[dict],
    relationships: list[dict],
    driver: Driver,
    max_context_tokens: int = MAX_CONTEXT_TOKENS_GS,
) -> list[dict]:
    reports: dict[tuple[int, int], dict] = {}
    results = []

    for level in sorted(levels(hierarchy), reverse=True):
        print(f"Level: {level}")
        for cluster, member_texts in members_by_community(hierarchy, level).items():
            print(f"Community {cluster}")
            members = set(member_texts)
            child_reports = [
                {
                    "cluster": child,
                    "title": reports[(level + 1, child)]["title"],
                    "summary": reports[(level + 1, child)]["summary"],
                }
                for child in children_of(hierarchy, level, cluster)
                if (level + 1, child) in reports
            ]

            context_data, _ = build_community_context(
                _entities_in(entities, members),
                _relationships_in(relationships, members),
                child_reports,
                max_context_tokens,
            )

            report = summarize_community(context_data).model_dump()
            reports[(level, cluster)] = report

            store_community_report(driver, cluster, level, _for_neo4j(report))

            results.append(
                {
                    "level": level,
                    "cluster": cluster,
                    "member_texts": member_texts,
                    "report": report,
                }
            )
    return results


def upsert_summary() -> None:
    driver = get_driver()
    try:
        entities, relationships = get_graph(driver)
        if not entities:
            print(
                "Nincs entity a Neo4j-ben. Először töltsd fel adatokkal! :)"
            )
            return

        hierarchy = leiden_hierarchy(
            [(r["source"], r["target"], float(r["strength"])) for r in relationships],
            resolution=RESOLUTION,
            max_cluster_size=MAX_CLUSTER_SIZE,
            seed=SEED,
        )
        store_hierarchy(driver, hierarchy)

        summarize_hierarchy(hierarchy, entities, relationships, driver=driver)
    finally:
        driver.close()
