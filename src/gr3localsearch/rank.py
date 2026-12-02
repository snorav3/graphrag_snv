from gr_commons.utility.utils import count_tokens


def is_in_network(edge: dict, seed_texts: set[str]) -> bool: # is_in_subgraph
    return edge["seed_text"] in seed_texts and edge["other_text"] in seed_texts


def distinct_seed_neighbor_count(
    edges: list[dict], seed_texts: list[str]
) -> dict[str, int]:
    seed_neighbors: dict[str, set[str]] = {} # seed_neighbors==touches

    for edge in edges:
        if edge["other_text"] in seed_texts:
            continue
        seed_neighbors.setdefault(edge["other_text"], set()).add(edge["seed_text"])

    return {entity: len(seeds) for entity, seeds in seed_neighbors.items()}


def combined_degree(degrees: dict[str, int], edge: dict) -> int:
    # degrees[edge["seed_text"]] + degrees[edge["other_text"]]
    return degrees.get(edge["seed_text"], 0) + degrees.get(edge["other_text"], 0)


def rank_edges(
    edges: list[dict], seed_texts: list[str], degrees: dict[str, int]
) -> list[dict]:
    seed_texts = set(seed_texts)
    neighbor_counts = distinct_seed_neighbor_count(edges, seed_texts)

    def sort_key(edge: dict) -> tuple:
        in_network = is_in_network(edge, seed_texts)
        nc = neighbor_counts.get(edge["other_text"], 0) #touch
        cd = combined_degree(degrees, edge) #degree
        return (not in_network, -nc, -cd)

    return sorted(edges, key=sort_key)


def prune_to_budget(edges: list[dict], budget: int) -> list[dict]:
    kept = []
    used = 0
    for e in edges:
        cost = count_tokens(e["description"])
        if used + cost > budget:
            break
        kept.append(e)
        used += cost

    return kept
