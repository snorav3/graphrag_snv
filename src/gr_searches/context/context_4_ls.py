from dotenv import load_dotenv

from gr_searches.context import table
from gr_searches.context.context_4_gs import build_relationship_table
from gr_searches.graphs.advanced.read_4_ls.query import get_entity_descriptions
from gr_searches.model.models_4_ls import ENTITY_PROP
from neo4j import Driver

load_dotenv()


def build_entity_table_4_ls(
    seed_texts: list[str], descriptions: dict[str, str], max_tokens: int
) -> tuple[str, dict[int, str]]:
    rows = [
        [i, text, descriptions.get(text, "")]
        for i, text in enumerate(seed_texts, start=1)
    ]
    text, kept = table("Entities", ["id", "entity", "description"], rows, max_tokens)
    return text, {int(row[0]): row[1] for row in kept}


# build_relationship_table for local search
def build_edge_table_4_ls(
    edges: list[dict], max_tokens: int
) -> tuple[str, dict[int, dict]]:
    text, kept = build_relationship_table(edges, max_tokens)
    return text, {int(row[0]): edges[int(row[0]) - 1] for row in kept}


def build_context(
    driver: Driver,
    seed_texts: list[str],
    ranked_edges: list[dict],
    max_context_tokens: int = 4000,
) -> tuple[str, dict]:
    descriptions = get_entity_descriptions(driver, seed_texts)
    entity_budget = int(max_context_tokens * ENTITY_PROP)
    
    entity_text, entity_ids = build_entity_table_4_ls(
        seed_texts, descriptions, entity_budget
    )
    rel_text, rel_ids = build_edge_table_4_ls(
        ranked_edges, max_context_tokens - entity_budget
    )

    return f"{entity_text}\n{rel_text}", {
        "entities": entity_ids,
        "relationships": rel_ids,
    }
