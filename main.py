import json
from parser import CloudNexusIngestionEngine
from extraction_agent import CloudGraphExtractionAgent

if __name__ == "__main__":
    DATASET_DIRECTORY = "./nexus_production_scale_dataset" 
    
    # 1. Run Layout Parser Ingestion Stage
    parser_engine = CloudNexusIngestionEngine(sandbox_path=DATASET_DIRECTORY)
    extracted_inventory = parser_engine.parse_all()
    
    # 2. Hand over chunks directly to the cloud engine agent loop
    graph_agent = CloudGraphExtractionAgent()
    master_topology = graph_agent.build_global_graph(extracted_inventory)
    
    # 3. Assemble and persist the JSON Blueprint
    output_payload = {
        "nodes": [node.model_dump() for node in master_topology["nodes"]],
        "edges": [edge.model_dump() for edge in master_topology["edges"]]
    }
    
    with open("cloud_graph_blueprint.json", "w") as f:
        json.dump(output_payload, f, indent=2)
        
    print("\n--- ARCHITECTURAL GRAPH COMPILED ---")
    print(f"Successfully exported 'cloud_graph_blueprint.json'.")
    print(f"Total Nodes: {len(output_payload['nodes'])} | Total Directed Edges: {len(output_payload['edges'])}")