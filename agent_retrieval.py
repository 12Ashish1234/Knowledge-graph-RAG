import os
import sys
import json
import ollama
from neo4j import GraphDatabase

# Neo4j connection configuration
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# Ollama models
GENERATOR_MODEL = "gemma4:31b-cloud"
EMBEDDING_MODEL = "nomic-embed-text:latest"

def classify_intent(query: str) -> str:
    """
    Classifies the user query intent to route either to Cypher path traversal or Vector similarity search.
    """
    system_prompt = """
    You are a system routing agent for an automotive requirements GraphRAG system.
    Analyze the user's query and classify it into one of two retrieval strategies:
    - CYPHER: Select this if the query requires finding relationships, tracing dependencies, traversing connections between DTC codes, signals, hardware components, or documents, or mapping paths.
    - VECTOR: Select this if the query asks for general descriptions, conceptual explanations, or safety safety-critical system guidelines (e.g. general explanations of ISO 26262), or simple keyword matches.

    Respond with ONLY the word "CYPHER" or "VECTOR". Do not include any explanations, formatting, or punctuation.
    """
    try:
        response = ollama.chat(
            model=GENERATOR_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ],
            options={"temperature": 0.0}
        )
        result = response.message.content.strip().upper()
        if "CYPHER" in result:
            return "CYPHER"
        return "VECTOR"
    except Exception as e:
        print(f"Error during intent classification, defaulting to VECTOR: {e}")
        return "VECTOR"

def generate_cypher(query: str) -> str:
    """
    Translates the user query into a valid Neo4j Cypher query.
    """
    system_prompt = """
    You are an expert Neo4j Cypher query generator for an automotive requirements knowledge graph.
    Convert the user's natural language question into a single, valid, precise Cypher query.
    Do NOT output markdown blocks, conversational introductions, or trailing explanations. Return ONLY the Cypher query.

    Database Schema:
    - Label: :Entity
    - Subclasses (additional labels):
      * :DOCUMENT (represents specifications or workbook sheets)
      * :HARDWARE_ID (represents components/nodes)
      * :SIGNAL (represents network frames/signals)
      * :DTC_CODE (represents diagnostic trouble codes)

    Properties on :Entity (and all subclasses):
      * id: string, unique lowercase ID (e.g., 'p2122', 'iso26262', 'ecu_etc_pedal_command', etc.)
      * display_name: string, human-readable name
      * raw_text_content: string (only present on :DOCUMENT nodes, stores the parsed document text)

    Relationship Types:
      * GOVERNED_BY: DOCUMENT is governed by another safety regulation, or SIGNAL/DTC_CODE is governed by a DOCUMENT.
      * MAPS_TO: SIGNAL maps to a HARDWARE_ID, or DTC_CODE maps to a SIGNAL/HARDWARE_ID.
      * REFERENCES: DOCUMENT references another DOCUMENT, or hardware references a signal.
      * CALIBRATES: Calibration signal or component calibration parameters.

    Query Formatting Rules:
    1. Match node IDs case-insensitively or lowercase them. E.g. use `WHERE e.id = 'p2122'` or `WHERE toLower(e.id) CONTAINS 'p2122'`.
    2. When returning paths, limit the depth if needed (e.g., `-[r:MAPS_TO*1..3]-`).
    3. Always return nodes and relationships (e.g., `RETURN source, r, target` or `RETURN path`).
    4. Do not make up relationship types or properties.
    5. Unless the direction of the relationship is strictly specified and critical, write direction-agnostic queries using undirected relationship patterns like `-[r]-` or `-[r:MAPS_TO]-` instead of `-[r]->` or `<-[r]-`. This ensures queries return results regardless of edge direction.

    Examples:
    - Question: "Show signals mapping to etc_actuator_status"
      Cypher: MATCH (s:SIGNAL)-[r:MAPS_TO]-(d:Entity {id: 'etc_actuator_status'}) RETURN s, r, d
    - Question: "What is DTC P2122 connected to?"
      Cypher: MATCH (d:DTC_CODE {id: 'p2122'})-[r]-(n:Entity) RETURN d, r, n LIMIT 10
    - Question: "Trace path from iso26262 to DTC P2104"
      Cypher: MATCH path = shortestPath((doc:DOCUMENT {id: 'iso26262'})-[*..5]-(dtc:DTC_CODE {id: 'p2104'})) RETURN path
    """
    try:
        response = ollama.chat(
            model=GENERATOR_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ],
            options={"temperature": 0.0}
        )
        cypher = response.message.content.strip()
        # Clean markdown wrappers if returned
        if cypher.startswith("```"):
            lines = cypher.split("\n")
            if lines[0].startswith("```cypher") or lines[0].startswith("```"):
                cypher = "\n".join(lines[1:-1]).strip()
        return cypher
    except Exception as e:
        print(f"Error during Cypher query generation: {e}")
        return ""

def run_cypher_query(cypher: str) -> list:
    """
    Executes Cypher query on Neo4j safely and returns serialized records.
    """
    print(f"Executing Cypher: {cypher}")
    try:
        with GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD)) as driver:
            driver.verify_connectivity()
            with driver.session() as session:
                result = session.run(cypher)
                records = []
                for record in result:
                    item = {}
                    for key, val in record.items():
                        # Format Node/Relationship/Path objects safely
                        if hasattr(val, "labels"):
                            item[key] = {
                                "id": val.get("id"),
                                "label": val.get("label"),
                                "display_name": val.get("display_name"),
                                "labels": list(val.labels)
                            }
                        elif hasattr(val, "type"):
                            item[key] = {
                                "type": val.type,
                                "properties": dict(val.items())
                            }
                        elif hasattr(val, "nodes"):
                            item[key] = {
                                "nodes": [{"id": n.get("id"), "label": n.get("label"), "display_name": n.get("display_name")} for n in val.nodes],
                                "relationships": [{"type": r.type, "properties": dict(r.items())} for r in val.relationships]
                            }
                        else:
                            item[key] = val
                    records.append(item)
                return records
    except Exception as e:
        print(f"Cypher execution failed: {e}")
        return [{"error": str(e)}]

def run_vector_search(query: str, limit: int = 5) -> list:
    """
    Vectorizes the query using Ollama and runs a similarity search against Neo4j indexes.
    """
    print(f"Running vector search for query: '{query}'...")
    try:
        # Embed query text
        response = ollama.embed(model=EMBEDDING_MODEL, input=query)
        query_vector = response.embeddings[0]
        
        # Run similarity query
        cypher = """
        CALL db.index.vector.queryNodes('entity_embeddings', $limit, $query_vector)
        YIELD node, score
        RETURN node.id AS id, node.label AS label, node.display_name AS display_name, 
               node.raw_text_content AS text, score
        """
        with GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD)) as driver:
            with driver.session() as session:
                result = session.run(cypher, limit=limit, query_vector=query_vector)
                return [dict(record) for record in result]
    except Exception as e:
        print(f"Vector search execution failed: {e}")
        return []

def synthesize_response(query: str, cypher_context: list, vector_context: list) -> str:
    """
    Compiles structural and semantic context and runs synthesis via Ollama.
    """
    print("Synthesizing final response...")
    context_str = ""
    
    if cypher_context and not (len(cypher_context) == 1 and "error" in cypher_context[0]):
        context_str += "--- STRUCTURAL GRAPH RELATIONSHIPS (NEO4J CYPHER RESULTS) ---\n"
        for item in cypher_context:
            context_str += f"{json.dumps(item)}\n"
        context_str += "\n"
        
    if vector_context:
        context_str += "--- SEMANTIC TEXT SEGMENTS (NEO4J VECTOR INDEX RESULTS) ---\n"
        for item in vector_context:
            text_snippet = item.get("text", "")
            if text_snippet:
                text_snippet = text_snippet[:3000] + "..." if len(text_snippet) > 3000 else text_snippet
            context_str += f"Entity: {item['display_name']} ({item['label']}, ID: {item['id']})\n"
            if text_snippet:
                context_str += f"Content: {text_snippet}\n"
            context_str += f"Similarity Score: {item['score']:.4f}\n\n"

    system_prompt = """
    You are a professional automotive systems engineering and safety standard verification assistant.
    Answer the user's query using the provided context containing Neo4j graph relationships (Cypher results) and semantic text segments (Vector results).
    
    Guidelines:
    1. Base all answers strictly on the context details. If the context does not contain enough information, state it clearly. Do not make up engineering details.
    2. Reference specific entity IDs (e.g. DTC codes like P2122, signals, documents like ISO 26262) and relationship types (e.g. MAPS_TO, GOVERNED_BY).
    3. Output in clean, readable Markdown format with bold text, tables, or bullet lists where appropriate.
    """
    
    user_content = f"User Query: {query}\n\n{context_str}"
    
    try:
        response = ollama.chat(
            model=GENERATOR_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            options={"temperature": 0.2}
        )
        return response.message.content.strip()
    except Exception as e:
        return f"Error during response synthesis: {e}"

def query_pipeline(query: str) -> dict:
    """
    Orchestrates the entire Multi-Agent GraphRAG query execution flow.
    """
    print(f"\n[QUERY RECEIVED] '{query}'")
    intent = classify_intent(query)
    print(f" -> Classified Intent Strategy: {intent}")
    
    cypher_query = ""
    cypher_results = []
    vector_results = []
    
    if intent == "CYPHER":
        cypher_query = generate_cypher(query)
        if cypher_query:
            cypher_results = run_cypher_query(cypher_query)
        else:
            print(" -> Cypher translation empty, falling back to vector search.")
            vector_results = run_vector_search(query)
    else:
        vector_results = run_vector_search(query)
        
    final_response = synthesize_response(query, cypher_results, vector_results)
    
    return {
        "query": query,
        "intent": intent,
        "cypher_query": cypher_query,
        "cypher_results": cypher_results,
        "vector_results": vector_results,
        "response": final_response
    }

if __name__ == "__main__":
    print("=" * 60)
    print("Automotive requirements GraphRAG Multi-Agent Assistant CLI")
    print("=" * 60)
    
    # Check if run with arguments
    if len(sys.argv) > 1:
        user_query = " ".join(sys.argv[1:])
        result = query_pipeline(user_query)
        print("\n" + "="*40 + " ANSWER " + "="*40)
        print(result["response"])
        print("="*88)
        sys.exit(0)
        
    # Interactive CLI loop
    print("Type your query or 'exit' / 'quit' to close the assistant.\n")
    while True:
        try:
            user_input = input("GraphRAG Assistant> ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "quit"]:
                print("Exiting. Have a great day!")
                break
                
            result = query_pipeline(user_input)
            print("\n" + "="*40 + " ANSWER " + "="*40)
            print(result["response"])
            print("="*88 + "\n")
        except KeyboardInterrupt:
            print("\nExiting. Have a great day!")
            break
        except Exception as err:
            print(f"Error executing loop: {err}")
