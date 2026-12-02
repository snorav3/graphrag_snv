#from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv

from gr_searches.graphs.advanced.write_4_ls.index_vectors import create_vector_index
from gr_searches.model.models_4_ls import EMBEDDING_MODEL, INDEX_NAME
from neo4j import Driver, ManagedTransaction

load_dotenv()


def fetch_degrees(tx: ManagedTransaction) -> dict[str, int]:
    result = tx.run(
        """
        MATCH (n:Entity)
        RETURN n.text AS text, count{(n)-[:RELATES_TO]-()} AS degree
        """
    )
    return {r["text"]: r["degree"] for r in result}


def get_degrees(driver: Driver) -> dict[str, int]:
    with driver.session() as session:
        return session.execute_read(fetch_degrees)


def fetch_similar_entities(
    tx: ManagedTransaction, query_vector: list[float], k: int
) -> list[dict]:
    result = tx.run(
        """
        CALL db.index.vector.queryNodes($index_name, $k, $query_vector)
        YIELD node, score
        RETURN node.text AS text, score
        """,
        index_name=INDEX_NAME,
        k=k,
        query_vector=query_vector,
    )
    return [dict(r) for r in result]


def get_similar_entities(driver: Driver, query: str, k: int = 3) -> list[dict]: # search
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    query_vector = embeddings.embed_query(query)

    with driver.session() as session:
        session.execute_write(create_vector_index)
        return session.execute_read(fetch_similar_entities, query_vector, k)


def fetch_entity_descriptions(
    tx: ManagedTransaction, texts: list[str]
) -> dict[str, str]:
    result = tx.run(
        """
        MATCH (n:Entity)
        WHERE n.text IN $texts
        RETURN n.text AS text, n.description AS description
        """,
        texts=texts,
    )
    return {record["text"]: record["description"] for record in result}


def get_entity_descriptions(driver: Driver, texts: list[str]) -> dict[str, str]:
    with driver.session() as session:
        return session.execute_read(fetch_entity_descriptions, texts)
