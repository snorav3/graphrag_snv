from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate

#from langchain_openai import ChatOpenAI
from gr_commons.constants import LLM_MODEL
from gr_searches.model.models_4_ls import LABELS, ExtractionResult

load_dotenv()

PROMPT = f"""
Nyerd ki a nevesített entitásokat és a köztük lévő kapcsolatokat az alábbi szövegből. \
Ügyelj arra, hogy minden entitás csak egyszer szerepeljen a kimenetben.

Minden entitáshoz add meg: a szövegét (text), a címkéjét (label – az alábbiak egyike: {", ".join(LABELS)}), \
valamint a szöveg alapján egy rövid leírást arról, hogy mi az vagy mit csinál.

Minden kapcsolathoz add meg: a forrásentitást (source entity), a célentitást (target entity), \
a kapcsolatuk leírását (description), valamint egy 1-től 10-ig terjedő erősségi pontszámot (strength score) \
arra vonatkozóan, hogy mennyire központi jelentőségű ez a kapcsolat.

Szöveg:\n{{text}}
"""


def extract(chunk: str) -> ExtractionResult:
    prompt_template = PromptTemplate.from_template(PROMPT)
    llm = ChatOpenAI(model=LLM_MODEL, temperature=1).with_structured_output(
        ExtractionResult
    )

    chain = prompt_template | llm

    result = chain.invoke({"text": chunk})
    assert isinstance(result, ExtractionResult)
    return result


def combine_results(a: ExtractionResult, b: ExtractionResult) -> ExtractionResult:
    c = a.model_copy()

    c_entities = {(e.text, e.label) for e in c.entities}

    for e in b.entities:
        e_key = (e.text, e.label)
        if e_key not in c_entities:
            c.entities.append(e)
            c_entities.add(e_key)

    c_rels = {(r.source, r.target) for r in c.relationships}

    for r in b.relationships:
        r_key = (r.source, r.target)
        if r_key not in c_rels:
            c.relationships.append(r)
            c_rels.add(r_key)

    return c


def extract_multiple_runs(chunk: str, runs: int) -> ExtractionResult:
    result = ExtractionResult(entities=[], relationships=[])

    for i in range(runs):
        result = combine_results(result, extract(chunk))
        print(f"RUN {i}")
        print(f"Entities: {len(result.entities)}")
        print(f"Relationships {len(result.relationships)}")

    return result
