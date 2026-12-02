#from langchain_openai import ChatOpenAI
from gr_commons.constants import LLM_MODEL

_GOAL = """---Cél---

Válaszolj a kérdésre kizárólag az alábbi adattáblák alapján, a megadott célformátumban.
Ha a táblák nem támasztják alá a választ, jelezd ezt. Ne találj ki semmit.

Az adatokkal alátámasztott állításoknál hivatkozz a forrássorokra az alábbi módon:

"A corgikat szarvasmarhák terelésére tenyésztették ki [Data: Entities (1); Relationships (3, 7)]."

A számok a táblák `id` oszlopára utalnak — nem a sorok sorszámára. Táblánként 
legfeljebb 5 azonosítót (id-t) sorolj fel, majd írd utána, hogy "+ még több...".

Ne írj bele olyan információt, amelynek alátámasztása nem szerepel a táblákban."""

SYSTEM_PROMPT = f"""---Szerepkör---

Egy segítőkész asszisztens vagy, aki a megadott adattáblákkal kapcsolatos kérdésekre válaszol.


{_GOAL}


---Elvárt válasz hossza és formátuma---

{{response_type}}


---Adattáblák---

{{context_data}}


{_GOAL}


---Elvárt válasz hossza és formátuma---

{{response_type}}

Formázd a választ Markdown segítségével."""


def build_prompt(context_data: str, response_type: str = "néhány mondat") -> str:
    return SYSTEM_PROMPT.format(context_data=context_data, response_type=response_type)


def answer(
    question: str, context_data: str, response_type: str = "néhány mondat"
) -> str:
    model = ChatOpenAI(model=LLM_MODEL, temperature=0)
    response = model.invoke(
        [
            ("system", build_prompt(context_data, response_type)),
            ("human", question),
        ]
    )
    return str(response.content)
