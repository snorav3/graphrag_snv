from dotenv import load_dotenv

from neo4j import Driver, ManagedTransaction

load_dotenv()


def fetch_entities(tx: ManagedTransaction) -> list[dict]:
    result = tx.run(
        """
        MATCH (n:Entity)
        RETURN n.text AS text, n.description AS description, [l in labels(n) WHERE l <> 'Entity'] AS labels
        """
    )
    return [
        {
            "text": r["text"],
            "description": "; ".join(r["description"] or []),
            "label": r["labels"][0] if r["labels"] else "",
        }
        for r in result
    ]
    #return [dict(record) for record in result]


# == fetch_edges
def fetch_relationships(tx: ManagedTransaction) -> list[dict]:
    result = tx.run(
        """
        MATCH (a:Entity)-[r:RELATES_TO]->(b:Entity)
        RETURN a.text AS source, b.text AS target, r.description AS description, coalesce(r.strength, 1) AS strength
        ORDER BY source, target
        """
    )
    return [
        {
            "source": r["source"],
            "target": r["target"],
            "description": "; ".join(r["description"] or []),
            "strength": r["strength"], # float(r["strength"]) ?
        }
        for r in result
    ]


def get_entities(driver: Driver) -> list[tuple[str, str, str]]:
    with driver.session() as session:
        return session.execute_read(fetch_entities)


def get_nodes(driver: Driver) -> list[tuple[str, str, str]]:
    return get_entities(driver)
    

def get_relationships(driver: Driver) -> list[tuple[str, str, str, float]]:
    with driver.session() as session:
        return session.execute_read(fetch_relationships)


def get_rels(driver: Driver) -> list[tuple[str, str, str, float]]:
    return get_relationships(driver)


def get_edges(driver: Driver) -> list[tuple[str, str, str, float]]:
    return get_relationships(driver)


def get_graph(driver: Driver) -> tuple[list[dict], list[dict]]:
    with driver.session() as session:
        entities = session.execute_read(fetch_entities)
        relationships = session.execute_read(fetch_relationships)
    return entities, relationships
