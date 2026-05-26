import json
from backend.ingestion.parser import CloudNexusIngestionEngine
from backend.ingestion.extraction_agent import CloudGraphExtractionAgent
from backend.config import DATASET_DIRECTORY, BLUEPRINT_PATH

if __name__ == "__main__":
    # 1. Run Layout Parser Ingestion Stage
    print(f"Loading document parser at dataset folder: {DATASET_DIRECTORY}...")
    parser_engine = CloudNexusIngestionEngine(sandbox_path=DATASET_DIRECTORY)
    extracted_inventory = parser_engine.parse_all()
    
    # 2. Hand over chunks directly to local LLM extraction loop
    graph_agent = CloudGraphExtractionAgent()
    master_topology = graph_agent.build_global_graph(extracted_inventory)
    
    # 3. Assemble and persist the JSON Blueprint
    output_payload = {
        "nodes": [node.model_dump() for node in master_topology["nodes"]],
        "edges": [edge.model_dump() for edge in master_topology["edges"]]
    }
    
    print(f"Writing compiled blueprint to: {BLUEPRINT_PATH}")
    with open(BLUEPRINT_PATH, "w") as f:
        json.dump(output_payload, f, indent=2)
        
    print("\n--- ARCHITECTURAL GRAPH COMPILED ---")
    print(f"Successfully exported '{BLUEPRINT_PATH}'.")
    print(f"Total Nodes: {len(output_payload['nodes'])} | Total Directed Edges: {len(output_payload['edges'])}")
