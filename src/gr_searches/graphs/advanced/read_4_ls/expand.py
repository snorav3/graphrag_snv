from dotenv import load_dotenv

from neo4j import Driver, ManagedTransaction

load_dotenv()


def fetch_neighbor_entities(
    tx: ManagedTransaction, seed_texts: list[str]
) -> list[dict]: # fetch_neighborhood_edges
    result = tx.run(
        """
        MATCH (seed:Entity)-[r:RELATES_TO]-(other:Entity)
        WHERE seed.text IN $seed_texts
        RETURN DISTINCT seed.text AS seed_text, other.text AS other_text, 
               r.description AS description, r.strength AS strength
        """,
        seed_texts=seed_texts,
    )

    return [dict(record) for record in result]


def expand_neighborhood(driver: Driver, seed_texts: list[str]) -> list[dict]:
    edges = {}
    with driver.session() as session:
        result = session.execute_read(fetch_neighbor_entities, seed_texts)

        for edge in result:
            key = frozenset((edge["seed_text"], edge["other_text"]))
            edges[key] = edge

        return list(edges.values())
