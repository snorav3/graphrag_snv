from dotenv import load_dotenv

from gr_searches.model.models_4_gs import Cluster
from neo4j import Driver, ManagedTransaction

load_dotenv()


def clear_communities(tx: ManagedTransaction) -> None:
    tx.run("MATCH (c:Community) DETACH DELETE c")


def write_membership(tx: ManagedTransaction, rows: list[dict]) -> None:
    tx.run(
        """
        UNWIND $rows as row
        MERGE (c:Community {id: row.community, level: row.level})
        WITH c, row
        MATCH (e:Entity {text: row.entity})
        MERGE (e)-[:IN_COMMUNITY]->(c)
        """,
        rows=rows,
    )


def write_parents(tx: ManagedTransaction, rows: list[dict]) -> None:
    tx.run(
        """
        UNWIND $rows as row
        MERGE (child: Community {id: row.community, level: row.level})
        MERGE (parent: Community {id: row.parent_community, level: row.level - 1})
        MERGE (child) - [:PARENT_COMMUNITY] -> (parent)
        """,
        rows=rows,
    )


def store_hierarchy(driver: Driver, hierarchy: list[Cluster]) -> None:
    memberships = [
        {
            "entity": c.node,
            "community": c.cluster,
            "level": c.level,
        }
        for c in hierarchy
    ]

    parents_set = sorted(
        {
            (c.level, c.cluster, c.parent_cluster)
            for c in hierarchy
            if c.parent_cluster is not None
        }
    )

    parents = [
        {
            "level": level,
            "community": cluster,
            "parent_community": parent_cluster,
        }
        for (level, cluster, parent_cluster) in parents_set
    ]

    with driver.session() as session:
        session.execute_write(clear_communities)
        session.execute_write(write_membership, memberships)
        if parents:
            session.execute_write(write_parents, parents)


def write_community_report(
    tx: ManagedTransaction, cluster: int, level: int, report: dict) -> None:
    tx.run(
        """
        MERGE (c:Community {id: $community, level: $level})
        SET c.title = $title,
            c.summary = $summary,
            c.rating = $rating,
            c.rating_explanation = $rating_explanation,
            c.key_entities = $key_entities,
            c.findings_json = $findings_json
        """,
        community=cluster,
        level=level,
        **report,
    )


def store_community_report(
    driver: Driver, cluster: int, level: int, report: dict) -> None:
    with driver.session() as session:
        session.execute_write(write_community_report, cluster, level, report)
