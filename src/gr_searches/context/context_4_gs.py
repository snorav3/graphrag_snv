from gr_searches.context import table


def build_entity_table_4_gs(
    entities: list[dict], max_tokens: int
) -> tuple[str, list[list[str]]]:
    rows = [
        [str(i), e["text"], e["label"], e["description"]]
        for i, e in enumerate(entities, start=1)
    ]
    text, kept = table("Entities", ["id", "entity", "type", "description"], rows, max_tokens)
    return text, kept


def build_relationship_table_4_gs(
    relationships: list[dict], max_tokens: int
) -> tuple[str, list[list[str]]]:
    #relationships==edges; "source"=="seed_text"; "target"=="other_text"; "weight"=="strength"
    rows = [
        [str(i), r["source"], r["target"], r["description"], str(r["strength"])]
        for i, r in enumerate(relationships, start=1)
    ]
    text, kept = table(
        "Relationships",
        ["id", "source", "target", "description", "weight"],
        rows,
        max_tokens,
    )
    return text, kept


def build_local_context(
    entities: list[dict], relationships: list[dict], max_tokens: int
) -> tuple[str, bool]:
    entity_budget = max_tokens // 2

    entity_text, entities_kept = build_entity_table_4_gs(entities, entity_budget)

    rel_text, rels_kept = build_relationship_table_4_gs(
        relationships, max_tokens - entity_budget
    )

    fits = len(entities_kept) == len(entities) and len(rels_kept) == len(relationships)

    return f"{entity_text}\n{rel_text}", fits


def build_rollup_context(
    child_reports: list[dict], max_tokens: int
) -> tuple[str, bool]:

    rows = [
        [str(i), str(c["cluster"]), c["title"], c["summary"]]
        for i, c in enumerate(child_reports, start=1)
    ]

    text, kept = table(
        "Sub-community reports",
        ["id", "community", "title", "summary"],
        rows,
        max_tokens,
    )
    return text, bool(kept)


def build_community_context(
    entities: list[dict],
    relationships: list[dict],
    child_reports: list[dict],
    max_tokens: int,
) -> tuple[str, bool]:
    local_text, fits = build_local_context(entities, relationships, max_tokens)

    if fits or child_reports: # not child_reports?
        return local_text, False

    rollup_text, rollup_fits = build_rollup_context(child_reports, max_tokens)

    if not rollup_fits:
        return local_text, False

    return rollup_text, True
