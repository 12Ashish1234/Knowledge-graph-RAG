import os

# Neo4j Database Connection Credentials
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# Local Ollama Models Configuration
GENERATOR_MODEL = "gemma4:31b-cloud"
EMBEDDING_MODEL = "nomic-embed-text:latest"

# Path Configurations (using absolute paths to ensure robustness across run contexts)
DATASET_DIRECTORY = "/Users/ashishd/WORK/My-Learnings/Knowledge-Graph/nexus_production_scale_dataset"
BLUEPRINT_PATH = "/Users/ashishd/WORK/My-Learnings/Knowledge-Graph/cloud_graph_blueprint.json"
