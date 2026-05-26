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
1.  **Ingestion Stage ([parser.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/parser.py))**: Extracts semantic tables preserving 2D coordinate lists alongside raw text narratives via [CloudNexusIngestionEngine](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/parser.py#L8).
2.  **Extraction Stage ([extraction_agent.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/extraction_agent.py))**: Leverages the local Ollama LLM ([CloudGraphExtractionAgent](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/extraction_agent.py#L9)) to discover complex engineering links and outputs [cloud_graph_blueprint.json](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/cloud_graph_blueprint.json).
3.  **Persistence Layer ([db_ingestion.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/db_ingestion.py))**: Loads structures into Neo4j.
4.  **Hybrid Indexing Layer ([db_indexing.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/db_indexing.py))**: Maps row-level context and builds semantic embeddings.
5.  **Multi-channel Retrieval Orchestration ([agent_retrieval.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/agent_retrieval.py))**: Connects users to the graph.

---

## 🛠 Future Architectural Improvements

Although our dense vector + sparse keyword/text search successfully handles row-level workbook mapping and timing boundaries, several improvements can be introduced as the codebase grows:

### 1. Hierarchical Graph Chunking (Document Chunking)
*   **Limitation**: Currently, large documents (like pdfs or sheets) are stored on a single node and truncated to 5,000 characters for vector embedding, which dilutes semantic retrieval signals.
*   **Improvement**: Introduce `RequirementChunk` or `DocumentSection` nodes connected to parent `DOCUMENT` nodes via `PART_OF` relationships. Each chunk node gets its own precise vector embedding. During retrieval, vector search matches specific chunks, and we traverse the `PART_OF` and `MENTIONED_IN` edges to pull the surrounding context.

### 2. Few-Shot Text-to-Cypher Enhancements
*   **Limitation**: Natural language to Cypher translation relies on zero-shot instructions, which can occasionally output invalid Cypher syntax or fail to resolve relationships for complex, nested questions.
*   **Improvement**: Provide the Cypher generator with a few-shot prompt template containing exact question-to-Cypher translations (e.g. specific examples of signal-to-hardware trace, compliance check, and shortest path calculations). Incorporate a dry-run validator that compiles the Cypher query locally and fixes syntax errors before executing on the database.

### 3. Dynamic Graph Merging & Entity Resolution
*   **Limitation**: Re-running the pipeline currently clears the database and builds the graph from scratch.
*   **Improvement**: Implement an incremental ingestion model. As new document packages are dropped in the sandbox, the agent resolves overlapping entities (e.g., merging a newly imported specification's signal with an existing signal in the database) using LLM-based entity resolution rules, rather than duplicating nodes.

### 4. Automated Compliance Auditing Agents
*   **Limitation**: The current assistant is reactive (only answers user queries).
*   **Improvement**: Build an active, background compliance agent that periodically traverses the graph to scan for configuration conflicts. For instance, if a signal is mapped with a functional safety limit of 10ms in a compliance document (`iso26262`), but the communication workbook (`CAN_Matrix`) lists it as being transmitted on a 50ms task scheduler, the agent can auto-flag this compliance violation in the frontend dashboard.