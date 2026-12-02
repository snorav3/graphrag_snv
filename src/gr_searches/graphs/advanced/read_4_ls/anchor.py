#from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv

from gr_searches.model.models_4_ls import EMBEDDING_MODEL, INDEX_NAME
from neo4j import Driver, ManagedTransaction

load_dotenv()


def fetch_seed_entities(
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
    return [dict(record) for record in result]


def get_anchor(driver: Driver, query: str, k: int = 10) -> list[dict]:
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    query_vector = embeddings.embed_query(query)

    with driver.session() as session:
        return session.execute_read(fetch_seed_entities, query_vector, k)
