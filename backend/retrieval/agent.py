import os
import sys
import json
import re
import ollama
from neo4j import GraphDatabase
from backend.config import NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD, GENERATOR_MODEL, EMBEDDING_MODEL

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

def get_active_schema() -> dict:
    """
    Queries Neo4j dynamically for the currently active node labels and relationship types.
    """
    labels = []
    rel_types = []
    try:
        with GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD)) as driver:
            with driver.session() as session:
                # Get labels
                label_result = session.run("CALL db.labels()")
                labels = [record[0] for record in label_result]
                
                # Get relationship types
                rel_result = session.run("CALL db.relationshipTypes()")
                rel_types = [record[0] for record in rel_result]
    except Exception as e:
        print(f"Error fetching active database schema: {e}")
        
    return {
        "labels": labels,
        "relationship_types": rel_types
    }

def generate_cypher(query: str, schema: dict = None) -> str:
    """
    Translates the user query into a valid Neo4j Cypher query using the active schema.
    """
    if not schema:
        schema = {"labels": [], "relationship_types": []}
        
    labels_str = ", ".join(schema.get("labels", []))
    rel_types_str = ", ".join(schema.get("relationship_types", []))

    system_prompt = f"""
    You are an expert Neo4j Cypher query generator for an automotive requirements knowledge graph.
    Convert the user's natural language question into a single, valid, precise Cypher query.
    Do NOT output markdown blocks, conversational introductions, or trailing explanations. Return ONLY the Cypher query.

    Database Schema:
    - Base Label: :Entity (All nodes in the database have this label)
    - Active Sub-labels (Do NOT use other labels): {labels_str}
    - Active Relationship Types (Do NOT use other types): {rel_types_str}
    
    Properties on :Entity (and all subclasses):
      * id: string, unique lowercase ID (e.g., 'p2122', 'iso26262', 'ecu_etc_pedal_command', 'hw_node_012')
      * display_name: string, human-readable name
      * raw_text_content: string (stores matching document text, spreadsheet rows, or narrative paragraphs)

    Query Formatting Rules:
    1. Case-Insensitive String Filtering: Always use `toLower(node.property) CONTAINS 'lowercase_value'` for string filtering (e.g., display name, raw text content) to prevent casing mismatches.
    2. Active Relationship Constraints: When matching paths or relationship edges, you MUST ONLY use relationship types present in the Active Relationship Types list above. If a relationship type isn't present in the list, write an undirected general relationship `-[r]-` or choose the most appropriate one from the list.
    3. Avoid Speculative / Restrictive Target Filters: NEVER filter target nodes by descriptive words from the question like 'communication sheet', 'vendor', 'sourcing', or 'calibration' (e.g., do NOT add `WHERE toLower(target.display_name) CONTAINS 'communication sheet'`). Simply match the primary node and return its entire 1-hop neighborhood (e.g., `MATCH (dtc:Entity)-[r]-(target:Entity) WHERE toLower(dtc.id) CONTAINS 'p2001' RETURN dtc, r, target`) and let the synthesizer extract the target sheet or pin from the returned graph context.
    4. Flexible ID Matching & Separator Normalization: Node IDs in the database often have prefixes or suffixes (e.g., DTCs are stored as 'dtc_p2001' instead of 'p2001', and signals have prefixes like 'sig_'). Additionally, database IDs strictly use underscores ('_') instead of hyphens ('-'). Therefore:
       - Always match IDs using case-insensitive CONTAINS checks (e.g., `WHERE toLower(e.id) CONTAINS 'p2001'`) rather than exact equality.
       - Always replace any hyphens in user-requested IDs with underscores (e.g., if the user asks for 'HW-NODE-005', write `WHERE toLower(e.id) CONTAINS 'hw_node_005'` instead of 'hw-node-005').
    5. Always return nodes and relationships (e.g., `RETURN source, r, target` or `RETURN path`).
    6. Limit Path Traversal Depth: NEVER perform completely unbounded variable-length path searches (like `-[r*]-` or `-[*]-`). When tracing paths or dependencies, always specify a maximum depth limit of at most 3 to 4 hops (e.g., `-[r*..3]-` or `-[*..4]-`) to prevent database timeout.
    7. Enforce Standard Variable Names: When matching a single edge, always name the primary node `source` (or a specific type like `sig`, `dtc`), the relationship `r`, and the adjacent node `target`. Avoid changing variable names between runs (like `hw`, `c`, `cal`, `affected`, or `n`) to keep the query syntax highly consistent.
    8. Avoid Redundant Filter Clauses: Do not generate speculative `OR` clauses in the `WHERE` statement matching display name or text content (e.g. `OR toLower(e.display_name) CONTAINS '...'`) if a primary ID filter is already specified, unless the user query explicitly demands fallback matching.

    Examples:
    - Question: "Show signals mapping to etc_actuator_status"
      Cypher: MATCH (source:Entity)-[r:MAPS_TO]-(target:Entity {{id: 'etc_actuator_status'}}) RETURN source, r, target
    - Question: "What is DTC P2122 connected to?"
      Cypher: MATCH (source:Entity {{id: 'p2122'}})-[r]-(target:Entity) RETURN source, r, target LIMIT 10
    - Question: "Trace path from accelerator_pedal_signal to its software mitigations"
      Cypher: MATCH path = (sig:Entity {{id: 'accelerator_pedal_signal'}})-[:MAPS_TO|BINDS_TO|DEPENDS_ON|TRIGGERS*..4]-(target:Entity) RETURN path
    - Question: "Find communication sheet target for DTC ID P2001"
      Cypher: MATCH (source:Entity {{id: 'p2001'}})-[r]-(target:Entity) WHERE toLower(target.display_name) CONTAINS 'communication sheet' OR toLower(target.raw_text_content) CONTAINS 'communication sheet' RETURN source, r, target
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
                            node_dict = {
                                "id": val.get("id"),
                                "label": val.get("label"),
                                "display_name": val.get("display_name"),
                                "labels": list(val.labels)
                            }
                            # Merge custom properties
                            for pk, pv in val.items():
                                if pk != "embedding":
                                    node_dict[pk] = pv
                            item[key] = node_dict
                        elif hasattr(val, "type"):
                            item[key] = {
                                "type": val.type,
                                "properties": dict(val.items())
                            }
                        elif hasattr(val, "nodes"):
                            path_nodes = []
                            for n in val.nodes:
                                n_dict = {
                                    "id": n.get("id"),
                                    "label": n.get("label"),
                                    "display_name": n.get("display_name")
                                }
                                for pk, pv in n.items():
                                    if pk != "embedding":
                                        n_dict[pk] = pv
                                path_nodes.append(n_dict)
                            item[key] = {
                                "nodes": path_nodes,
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

def run_keyword_search(query: str, limit: int = 5) -> list:
    """
    Searches for exact alphanumeric keywords/identifiers from the query inside Neo4j node properties.
    """
    print(f"Running keyword search for query: '{query}'...")
    # Extract terms that look like codes, addresses, hex values, error codes, etc.
    words = re.findall(r'[a-zA-Z0-9_\-\.]+', query)
    keywords = []
    for w in words:
        w_strip = w.strip().strip(".,;:?!'\"()[]{}")
        if len(w_strip) < 3:
            continue
        
        has_digit = any(c.isdigit() for c in w_strip)
        has_alpha = any(c.isalpha() for c in w_strip)
        is_hex = w_strip.lower().startswith("0x")
        has_separator = "-" in w_strip or "_" in w_strip
        
        if (is_hex or 
            has_separator or 
            (has_digit and has_alpha) or 
            (has_digit and len(w_strip) >= 3)):
            keywords.append(w_strip.lower())
            
    if not keywords:
        return []
        
    print(f" -> Extracted keywords: {keywords}")
    results = []
    seen_ids = set()
    
    try:
        with GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD)) as driver:
            with driver.session() as session:
                for kw in keywords:
                    cypher = """
                    MATCH (e:Entity)
                    WHERE toLower(e.id) CONTAINS $kw 
                       OR toLower(e.display_name) CONTAINS $kw 
                       OR toLower(e.raw_text_content) CONTAINS $kw
                    RETURN e.id AS id, e.label AS label, e.display_name AS display_name, 
                           e.raw_text_content AS text
                    LIMIT $limit
                    """
                    res = session.run(cypher, kw=kw, limit=limit)
                    for record in res:
                        item = dict(record)
                        if item["id"] not in seen_ids:
                            seen_ids.add(item["id"])
                            item["score"] = 1.0  # high confidence match
                            results.append(item)
    except Exception as e:
        print(f"Keyword search execution failed: {e}")
        
    return results[:limit]

def run_text_search(query: str, limit: int = 5) -> list:
    """
    Runs a word-overlap (TF-IDF style) sparse text search across all database nodes in Python.
    """
    print(f"Running text search for query: '{query}'...")
    stopwords = {"according", "what", "is", "the", "for", "of", "to", "in", "and", "a", "an", "on", "at", "by", "with", "from"}
    words = re.findall(r'[a-zA-Z0-9]+', query.lower())
    query_terms = [w for w in words if len(w) >= 2 and w not in stopwords]
    
    if not query_terms:
        return []
        
    results = []
    try:
        with GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD)) as driver:
            with driver.session() as session:
                res = session.run("MATCH (n:Entity) RETURN n.id AS id, n.label AS label, n.display_name AS display_name, n.raw_text_content AS text")
                nodes = [dict(record) for record in res]
                
                scored_nodes = []
                for node in nodes:
                    node_id = (node["id"] or "").lower()
                    display_name = (node["display_name"] or "").lower()
                    text = (node["text"] or "").lower()
                    
                    score = 0
                    for term in query_terms:
                        term_score = 0
                        if term in node_id:
                            term_score += 2.0
                        if term in display_name:
                            term_score += 2.0
                        if term in text:
                            term_score += 1.0
                            term_score += min(5.0, text.count(term) * 0.1)
                        
                        score += term_score
                        
                    if score > 0.0:
                        node["score"] = score
                        scored_nodes.append(node)
                        
                scored_nodes.sort(key=lambda x: x["score"], reverse=True)
                
                # Normalize text search scores to be in [0, 1] range to combine with vector search scores
                if scored_nodes:
                    max_score = scored_nodes[0]["score"]
                    for node in scored_nodes:
                        node["score"] = 0.7 + (node["score"] / max_score) * 0.3
                        
                results = scored_nodes[:limit]
    except Exception as e:
        print(f"Text search execution failed: {e}")
        
    return results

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
        context_str += "--- SEMANTIC TEXT SEGMENTS (NEO4J HYBRID SEARCH RESULTS) ---\n"
        for item in vector_context:
            text_snippet = item.get("text", "")
            if text_snippet:
                text_snippet = text_snippet[:3000] + "..." if len(text_snippet) > 3000 else text_snippet
            context_str += f"Entity: {item['display_name']} ({item['label']}, ID: {item['id']})\n"
            if text_snippet:
                context_str += f"Content: {text_snippet}\n"
            context_str += f"Similarity Score: {item.get('score', 0.0):.4f}\n\n"

    system_prompt = """
    You are a professional automotive systems engineering and safety standard verification assistant.
    Answer the user's query using the provided context containing Neo4j graph relationships (Cypher results) and semantic text segments (Vector/Keyword results).
    
    Guidelines:
    1. Base all answers strictly on the context details. If the context does not contain enough information, state it clearly. Do not make up engineering details.
    2. Reference specific entity IDs (e.g. DTC codes like P2122, signals, documents like ISO 26262) and relationship types (e.g. MAPS_TO, GOVERNED_BY).
    3. Output Formatting: Use appropriate Markdown formatting (such as tables, bullet lists, or bold text) to present details clearly. Use Markdown tables when presenting structured parameter lists, registers, or comparisons.
    4. Completeness & Relevance: Answer all parts of the user's query. Extract and report ONLY the specific information requested in the query. Do not include unrelated node properties or extra context details from the database (e.g., file references, display names, or calibration target rows) unless they are explicitly asked for.
    """
    
    user_content = f"User Query: {query}\n\n{context_str}"
    
    try:
        response = ollama.chat(
            model=GENERATOR_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            options={"temperature": 0.0}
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
    
    # 1. Always run vector search
    vector_results = run_vector_search(query)
    
    # 2. Always run keyword search for specific alphanumeric/hex codes
    keyword_results = run_keyword_search(query)
    
    # 3. Always run text search for general words/document references
    text_results = run_text_search(query)
    
    # 4. Merge vector, keyword, and text search results into vector_results
    seen_ids = {r["id"] for r in vector_results}
    
    # Prioritize keyword and text results for hybrid merging
    for r in keyword_results + text_results:
        if r["id"] not in seen_ids:
            vector_results.append(r)
            seen_ids.add(r["id"])
            
    # Truncate semantic list to prevent exceeding LLM context
    vector_results = vector_results[:6]
    
    # 5. Run Cypher query if intent matches CYPHER
    if intent == "CYPHER":
        schema = get_active_schema()
        cypher_query = generate_cypher(query, schema)
        if cypher_query:
            cypher_results = run_cypher_query(cypher_query)
            # Handle empty cypher results
            if cypher_results and "error" in cypher_results[0]:
                print(f" -> Cypher query failed: {cypher_results[0]['error']}")
                cypher_results = []
        else:
            print(" -> Cypher translation empty.")
    else:
        print(" -> Vector routing selected.")
        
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
