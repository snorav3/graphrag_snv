#from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv

from gr_searches.graphs.advanced.write_4_ls.embed import write_embeddings
from gr_searches.model.models_4_ls import EMBEDDING_DIM, EMBEDDING_MODEL, INDEX_NAME
from neo4j import Driver, ManagedTransaction

load_dotenv()


def create_vector_index(tx: ManagedTransaction) -> None:
    tx.run(
        f"""
        CREATE VECTOR INDEX {INDEX_NAME} IF NOT EXISTS
        FOR (n:Entity) ON n.embedding
        OPTIONS {{ indexConfig: {{
            `vector.dimensions`: {EMBEDDING_DIM},
            `vector.similarity_function`: 'cosine'
        }} }}
        """
    )


def await_vector_index(tx: ManagedTransaction, timeout_seconds: int = 300) -> None:
    tx.run(
        "CALL db.awaitIndex($index_name, $timeout)",
        index_name=INDEX_NAME,
        timeout=timeout_seconds,
    )


def upsert_vectors(driver: Driver, entities: list[dict]) -> None:
    with driver.session() as session:        
        embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
        texts = [f"{e['text']}: {e['description']}" for e in entities]        
        vectors = embeddings.embed_documents(texts)
        rows = [{"text": e["text"], "embedding": v} for e, v in zip(entities, vectors)]
        
        session.execute_write(write_embeddings, rows)
        session.execute_write(create_vector_index)
        session.execute_write(await_vector_index)
