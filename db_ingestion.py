import os
import json
import sys
from typing import Dict, Any
from neo4j import GraphDatabase

# Neo4j connection configurations from environment variables or defaults
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

def ingest_blueprint(blueprint_path: str):
    """
    Reads the cloud_graph_blueprint.json and programmatically ingests
    the nodes and edges into the running Neo4j database instance.
    """
    if not os.path.exists(blueprint_path):
        print(f"Error: Blueprint file '{blueprint_path}' not found.")
        sys.exit(1)

    print(f"Reading blueprint from: {blueprint_path}")
    with open(blueprint_path, "r") as f:
        blueprint = json.load(f)

    nodes = blueprint.get("nodes", [])
    edges = blueprint.get("edges", [])

    print(f"Loaded {len(nodes)} nodes and {len(edges)} edges from blueprint.")

    # Group nodes by their label classification for dynamic Cypher label assignment
    nodes_by_label = {}
    for node in nodes:
        lbl = node.get("label", "Entity").strip()
        # Sanitize label to prevent syntax errors/injection
        lbl = "".join(c for c in lbl if c.isalnum() or c == "_")
        if not lbl:
            lbl = "Entity"
        nodes_by_label.setdefault(lbl, []).append(node)

    # Group edges by relationship type for dynamic Cypher relationship creation
    edges_by_type = {}
    for edge in edges:
        rel_type = edge.get("type", "CONNECTED_TO").strip()
        # Sanitize relationship type to prevent syntax errors/injection
        rel_type = "".join(c for c in rel_type if c.isalnum() or c == "_")
        if not rel_type:
            rel_type = "CONNECTED_TO"
        edges_by_type.setdefault(rel_type, []).append(edge)

    # Establish connection with Neo4j database
    print(f"Connecting to Neo4j database at: {NEO4J_URI}")
    auth = (NEO4J_USERNAME, NEO4J_PASSWORD)
    
    try:
        with GraphDatabase.driver(NEO4J_URI, auth=auth) as driver:
            # Verify connectivity
            driver.verify_connectivity()
            print("Successfully connected to Neo4j database.")

            with driver.session() as session:
                # Clear existing nodes of label Entity and relationships (Optional for clean run)
                print("Clearing existing Entity nodes and connections from the database...")
                session.run("MATCH (n:Entity) DETACH DELETE n")

                # Ingest Nodes
                print("Ingesting nodes into database...")
                for lbl, node_list in nodes_by_label.items():
                    print(f" -> Ingesting {len(node_list)} nodes of type: {lbl}")
                    node_query = f"""
                    UNWIND $nodes AS node
                    MERGE (e:Entity {{id: node.id}})
                    ON CREATE SET e.display_name = node.display_name, e.label = node.label
                    ON MATCH SET e.display_name = node.display_name, e.label = node.label
                    WITH e
                    SET e:{lbl}
                    """
                    session.run(node_query, nodes=node_list)

                # Ingest Edges
                print("Ingesting edges/relationships into database...")
                for rel_type, edge_list in edges_by_type.items():
                    print(f" -> Ingesting {len(edge_list)} relationships of type: {rel_type}")
                    edge_query = f"""
                    UNWIND $edges AS edge
                    MATCH (source:Entity {{id: edge.source}})
                    MATCH (target:Entity {{id: edge.target}})
                    MERGE (source)-[r:{rel_type}]->(target)
                    SET r.context = edge.context
                    """
                    session.run(edge_query, edges=edge_list)

        print("\n--- INGESTION COMPLETE ---")
        print("Knowledge Graph successfully persisted in Neo4j.")

    except Exception as e:
        print(f"\nError: Database operations failed: {e}")
        print("Ensure Neo4j is running and environment credentials are correct.")
        sys.exit(1)

if __name__ == "__main__":
    blueprint_file = "cloud_graph_blueprint.json"
    ingest_blueprint(blueprint_file)
