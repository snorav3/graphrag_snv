import random
from concurrent.futures import ThreadPoolExecutor

from dotenv import load_dotenv

from gr_commons.constants import DELIMITER, LLM_MODEL

#from langchain.chat_models import ChatOpenAI
from gr_commons.utility.utils import count_tokens
from gr_searches.model.models_4_gs import (
    CONCURRENT_BATCHES,
    MAP_BATCH_TOKENS,
    SEED,
    MapResponse,
)

load_dotenv()

SYSTEM_PROMPT = """---Szerepkör---

Egy segítőkész asszisztens vagy, aki közösségi jelentéseket elemez egy kérdés megválaszolásához.

---Cél---

Sorolj fel minden olyan megállapítást az alábbi jelentésekből, vagyis riportokból, amely segít \
megválaszolni a kérdést. Minden megállapítás kapjon egy fontossági pontszámot 0-tól (semmi releváns \
nincs ezekben a riportokban) 100-ig (központi jelentőségű a válasz szempontjából). \
Hivatkozz a jelentések/riportok azonosítóira (id), amelyekre a megállapítás épül, pl.: \
"... [Data: Reports (2, 6)]".

Ha egyik riport sem releváns, adj vissza egyetlen megállapítást 0-s pontszámmal.

---Riportok---

{reports_table}"""


def _row(report: dict) -> str:
    return (
        DELIMITER.join([str(report["id"]), report["title"], report["summary"]]) + "\n"
    )


def serialize_reports(reports: list[dict]) -> str:
    """The same `-----Name-----` + `|` table the local search context used."""
    header = "-----Reports-----\n" + DELIMITER.join(["id", "title", "summary"]) + "\n"
    return header + "".join(_row(r) for r in reports)


def batch_reports(
    reports: list[dict], max_tokens: int, seed: int | None = SEED
) -> list[list[dict]]:
    shuffled = reports.copy()

    random.Random(seed).shuffle(shuffled)

    batches: list[list[dict]] = []
    current: list[dict] = []

    used = 0

    for report in shuffled:
        cost = count_tokens(_row(report))

        if current and cost + used > max_tokens:
            batches.append(current)
            current = []
            used = 0

        current.append(report)
        used += cost

    if current:
        batches.append(current)

    return batches


def map_batch(question: str, batch: list[dict]) -> list[dict]:
    llm = ChatOpenAI(model=LLM_MODEL, temperature=0).with_structured_output(MapResponse)

    prompt = SYSTEM_PROMPT.format(reports_table=serialize_reports(batch))
    response = llm.invoke(
        [
            ("system", prompt),
            ("human", question),
        ]
    )
    assert isinstance(response, MapResponse)
    return [p.model_dump() for p in response.points]


def map_reports(
    question: str,
    reports: list[dict],
    max_tokens: int = MAP_BATCH_TOKENS,
    concurrency: int = CONCURRENT_BATCHES,
    seed: int | None = SEED,
) -> list[dict]:

    batches = batch_reports(reports, max_tokens, seed)

    print(f"Num batches: {len(batches)}")

    if not batches:
        return []

    with ThreadPoolExecutor(max_workers=min(concurrency, len(batches))) as executor:
        results = executor.map(lambda batch: map_batch(question, batch), batches)

    return [point for batch_points in results for point in batch_points]
