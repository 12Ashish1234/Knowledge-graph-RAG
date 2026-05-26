# Nexus GraphRAG Ingestion Framework (Automotive Requirements Architecture)

## 📌 Project Overview & Requirement Context

In the automotive and embedded systems engineering domains, extracting actionable requirements from stakeholder documentation is an arduous, error-prone manual process. System specifications are rarely contained in a single monolithic document; instead, they are delivered as highly uncoordinated, unstructured multi-file packages containing Word documents (`.docx`), multi-sheet technical workbooks (`.xlsx`), complex safety compliance protocols (`.pdf`), and control-loop architectural diagrams.

### The Problem

*   **Interconnected Webs:** Documents within a single vendor's package reference one another (e.g., a cell in an asset matrix sheet points to a line item in a communication frame map, which is governed by a functional safety threshold in a PDF specification).
*   **Unstructured Inconsistencies:** No two vendors follow the same structure. Text, tabular matrices, and visual diagrams layout specifications vary fundamentally across packages.
*   **Traditional RAG Limitations:** Standard Retrieval-Augmented Generation (RAG) splits text into flat chunks and dumps them into traditional vector databases. This process strips out structural edges and multi-hop dependency paths, preventing AI assistants from accurately tracing systemic impact analysis (e.g., *"If this sensor calibration constant changes, what network message signals are corrupted?"*).

### The Solution

This application builds a hybrid architecture combining Layout-Aware Multi-Document Ingestion, a local Multimodal Relationship Extraction Agent, an active Graph Database (Neo4j), and a multi-channel Dense + Sparse Hybrid Search Retrieval Engine. By transforming unstructured engineering files into a highly connected schema of Nodes (Entities) and Edges (Relationships), the system can traverse multi-hop paths to provide absolute contextual intelligence to an interactive AI web assistant.

---

## 🛠 Project Blueprint Architecture

```text
       [Unstructured Sandbox Dataset] 
                     │
                     ▼
 1. Layout Ingestion Layer (CloudNexusIngestionEngine in backend/ingestion/parser.py)
                     │ ──► Parses tables/paragraphs preserving geometry
                     ▼
 2. Relationship Discovery Layer (CloudGraphExtractionAgent in backend/ingestion/extraction_agent.py)
                     │ ──► Triggers Ollama (Gemma model) to extract graph blueprint JSON
                     ▼
 3. Graph Database Load (backend/database/loader.py)
                     │ ──► Ingests nodes and edges to Neo4j
                     ▼
 4. Unified Indexing Layer (backend/database/indexer.py)
                     │ ──► Extracts row-level context matches & MENTIONED_IN relations
                     │ ──► Generates local 768-dim nomic vector embeddings
                     ▼
 5. Hybrid Retrieval Orchestrator (backend/retrieval/agent.py)
                     │ ──► Routes search via Vector (Dense) + Keyword/Text (Sparse) + Cypher (Path)
                     ▼
 6. API Server (backend/app.py) & Web Demo Dashboard (frontend/ src/app/page.js)
```

---

## 📁 Repository Directory Structure & File Modules

Below is the directory map layout for the workspace root, along with an explanation of what each module handles:

```text
Knowledge-Graph/
├── nexus_production_scale_dataset/   # Core source directory for vendor artifacts
│   ├── ETC_Comms_and_Signal_Mapping.xlsx
│   ├── ETC_Component_and_Sensor_Matrix.xlsx
│   ├── ISO26262_ETC_Compliance_Amd.pdf
│   ├── Nexus_ETC_Software_SOW_2026.pdf
│   └── Nexus_Mstr_Sys_Specs_ETC_v4.2.docx
├── frontend/                          # Material UI Next.js Web Frontend
│   └── src/app/page.js                # Core dashboard and relational inspector UI
├── backend/                           # Restructured Python Backend Package
│   ├── __init__.py
│   ├── app.py                         # Flask REST API server mapping API requests
│   ├── config.py                      # Central configurations (credentials, models, paths)
│   ├── core/                          # Core Data Validation Models
│   │   ├── __init__.py
│   │   ├── models.py                  # Pydantic schema for parsed document payloads
│   │   └── graph_models.py            # Pydantic schema for Graph nodes & edges
│   ├── ingestion/                     # Parsing and Extraction Package
│   │   ├── __init__.py
│   │   ├── parser.py                  # Layout-aware extraction engine
│   │   ├── extraction_agent.py        # Relation discovery agent using Ollama
│   │   └── builder.py                 # Compiles layout parsing into JSON blueprint manifest
│   ├── database/                      # DB Loaders and Indexers Package
│   │   ├── __init__.py
│   │   ├── loader.py                  # Handles loading the JSON blueprint into Neo4j
│   │   └── indexer.py                 # Rebuilds indices, maps row contexts, and embeds text
│   └── retrieval/                     # Search Orchestration Package
│       ├── __init__.py
│       └── agent.py                   # Multi-channel hybrid retriever and CLI
├── requirements.txt                   # Backend Python requirements list
└── README.md                          # Project overview and instruction guide
```

---

## 🔑 Crucial Notes About the Implementation

1.  **Dense + Sparse Hybrid Search Retrieval**: By running vector similarity (dense capture), exact regex alphanumeric lookup (sparse identifiers like CAN ID `0x100` or Asset `HW-NODE-012`), and term-overlap keyword searches concurrently, the retrieval orchestrator ensures precise requirements and general guidelines are captured without context dilution.
2.  **Row-Level Specificity**: Spreadsheets are parsed and indexed at the row level. Instead of storing a large workbook as a single massive text chunk, individual rows are mapped to relevant nodes as properties.
3.  **Deterministic Local Guardrails**: The pipeline operates entirely offline using local Ollama endpoints (Gemma 4 and Nomic Embeddings) and a local Neo4j Docker database, keeping intellectual property secure and responses cost-efficient.

---

## 🚀 How to Set Up and Run the Application

### Prerequisites

#### 1. Ollama Models Setup
Ensure Ollama is running locally and has the required models pulled:
```bash
ollama pull gemma4:31b-cloud
ollama pull nomic-embed-text:latest
```

#### 2. Neo4j Database Setup (via Docker)
Start the Neo4j database container locally with default credentials (`neo4j/password`) by running:
```bash
docker run \
    -d \
    --name neo4j-graphrag \
    -p 7474:7474 -p 7687:7687 \
    -e NEO4J_AUTH=neo4j/password \
    -e NEO4J_PLUGINS='["apoc"]' \
    neo4j:5.20.0
```
This binds:
* **Bolt Connection**: `bolt://localhost:7687` (interfaced by our backend loader and query scripts)
* **Neo4j Browser GUI**: `http://localhost:7474` (open this in your browser to interactively query and visualize nodes and paths with user: `neo4j` / pass: `password`)


### Step 1: Install Dependencies

Install the backend Python dependencies:
```bash
.venv/bin/pip install -r requirements.txt
```

Install frontend Node dependencies:
```bash
cd frontend && npm install
cd ..
```

### Step 2: Build and Index the Graph

Run all commands from the root directory of the project using the standard python module execution (`-m` flag) to ensure imports resolve correctly:

1. Compile the architectural manifest:
   ```bash
   .venv/bin/python -m backend.ingestion.builder
   ```
2. Persist the blueprint into Neo4j:
   ```bash
   .venv/bin/python -m backend.database.loader
   ```
3. Generate row-level contexts, links, and vector embeddings:
   ```bash
   .venv/bin/python -m backend.database.indexer
   ```

### Step 3: Run the Web Application

1. Start the Flask API server:
   ```bash
   .venv/bin/python -m backend.app
   ```
   *Binds to port http://localhost:5000*

2. Start the Next.js Dev server:
   ```bash
   cd frontend && npm run dev
   ```
   *Binds to port http://localhost:3000*

3. Open **[http://localhost:3000](http://localhost:3000)** in your web browser. Type your queries (e.g. asking about `HW-NODE-012` vendor, message ID `0x100` byte order, or SOW execution bounds) and check the **Relational Inspector** panel to see the live graph-traversal execution logs under the hood!