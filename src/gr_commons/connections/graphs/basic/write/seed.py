from dotenv import load_dotenv

from neo4j import Driver, ManagedTransaction

load_dotenv()


def clear_graph(tx: ManagedTransaction) -> None:
    tx.run("MATCH (n) DETACH DELETE n")


#def upsert_entity(tx: ManagedTransaction, text: str, label: str, description: str) -> None:
#def upsert_entity(tx: ManagedTransaction, entity: dict) -> None:
def upsert_entities(tx: ManagedTransaction, entities: list[dict]) -> None:
    tx.run(
        #az új szintakszis: n:$($label) str-et vagy list[str]-et is elfogad
        #"""
        #MERGE (n:Entity {text: $text})
        #SET n.description = [$description], n:$($label)
        #""",
        #"""UNWIND $entities AS row ..."""
        """
        UNWIND $entities AS entity
        MERGE (n:Entity {text: entity.text})
        SET n.description = [entity.description], n:$(entity.label)
        """,
        entities=entities,
        #text=entity["text"], #text,
        #label=entity["label"], #label
        #description=entity["description"], #description
    )


#def upsert_relationship(tx: ManagedTransaction, source: str, target: str, description: str, strength: int) -> None:
#def upsert_relationship(tx: ManagedTransaction, rel: dict) -> None:
def upsert_relationships(tx: ManagedTransaction, rels: list[dict]) -> None:
    tx.run(
        ## local search str-ként várja, ha ezt használjuk, átírni/ellenőrizni a hívó kódot, ami kiolvassa!
        # global search      <<====>>        local search
        #[$description] <=lista | sima str=> $description
        #"""
        #MATCH (a:Entity {text: $source})
        #MATCH (b:Entity {text: $target})
        #MERGE (a)-[r:RELATES_TO]->(b)
        #SET r.description = [$description], r.strength = $strength
        #""",
        """
        UNWIND $rels AS rel
        MATCH (a:Entity {text: rel.source})
        MATCH (b:Entity {text: rel.target})
        MERGE (a)-[r:RELATES_TO]->(b)
        SET r.description = [rel.description], r.strength = rel.strength
        """,
        rels=rels,
        #source=rel["source"], #source,
        #target=rel["target"], #target,
        #description=rel["description"], #description
        #strength=rel["strength"], #strength
    )


def seed_entities(driver: Driver) -> None:
    with driver.session() as session:
        session.execute_write(upsert_entities, ENTITIES)


def seed_relationships(driver: Driver) -> None:
    with driver.session() as session:
        session.execute_write(upsert_relationships, RELATIONSHIPS)


def seed_rels(driver: Driver) -> None:
    seed_relationships(driver)


#local search-höz ezen függvény hívása után meg kell hívni az upsert_vectors(advanced/.../upsert.py) függvényt is!
#a két hívás közé pedig: entities = session.execute_read(fetch_entities)
#global search esetében csak ez a függvény kell
def seed_graph(driver: Driver, clear: bool = True) -> None:
    with driver.session() as session:
        if clear:
            session.execute_write(clear_graph)
        #entities:
        #for text, label, description in ENTITIES:
        #    session.execute_write(upsert_entity, text, label, description)
        #for entity in ENTITIES:
        #    session.execute_write(upsert_entity, entity)
        session.execute_write(upsert_entities, ENTITIES)
        #relationships:
        #for source, target, description, strength in RELATIONSHIPS:
        #for source, target, description, strength in RELATIONSHIPS:
        #    session.execute_write(upsert_relationship, source, target, description, strength)
        #for rel in RELATIONSHIPS:
        #    session.execute_write(upsert_relationship, rel)
        session.execute_write(upsert_relationships, RELATIONSHIPS)
