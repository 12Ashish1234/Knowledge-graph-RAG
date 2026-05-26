import os
import sys
import ollama
from neo4j import GraphDatabase
from parser import CloudNexusIngestionEngine

# Database connection credentials from environment variables or defaults
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

OLLAMA_MODEL = "nomic-embed-text:latest"
DATASET_DIRECTORY = "./nexus_production_scale_dataset"

def find_matching_text(node_id: str, display_name: str, doc_texts: dict) -> str:
    """
    Fuzzily matches a DOCUMENT node's ID or display name to the parsed text of
    one of the source files in the inventory.
    """
    n_id = node_id.lower().replace("_", "").replace("-", "").replace(".", "")
    n_disp = display_name.lower().replace("_", "").replace("-", "").replace(".", "")
    
    # 1. Check direct matches/prefixes with filenames
    for fname, text in doc_texts.items():
        fn_norm = fname.lower().replace("_", "").replace("-", "").replace(".", "")
        fn_no_ext = os.path.splitext(fname.lower())[0].replace("_", "").replace("-", "").replace(".", "")
        
        if n_id == fn_norm or n_id == fn_no_ext or fn_no_ext.startswith(n_id) or n_id.startswith(fn_no_ext):
            return text

    # 2. Check if the node ID is explicitly mentioned in any document text (e.g. sheet or message name)
    for fname, text in doc_texts.items():
        if node_id in text or display_name in text:
            return text

    # 3. Normalized substring fallback search
    for fname, text in doc_texts.items():
        text_norm = text.lower().replace("_", "").replace("-", "").replace(".", "")
        if n_id in text_norm or n_disp in text_norm:
            return text

    return ""

def run_hybrid_indexing():
    print(f"Connecting to Neo4j database at: {NEO4J_URI}")
    auth = (NEO4J_USERNAME, NEO4J_PASSWORD)
    
    try:
        with GraphDatabase.driver(NEO4J_URI, auth=auth) as driver:
            driver.verify_connectivity()
            print("Successfully connected to Neo4j database.")

            # 1. Initialize constraints and indexes
            with driver.session() as session:
                print("Setting up unique constraints and indexes...")
                
                # Unique constraint on Entity.id
                session.run("""
                CREATE CONSTRAINT unique_entity_id IF NOT EXISTS
                FOR (e:Entity) REQUIRE e.id IS UNIQUE
                """)
                
                # Text property index on Entity.display_name
                session.run("""
                CREATE INDEX entity_name_index IF NOT EXISTS
                FOR (e:Entity) ON (e.display_name)
                """)
                
                # Vector index on Entity.embedding (nomic-embed-text is 768-dimensional, cosine similarity)
                session.run("""
                CREATE VECTOR INDEX entity_embeddings IF NOT EXISTS
                FOR (e:Entity) ON (e.embedding)
                OPTIONS {
                  indexConfig: {
                    `vector.dimensions`: 768,
                    `vector.similarity_function`: 'cosine'
                  }
                }
                """)
                print("Indexes and constraints configured successfully.")

            # 2. Extract local document texts using the parsing engine
            print(f"Parsing document library at: {DATASET_DIRECTORY}...")
            parser_engine = CloudNexusIngestionEngine(sandbox_path=DATASET_DIRECTORY)
            extracted_inventory = parser_engine.parse_all()
            
            # Map of document file names to their raw parsed text content
            doc_texts = {}
            for file_name, doc in extracted_inventory.items():
                doc_texts[file_name] = doc.raw_text_content
                print(f" -> Parsed document text for: {file_name} ({len(doc.raw_text_content)} chars)")

            # 3. Retrieve all nodes to compute embeddings and update properties
            with driver.session() as session:
                print("Retrieving entities from database...")
                result = session.run("MATCH (e:Entity) RETURN e.id AS id, e.label AS label, e.display_name AS display_name")
                nodes = [dict(record) for record in result]
                
                print(f"Generating embeddings for {len(nodes)} nodes using local Ollama model '{OLLAMA_MODEL}'...")
                for idx, node in enumerate(nodes):
                    node_id = node["id"]
                    label = node["label"]
                    display_name = node["display_name"]
                    
                    # Determine text to vectorize and set properties
                    if label == "DOCUMENT":
                        raw_text = find_matching_text(node_id, display_name, doc_texts)
                        if raw_text:
                            embed_text = f"Document: {display_name}. Content: {raw_text}"
                            # Save raw_text_content property to the node (always store full content)
                            session.run(
                                "MATCH (e:Entity {id: $id}) SET e.raw_text_content = $text",
                                id=node_id, text=raw_text
                            )
                        else:
                            embed_text = f"Document: {display_name} (ID: {node_id})"
                    else:
                        embed_text = f"{label}: {display_name} (ID: {node_id})"
                    
                    # Truncate text context to prevent exceeding Ollama's nomic-embed-text token context limit (~2048 tokens)
                    if len(embed_text) > 5000:
                        embed_text = embed_text[:5000]
                    
                    try:
                        # Vectorize text using local Ollama nomic-embed-text
                        response = ollama.embed(model=OLLAMA_MODEL, input=embed_text)
                        embedding = response.embeddings[0]
                        
                        # Write the embedding back to the node property
                        session.run(
                            "MATCH (e:Entity {id: $id}) SET e.embedding = $embedding",
                            id=node_id, embedding=embedding
                        )
                    except Exception as err:
                        print(f"Error vectorizing/indexing node {node_id}: {err}")
                    
                    if (idx + 1) % 50 == 0 or (idx + 1) == len(nodes):
                        print(f" -> Processed {idx + 1}/{len(nodes)} nodes.")

            print("\n--- INDEXING & PERSISTENCE COMPLETE ---")
            print("Hybrid indexing successfully populated and registered in Neo4j.")

    except Exception as e:
        print(f"\nError: Database indexing operations failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_hybrid_indexing()
