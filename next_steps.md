# Project Use Case Analysis & Next Steps Roadmap

## 📌 Deep-Dive Use Case Analysis

This project implements a **GraphRAG (Graph-based Retrieval-Augmented Generation)** conversational framework focused on **automotive requirements validation, compliance tracing, and diagnostic verification**. 

### The Problem in Automotive Systems Engineering
In large-scale automotive manufacturing, design validation, compliance mapping (e.g., ISO 26262), and diagnostic troubleshooting (DTCs) are heavily fragmented. Engineering details are scattered across files:
*   `.xlsx` files mapping communication signals and sensor matrix grids.
*   `.docx` specs detailing functional software architectures.
*   `.pdf` files outlining rigorous international safety requirements.

Traditional vector database RAG architectures parse these documents by slicing text into flat chunks, losing critical spatial references and connection topology. As a result, questions requiring multi-hop reasoning (such as *"If a calibration sensor mapped in a workbook sheet is modified, what communication signals and DTC diagnostic trouble codes are impacted?"*) cannot be answered reliably.

### The GraphRAG Solution
1.  **Ingestion Stage ([parser.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/backend/ingestion/parser.py))**: Extracts semantic tables preserving 2D coordinate lists alongside raw text narratives via [CloudNexusIngestionEngine](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/backend/ingestion/parser.py).
2.  **Extraction Stage ([extraction_agent.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/backend/ingestion/extraction_agent.py))**: Leverages the local Ollama LLM ([CloudGraphExtractionAgent](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/backend/ingestion/extraction_agent.py)) to discover complex engineering links and compile [cloud_graph_blueprint.json](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/cloud_graph_blueprint.json) using dynamic schemas and state-aware cross-document registries.
3.  **Persistence Layer ([loader.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/backend/database/loader.py))**: Loads dynamic structures and labels into Neo4j.
4.  **Hybrid Indexing Layer ([indexer.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/backend/database/indexer.py))**: Maps row-level context, links references on the base `:Entity` label, and builds semantic vector embeddings.
5.  **Multi-channel Retrieval Orchestration ([agent.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/backend/retrieval/agent.py))**: Connects users to the graph via label-agnostic Cypher queries and hybrid vector/keyword retrieval.

---

## 🛠 Future Architectural Improvements

### 1. Unified Ontology Mapping & Schema Registry
*   **Limitation**: With a fully dynamic, LLM-generated schema, node labels (e.g. `CAN_MESSAGE` vs `CAN_FRAME`) and relationship types (e.g. `CALIBRATES` vs `CALIBRATION_OF`) can vary slightly across runs or different document formats.
*   **Improvement**: Implement an Ontology Mapping Layer or Schema Registry. A background LLM agent maps dynamic labels to standard canonical categories (e.g., alias resolving `CAN_FRAME` -> `CAN_MESSAGE`) or validates the generated blueprint against a set of system-level ontology rules before ingesting to Neo4j.

### 2. Multi-Agent Consensus for Relationship Extraction
*   **Limitation**: Zero-shot extraction using a single LLM pass can occasionally result in hallucinations, missing edges, or parsing failures.
*   **Improvement**: Deploy a multi-agent consensus team (e.g., an Extractor Agent, a Critic Agent, and a Resolver Agent). The Extractor generates the nodes and edges, the Critic flags missing connections or invalid IDs, and the Resolver consolidates the feedback to produce a highly precise, validated graph.

### 3. Hierarchical Graph Chunking
*   **Limitation**: Currently, large specifications are stored on a single node and truncated to 5,000 characters for vector embedding, which dilutes semantic retrieval signals.
*   **Improvement**: Introduce `RequirementChunk` or `DocumentSection` nodes connected to parent document nodes via `PART_OF` relationships. Each chunk node gets its own vector embedding, allowing the retriever to search specific chunks and traverse structural paths to build rich context.

### 4. Few-Shot Text-to-Cypher Enhancements & Dry-Run Validator
*   **Limitation**: Natural language to Cypher translation relies on zero-shot instructions, which can occasionally output invalid Cypher syntax or fail to resolve relationships for complex questions.
*   **Improvement**: Provide the Cypher generator with a few-shot prompt template containing exact question-to-Cypher translations. Inject a dry-run validator that executes `EXPLAIN` on the generated Cypher locally and auto-corrects any database compilation errors.

### 5. Incremental Ingestion & Entity Resolution
*   **Limitation**: Re-running the pipeline currently clears the database and builds the graph from scratch.
*   **Improvement**: Implement an incremental ingestion model. As new document packages are dropped in, the agent resolves overlapping entities (e.g., merging a newly imported specification's signal with an existing signal in the database) using LLM-based entity resolution rules, rather than duplicating nodes.