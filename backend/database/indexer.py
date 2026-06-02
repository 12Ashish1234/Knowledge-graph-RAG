import os
import sys
import ollama
from neo4j import GraphDatabase
from backend.ingestion.parser import CloudNexusIngestionEngine
from backend.config import NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD, EMBEDDING_MODEL, DATASET_DIRECTORY

OLLAMA_MODEL = EMBEDDING_MODEL

def find_node_context(node_id: str, display_name: str, extracted_inventory: dict) -> tuple:
    """
    Finds matching rows or paragraphs for a given node in the extracted inventory.
    Returns:
        - formatted_context: a concatenated string of matches
        - doc_node_ids: a list of document node candidate IDs (lowercased) where match was found
    """
    n_id = node_id.lower().strip()
    n_disp = display_name.lower().strip()
    
    n_id_norm = n_id.replace("_", "").replace("-", "").replace(".", "")
    n_disp_norm = n_disp.replace("_", "").replace("-", "").replace(".", "")
    
    matches = []
    doc_node_ids = set()
    
    for fname, doc in extracted_inventory.items():
        # Check sheet rows
        for sheet_name, grid in doc.tabular_data.items():
            sh_norm = sheet_name.lower().replace("_", "").replace("-", "").replace(".", "")
            
            # Check if this node is the sheet itself
            if n_id_norm == sh_norm or n_disp_norm == sh_norm:
                sheet_text = f"Sheet '{sheet_name}' data stream:\n" + "\n".join([" | ".join([str(c).strip() if c is not None else "" for c in row]) for row in grid])
                matches.append(sheet_text)
                doc_node_ids.add(sheet_name.lower())
                continue
                
            # Check individual rows
            for row in grid:
                row_str_list = [str(cell).strip() for cell in row if cell is not None]
                row_lower = [c.lower().replace("_", "").replace("-", "").replace(".", "") for c in row_str_list]
                
                # Check for match in row cells
                has_match = False
                for cell in row_lower:
                    if n_id_norm == cell or n_disp_norm == cell or n_id_norm in cell or n_disp_norm in cell:
                        has_match = True
                        break
                        
                if has_match:
                    matches.append(f"Row from sheet '{sheet_name}' (file '{fname}'): " + " | ".join(row_str_list))
                    doc_node_ids.add(sheet_name.lower())
                    
        # Check narrative paragraphs
        paragraphs = doc.raw_text_content.split("\n")
        fn_no_ext = os.path.splitext(fname.lower())[0]
        fn_norm = fname.lower().replace("_", "").replace("-", "").replace(".", "")
        fn_no_ext_norm = fn_no_ext.replace("_", "").replace("-", "").replace(".", "")
        
        # Check if node represents the file itself
        if n_id_norm == fn_norm or n_id_norm == fn_no_ext_norm or fn_no_ext_norm.startswith(n_id_norm) or n_id_norm.startswith(fn_no_ext_norm):
            matches.append(doc.raw_text_content)
            doc_node_ids.add(fn_no_ext)
            continue
            
        for para in paragraphs:
            para_strip = para.strip()
            if not para_strip:
                continue
            para_lower = para_strip.lower()
            if n_id in para_lower or n_disp in para_lower:
                # Avoid adding sheet data streams twice if they are part of raw_text_content
                if "data stream:" in para_lower or " | " in para_lower:
                    continue
                matches.append(f"Paragraph from file '{fname}': {para_strip}")
                doc_node_ids.add(fn_no_ext)
                
    if not matches:
        return "", []
        
    unique_matches = []
    seen = set()
    for m in matches:
        if m not in seen:
            unique_matches.append(m)
            seen.add(m)
            
    return "\n".join(unique_matches), list(doc_node_ids)

def find_matching_doc_node(doc_id: str, existing_docs: list) -> str:
    """Normalizes and matches doc_id to an existing DOCUMENT node ID."""
    doc_id_norm = doc_id.lower().replace("_", "").replace("-", "").replace(".", "")
    for existing in existing_docs:
        ex_norm = existing.lower().replace("_", "").replace("-", "").replace(".", "")
        if doc_id_norm == ex_norm or ex_norm.startswith(doc_id_norm) or doc_id_norm.startswith(ex_norm):
            return existing
    return None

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
                
                # Vector index on Entity.embedding (cosine similarity)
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

            # 3. Retrieve all nodes to compute embeddings and update properties
            with driver.session() as session:
                print("Retrieving entities and document nodes from database...")
                # Build a set of file-based candidate document IDs
                file_ids = []
                for fname in extracted_inventory.keys():
                    base_id = os.path.splitext(fname.lower())[0]
                    file_ids.append(base_id)
                    # Also add individual sheet names as possible targets
                    doc = extracted_inventory[fname]
                    for sheet_name in doc.tabular_data.keys():
                        file_ids.append(sheet_name.lower())
                
                # Fetch all potential document/file node IDs from Entity
                doc_result = session.run("""
                MATCH (d:Entity)
                WHERE d.label IN ['DOCUMENT', 'FILE', 'SPECIFICATION', 'Sheet']
                   OR d:DOCUMENT OR d:FILE OR d:SPECIFICATION
                   OR toLower(d.id) IN $file_ids
                RETURN d.id AS id
                """, file_ids=file_ids)
                existing_docs = [record["id"] for record in doc_result]
                
                # Fetch all Entity nodes
                result = session.run("MATCH (e:Entity) RETURN e.id AS id, e.label AS label, e.display_name AS display_name")
                nodes = [dict(record) for record in result]
                
                print(f"Generating matched text and embeddings for {len(nodes)} nodes...")
                for idx, node in enumerate(nodes):
                    node_id = node["id"]
                    label = node["label"]
                    display_name = node["display_name"]
                    
                    # Unified matching context
                    raw_text, doc_node_ids = find_node_context(node_id, display_name, extracted_inventory)
                    
                    if raw_text:
                        # Save raw_text_content on the node
                        session.run(
                            "MATCH (e:Entity {id: $id}) SET e.raw_text_content = $text",
                            id=node_id, text=raw_text
                        )
                        embed_text = f"{label}: {display_name} (ID: {node_id}). Context: {raw_text}"
                    else:
                        embed_text = f"{label}: {display_name} (ID: {node_id})"
                        
                    # Create MENTIONED_IN connections
                    for d_id in doc_node_ids:
                        matched_doc_id = find_matching_doc_node(d_id, existing_docs)
                        if matched_doc_id and matched_doc_id != node_id:
                            session.run("""
                            MATCH (source:Entity {id: $source_id})
                            MATCH (target:Entity {id: $target_id})
                            MERGE (source)-[:MENTIONED_IN]->(target)
                            """, source_id=node_id, target_id=matched_doc_id)
                    
                    # Truncate text context to prevent exceeding Ollama's token context limit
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
