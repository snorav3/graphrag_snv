#from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

from gr_commons.constants import DELIMITER, LLM_MODEL
from gr_commons.utility.utils import count_tokens
from gr_searches.model.models_4_gs import REDUCE_BUDGET_TOKENS

load_dotenv()

NO_ANSWER = "A közösség-riportok nem tartalmaznak választ erre a kérdésre."

SYSTEM_PROMPT = """---Szerepkör---

Egy segítőkész asszisztens vagy, aki közösségi jelentésekből/riportokból kinyert, \
pontozott megállapítások alapján válaszol meg egy kérdést.

---Cél---

Írj egy választ kizárólag az alábbi megállapítások felhasználásával, a megadott célformátumban. \
A megállapítások már fontosság szerint vannak rendezve — helyezd előtérbe a magasabb pontszámúakat \
az alacsonyabb pontszámúakkal szemben. Tartsd meg a megállapításokban már szereplő \
"[Data: Reports (...)]" hivatkozásokat/idézeteket; ne találj ki újakat.

---Elvárt válasz hossza és formátuma---

{response_type}

---Megállapítások---

{points_table}

Formázd a választ Markdown segítségével."""


def select_points(points: list[dict], max_tokens: int) -> tuple[list[dict], str]:
    ranked: list = sorted(
        (p for p in points if p["score"] > 0), key=lambda p: -p["score"]
    )

    table = "-----Points-----\n" + DELIMITER.join(["score", "description"]) + "\n"
    used = count_tokens(table)
    kept: list[dict] = []

    for point in ranked:
        line = DELIMITER.join([str(point["score"]), point["description"]]) + "\n"
        cost = count_tokens(line)
        if used + cost > max_tokens:
            break
        table += line
        used += cost
        kept.append(point)

    return kept, table


def reduce(
    question: str,
    points: list[dict],
    response_type: str = "néhány mondat",
    max_tokens: int = REDUCE_BUDGET_TOKENS,
) -> str:
    kept, table = select_points(points, max_tokens)
    if not kept:
        return NO_ANSWER

    model = ChatOpenAI(model=LLM_MODEL, temperature=0)
    response = model.invoke(
        [
            (
                "system",
                SYSTEM_PROMPT.format(points_table=table, response_type=response_type),
            ),
            ("human", question),
        ]
    )
    return str(response.content)
