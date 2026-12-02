from graph_seed import seed_graph, ENTITIES, RELATIONSHIPS


if __name__ == "__main__":
    # from graph_seed.py:
    from leiden_neo4j.graph import get_driver

    driver = get_driver()
    try:
        seed_graph(driver)
        print(
            f"Seeded {len(ENTITIES)} entities and {len(RELATIONSHIPS)} relationships."
        )
    finally:
        driver.close()