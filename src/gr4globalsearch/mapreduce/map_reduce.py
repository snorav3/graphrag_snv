from gr4globalsearch.mapreduce import reduce
from gr4globalsearch.mapreduce.map import map_reports

DEMO_BATCH_TOKENS = 200


def run(question: str, batch_tokens: int = DEMO_BATCH_TOKENS) -> dict:
    points = map_reports(question, COMMUNITY_REPORTS, max_tokens=batch_tokens)

    return {"answer": reduce(question, points), "points": points}


def main() -> None:
    question = "Melyek a korpusz fő témái?"

    result = run(question)
    print(result["answer"])
    print("\n" + "=" * 60)
    print("A map lépés minden pontja, score szerint csökkenő sorrendben:\n")
    for point in sorted(result["points"], key=lambda p: -p["score"]):
        dropped = "  [dropped, score=0]" if point["score"] == 0 else ""
        print(f"[{point['score']:>3}] {point['description']}{dropped}")
