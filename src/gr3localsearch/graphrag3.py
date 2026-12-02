from pathlib import Path

from gr3localsearch import answer
from gr3localsearch.extract import extract_multiple_runs
from gr3localsearch.rank import rank_edges
from gr_commons.connections.graphs.basic.write.seed import seed_entities
from gr_commons.connections.graphs.connection import get_driver
from gr_searches.context.context_4_ls import build_context
from gr_searches.graphs.advanced.read_4_ls import anchor
from gr_searches.graphs.advanced.read_4_ls.expand import expand_neighborhood
from gr_searches.graphs.advanced.read_4_ls.query import (
    get_degrees,
    get_similar_entities,
)
from gr_searches.graphs.advanced.write_4_ls.embed import embed_entities
from gr_searches.model.models_4_ls import MAX_CONTEXT_TOKENS_LS, TOP_K
from neo4j import Driver

QUERY = "Why are Welsh Corgis good at herding cattle?"


def run(driver: Driver,question: str) -> dict:
    try:
        seed_texts = [hit["text"] for hit in anchor(driver, question, k=TOP_K)]
        if not seed_texts:
            return {"answer": "Nem található a kérdéshez illeszkedő kiindulási entitás.", "context": ""}

        edges = expand_neighborhood(driver, seed_texts)
        ranked = rank_edges(edges, seed_texts, get_degrees(driver))

        context, ids = build_context(
            driver, seed_texts, ranked, max_context_tokens=MAX_CONTEXT_TOKENS_LS
        )

        return {
            "answer": answer(question, context),
            "context": context,
            "ids": ids,
            "seeds": seed_texts,
        }
    finally:
        driver.close()

def main() -> None:
    driver = get_driver()
    
    question = "Why were corgis bred?"
    result = run(driver, question)
    
    print(result["answer"])
    print("\n" + "=" * 60)
    print("A kontextus, amelyből a válasz előállt — minden idézet külön ellenőrizendő!\n")
    print(result["context"])
    
    ##########################################################
    #extraction:
    CHUNK_PATH = Path("data/text_with_ambiguous_entities.txt")
    
    chunk = CHUNK_PATH.read_text()

    print("Multiple runs")
    result = extract_multiple_runs(chunk, 5)

    for e in result.entities:
        print(f"- {e.text}")

    ################################################
    #vectors:
    seed_entities(driver)
    embed_entities(driver)

    query = "Why are corgis good at herding cattle?"
    results = get_similar_entities(driver, query)

    print(f"Query: {query}")

    for r in results:
        print(f"- {r['text']}  ({r['score']: .3f})")
