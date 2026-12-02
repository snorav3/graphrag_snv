from gr4globalsearch.communities.create_comms import (
    leiden_hierarchy,
    levels,
    members_by_community,
)
from gr_commons.connections.graphs.basic.read.query import get_edges
from gr_commons.connections.graphs.connection import get_driver, store_hierarchy
from gr_searches.model.models_4_gs import MAX_CLUSTER_SIZE, RESOLUTION, SEED, Cluster


def describe(hierarchy: list[Cluster]) -> None:
    for level in levels(hierarchy):
        members = members_by_community(hierarchy, level)
        sizes = sorted((len(m) for m in members.values()), reverse=True)
        print(f"\nlevel {level}: {len(members)} communities, sizes {sizes}")
        for cluster, nodes in members.items():
            print(f"  {cluster}: {', '.join(nodes)}")


def describe_hierarchy() -> None:
    driver = get_driver()
    try:
        edges = get_edges(driver)
        if not edges:
            print(
                "Nincs entity a Neo4j-ben. Először töltsd fel adatokkal! :)"
            )
            return

        hierarchy = leiden_hierarchy(
            edges,
            resolution=RESOLUTION,
            max_cluster_size=MAX_CLUSTER_SIZE,
            seed=SEED,
        )
        store_hierarchy(driver, hierarchy)

        describe(hierarchy)
        print(f"\n{len(hierarchy)} IN_COMMUNITY él beírva a Neo4j-be.")
    finally:
        driver.close()
