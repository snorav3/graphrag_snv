from collections import defaultdict

import graspologic_native as gn

from gr_searches.model.models_4_gs import Cluster


def leiden_hierarchy(
    edges: list[tuple[str, str, float]],
    resolution: float = 1.0,
    randomness: float = 0.001,
    seed: int | None = None,
    max_cluster_size: int = 1000,
    iterations: int = 1,
    use_modularity: bool = True,
) -> list[Cluster]:
    raw = gn.hierarchical_leiden(
        starting_communities=None,
        edges=edges,
        resolution=resolution,
        randomness=randomness,
        iterations=iterations,
        use_modularity=use_modularity,
        max_cluster_size=max_cluster_size,
        seed=seed,
    )
    return [
        Cluster(
            node=item.node,
            cluster=int(item.cluster),
            level=item.level,
            parent_cluster=None
            if item.parent_cluster is None
            else int(item.parent_cluster),
            is_final_cluster=item.is_final_cluster,
        )
        for item in raw
    ]


def levels(hierarchy: list[Cluster]) -> list[int]:
    return sorted({c.level for c in hierarchy})


def members_by_community(hierarchy: list[Cluster], level: int) -> dict[int, list[str]]:
    members: dict[int, list[str]] = defaultdict(list)
    for c in hierarchy:
        if c.level == level:
            members[c.cluster].append(c.node)
    return {cluster: sorted(nodes) for cluster, nodes in sorted(members.items())}


def communities_at_level(hierarchy: list[Cluster], level: int) -> dict[str, int]:

    by_node_level = {(c.node, c.level): c.cluster for c in hierarchy}
    final_level = {c.node: c.level for c in hierarchy if c.is_final_cluster}
    return {
        node: by_node_level[(node, min(level, node_final_level))]
        for node, node_final_level in final_level.items()
    }


def children_of(hierarchy: list[Cluster], level: int, cluster: int) -> list[int]:
    return sorted(
        {
            c.cluster
            for c in hierarchy
            if c.level == level + 1 and c.parent_cluster == cluster
        }
    )
