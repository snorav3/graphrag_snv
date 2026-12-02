#from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv

from gr_commons.connections.graphs.basic.read.query import fetch_entities
from gr_searches.model.models_4_ls import EMBEDDING_MODEL
from neo4j import Driver, ManagedTransaction

load_dotenv()


def get_entity_text(entity: dict) -> str:
    return f"{entity['text']}: {entity['description']}"


def upsert_embeddings(tx: ManagedTransaction, rows: list[dict]) -> None:
    tx.run(
        """
        UNWIND $rows AS row
        MATCH (n:Entity {text: row.text})
        SET n.embedding = row.embedding
        """,
        rows=rows,
    )


def embed_entities(driver: Driver) -> None:
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)

    with driver.session() as session:
        entities = session.execute_read(fetch_entities)
        texts = [get_entity_text(e) for e in entities]
        vectors = embeddings.embed_documents(texts)
        rows = [{"text": e["text"], "embedding": v} for e, v in zip(entities, vectors)]
        session.execute_write(upsert_embeddings, rows)
