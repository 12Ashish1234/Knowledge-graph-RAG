# Project Use Case Analysis & Next Steps Roadmap

## 📌 Deep-Dive Use Case Analysis

This project implements a **GraphRAG (Graph-based Retrieval-Augmented Generation)** ingestion pipeline focused on the **automotive requirements engineering and functional safety safety-critical systems**. 

### The Problem in Automotive Systems Engineering
In large-scale automotive manufacturing, design validation, compliance mapping (e.g., ISO 26262), and diagnostic troubleshooting (DTCs) are heavily fragmented. Engineering details are scattered across files:
*   `.xlsx` files mapping communication signals and sensor matrix grids.
*   `.docx` specs detailing functional software architectures.
*   `.pdf` files outlining rigorous international safety requirements.

Traditional vector database RAG architectures parse these documents by slicing text into flat chunks, losing critical spatial references and connection topology. As a result, questions requiring multi-hop reasoning (such as *"If a calibration sensor mapped in a workbook sheet is modified, what communication signals and DTC diagnostic trouble codes are impacted?"*) cannot be answered reliably.

### The GraphRAG Solution
1.  **Ingestion Stage ([parser.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/parser.py))**: Extracts semantic tables preserving 2D coordinate lists alongside raw text narratives via [CloudNexusIngestionEngine](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/parser.py#L8).
2.  **Extraction Stage ([extraction_agent.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/extraction_agent.py))**: Leverages the local Ollama LLM ([CloudGraphExtractionAgent](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/extraction_agent.py#L9)) using `gemma4:31b-cloud` to discover complex engineering links and outputs [cloud_graph_blueprint.json](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/cloud_graph_blueprint.json).

---

## 🛠 Next Steps: Phase 2 Architecture & Implementation Plan

Now that unstructured text has been successfully structured into nodes and edges in [cloud_graph_blueprint.json](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/cloud_graph_blueprint.json), the next phase is building the **Interactive GraphRAG Conversational Assistant**.

### Technical Architecture Diagram

```mermaid
graph TD
    A[cloud_graph_blueprint.json] --> B[Neo4j Ingestion Script]
    B --> C[(Neo4j Graph Database)]
    C --> D[Local Vector Index <br> nomic-embed-text]
    C --> E[Property Search Index <br> ID & Display Name]
    F[User Query] --> G{Intent Analyzer Agent}
    G -- Multi-hop Relational --> H[Text-to-Cypher Agent]
    G -- Simple Text Search --> I[Vector Retrieval Agent]
    H --> J[Execute Cypher Query]
    J --> K[Retrieve Subgraph Context]
    I --> L[Retrieve Semantic Chunks]
    K --> M[Context Merger & Synthesizer]
    L --> M
    M --> N[Ollama gemma4 Response]
```

---

### Step 3: Graph Database Persistence (Neo4j)

To persist the graph topology, we will load the JSON blueprint into Neo4j. This allows the system to traverse multi-hop pointer paths programmatically.

#### Ingestion Script Template
Here is the python ingestion model using the `neo4j` driver package to automatically generate nodes and relationships:

```python
import json
from neo4j import GraphDatabase

# Neo4j connection configuration
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "your_secure_password")

def ingest_blueprint(blueprint_path: str):
    with open(blueprint_path, "r") as f:
        blueprint = json.load(f)

    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        with driver.session() as session:
            # 1. Ingest all Entity Nodes
            node_query = """
            UNWIND $nodes AS node
            MERGE (e:Entity {id: node.id})
            ON CREATE SET 
                e.label = node.label,
                e.display_name = node.display_name
            """
            session.run(node_query, nodes=blueprint["nodes"])
            print(f"Ingested {len(blueprint['nodes'])} Entity nodes successfully.")

            # 2. Ingest all Relationship Edges
            edge_query = """
            UNWIND $edges AS edge
            MATCH (source:Entity {id: edge.source})
            MATCH (target:Entity {id: edge.target})
            CALL apoc.create.relationship(source, edge.type, {context: edge.context}, target)
            YIELD relationship
            RETURN count(*)
            """
            session.run(edge_query, edges=blueprint["edges"])
            print(f"Ingested {len(blueprint['edges'])} relationship edges successfully.")

if __name__ == "__main__":
    ingest_blueprint("cloud_graph_blueprint.json")
```

---

### Step 4: Hybrid Vector & Property Indexing

To allow semantic queries alongside precise string search hits, we will configure a hybrid index on the Neo4j database using the **local Ollama embedding models** (`nomic-embed-text:latest` or `mxbai-embed-large:latest`) already pulled on your host system:

1.  **Local Semantic Vector Index**: We can call the local Ollama embeddings API to vectorize text segments and store the resulting array in the Neo4j node properties.
    ```cypher
    // Create Neo4j Vector Index for Entity description/name properties
    CREATE VECTOR INDEX entity_embeddings IF NOT EXISTS
    FOR (e:Entity) ON (e.embedding)
    OPTIONS {
      indexConfig: {
        `vector.dimensions`: 768,
        `vector.similarity_function`: 'cosine'
      }
    }
    ```
2.  **Precise Property Index**: Ensures exact key matches (e.g. searching for hardware unit ID `ecu_etc_pedal_command` or diagnostic code `p2122`) bypass semantic guessing and resolve instantly.
    ```cypher
    CREATE CONSTRAINT unique_entity_id IF NOT EXISTS
    FOR (e:Entity) REQUIRE e.id IS UNIQUE;
    
    CREATE INDEX entity_name_index IF NOT EXISTS
    FOR (e:Entity) ON (e.display_name);
    ```

---

### Step 5: Multi-Agent Retrieval Design

When a query is submitted, an orchestration framework (like **LangGraph** or **LlamaIndex**) coordinates the retrieval via dedicated agents:

1.  **Query Intent Analyzer**: Analyzes whether a query requires path-traversal/multi-hop reasoning (e.g., *"Show dependency graph of DTC P2122"*) or is a simple lookup, routing appropriately.
2.  **Text-to-Cypher Search Agent**: Automatically writes Cypher queries matching the schema rules to pull structural entity networks (e.g., matching a target signal to its governing specifications).
3.  **Local Vector Context Assembler**: Performs vector similarity search on Ollama embedding vectors in Neo4j to extract narrative context details from the relevant nodes.
4.  **Response Synthesizer**: Merges the Cypher-extracted relations and vector search contexts, presenting a structured prompt payload to `gemma4:31b-cloud` to generate the final response.

---

## 📅 Roadmap Overview

| Phase | Milestone | Primary Tooling | Objective |
| :--- | :--- | :--- | :--- |
| **Phase 1 (Current)** | Layout Extraction | `openpyxl` / `pymupdf` / local Ollama | Parse requirements from folder, export to [cloud_graph_blueprint.json](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/cloud_graph_blueprint.json). |
| **Phase 2 (Next)** | Graph Database Load | `neo4j` Driver / Cypher script | Load blueprint elements into an active relational database. |
| **Phase 3** | Local Vector Indexing | Ollama `nomic-embed-text` | Generate and index vector properties on graph nodes locally. |
| **Phase 4** | Agentic Retrieval Loop | LangGraph / LlamaIndex / Ollama | Build Text-to-Cypher routing and conversational synthesizer. |

> [!TIP]
> Since both `nomic-embed-text:latest` and `mxbai-embed-large:latest` are already pulled in your local Ollama repository, we can implement the entire Phase 3 embedding generation pipeline **fully locally and offline** without requiring external vendor API keys (such as OpenAI or Google).

---

Would you like to start by writing the Python connection script to initialize the Neo4j database tables, or would you prefer to refine the Cypher queries for the Text-to-Cypher agent interface first?