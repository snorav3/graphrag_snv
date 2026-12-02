from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate

#from langchain_openai import ChatOpenAI
from gr_commons.constants import LLM_MODEL
from gr_searches.model.models_4_gs import CommunityReport

load_dotenv()

COMMUNITY_REPORT_PROMPT = """Egy AI asszisztens vagy, aki elemzőknek segít \
megérteni egy hálózatot azáltal, hogy összefoglalja annak egy-egy közösségét.

# Cél
Írj jelentést az alábbi adatokkal leírt közösségről: annak kulcsfontosságú \
entitásairól, a köztük lévő kapcsolatokról, valamint arról, hogy miről szól a közösség összességében.

# A jelentés felépítése
- title: rövid, konkrét elnevezés a közösség számára — ahol lehet, használj valódi entitásneveket.
- summary: vezetői összefoglaló a közösség felépítéséről és arról, hogy mi köti össze az entitásait.
- rating: egy 0 és 10 közötti lebegőpontos szám (float) arra vonatkozóan, mennyire tűnnek jelentősnek \
a közösség entitásai és kapcsolatai.
- rating_explanation: egyetlen mondat, amely megindokolja az értékelést.
- key_entities: a közösség legközpontibb entitásai.
- findings: 3–6 megállapítás, mindegyik egy rövid összefoglalóval és egy adatokkal alátámasztott bekezdéssel.

# Alátámasztási szabályok
A megállapítások kifejtésében szereplő minden egyes állításnak visszavezethetőnek kell lennie az alábbi \
adatokra. Ne írj bele semmit, amit az adatok nem támasztanak alá, és ne találj ki olyan entitásokat, \
kapcsolatokat vagy tényeket, amelyek nem szerepelnek bennük.

Az összefoglalót (summary) és a megállapításokat (findings) együttesen korlátozd nagyjából {max_report_words} szóra.

# Adatok
{context_data}
"""


def summarize_community(
    context_data: str, max_report_words: int = 200
) -> CommunityReport:
    prompt = PromptTemplate.from_template(COMMUNITY_REPORT_PROMPT)
    model = ChatOpenAI(model=LLM_MODEL, temperature=0).with_structured_output(
        CommunityReport
    )
    chain = prompt | model
    result = chain.invoke(
        {"context_data": context_data, "max_report_words": max_report_words}
    )
    assert isinstance(result, CommunityReport)
    return result
