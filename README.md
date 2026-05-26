# Nexus GraphRAG Ingestion Framework (Automotive Requirements Architecture)

## 📌 Project Overview & Requirement Context

In the automotive and embedded systems engineering domains, extracting actionable requirements from stakeholder documentation is an arduous, error-prone manual process. System specifications are rarely contained in a single monolithic document; instead, they are delivered as highly uncoordinated, unstructured multi-file packages containing word documents (`.docx`), multi-sheet technical workbooks (`.xlsx`), complex data specification protocols (`.pdf`), and control-loop architectural diagrams.

### The Problem

*   **Interconnected Webs:** Documents within a single vendor's package heavily reference one another (e.g., a cell in an asset sheet points to a line item in a communication frame map, which is governed by a functional safety threshold in a PDF specification).
*   **Unstructured Inconsistencies:** No two vendors follow the same structure. Text, tabular matrices, and visual diagrams layout specifications vary fundamentally across packages.
*   **Traditional RAG Limitations:** Standard Retrieval-Augmented Generation (RAG) splits text into distinct chunks and dumps them into traditional vector databases. This process strips out the structural edges and multi-hop dependency paths, preventing AI assistants from accurately tracing systemic impact analysis (e.g., *"If this sensor calibration constant changes, what network message signals are corrupted?"*).

### The Solution

This application builds a hybrid architecture combining Layout-Aware Multi-Document Parsing, a local/cloud-based Multimodal Relationship Extraction Agent Framework, and an underlying Knowledge Graph Structure (GraphRAG). By transforming a collection of unstructured engineering files into a highly connected schema of Nodes (Entities) and Edges (Relationships), the system can traverse multi-hop paths to provide absolute contextual intelligence to an AI assistant.

---

## 🛠 Project Blueprint Architecture

```text
[Vendor Document Sandbox] 
       │
       ▼
 1. Layout Parsing Layer (CloudNexusIngestionEngine)
       │ ──► Extracts Text Narratives
       │ ──► Unpacks Spreadsheet Sheets to Coordinate Matrices
       ▼
 2. Relationship Discovery Layer (CloudGraphExtractionAgent)
       │ ──► Feeds Contextual Tokens to Ollama (Gemma model)
       │ ──► Detects Implicit and Explicit Functional Edges
       ▼
 3. Graph Validation Layer ──► Persists `cloud_graph_blueprint.json` Manifest
```

---

## 📁 Repository Directory Structure & File Modules

Below is the directory map layout for the workspace root, along with an explanation of what each script handles in the ingestion pipeline:

```text
Knowledge-Graph/
├── nexus_production_scale_dataset/   # Core source directory for vendor artifacts
│   ├── ETC_Comms_and_Signal_Mapping.xlsx
│   ├── ETC_Component_and_Sensor_Matrix.xlsx
│   ├── ISO26262_ETC_Compliance_Amd.pdf
│   ├── Nexus_ETC_Software_SOW_2026.pdf
│   └── Nexus_Mstr_Sys_Specs_ETC_v4.2.docx
├── models.py                          # Intermediate Pydantic data structures
├── graph_models.py                    # Knowledge Graph contract schema
├── parser.py                          # Layout-aware extraction engine
├── extraction_agent.py                # Relation modeling agent using Ollama
├── main.py                            # Execution orchestrator entry point
├── requirements.txt                   # Dependency requirements list
└── README.md                          # Project overview and instruction guide
```

### Module Descriptions

*   [models.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/models.py) (Ingestion Intermediate Models): Contains the core data schemas using Pydantic ([ExtractedDocument](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/models.py#L4)). It structuralizes the output of Step 1 by separating raw narrative prose text from mapped 2D coordinate lists (`tabular_data`), ensuring layout tables are cleanly grouped by sheet name.
*   [graph_models.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/graph_models.py) (Knowledge Graph Contract Spec): Defines the strict mathematical layout for the finalized output graph. It forces the model to categorize elements into specific node classifications ([EntityNode](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/graph_models.py#L4): `DOCUMENT`, `SIGNAL`, `HARDWARE_ID`, or `DTC_CODE`) and directional tracking relationships ([RelationshipEdge](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/graph_models.py#L9): `REFERENCES`, `MAPS_TO`, `CALIBRATES`, or `GOVERNED_BY`).
*   [parser.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/parser.py) (Layout & Structural Parsing Engine): Houses the multi-format reading engine ([CloudNexusIngestionEngine](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/parser.py#L8)). It scans the sandbox and leverages low-level file parsers (`openpyxl`, `python-docx`, `pymupdf`) to dissect data vectors without losing their spatial cell geometry.
*   [extraction_agent.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/extraction_agent.py) (Relationship Discovery Engine): Communicates with the Ollama model instance ([CloudGraphExtractionAgent](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/extraction_agent.py#L9)). It acts as an automotive systems tool, passing the extracted data matrix sheets and text to the model to output clean graph entities.
*   [main.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/main.py) (Pipeline Execution Orchestrator): The primary automation entry point. It boots up the parser engine, tracks file processing logs, handles memory routing to the relationship loops, and packages the complete extracted schema into a single document manifest file.

---

## 🔑 Crucial Notes About the Implementation

1.  **System Filtering:** The [parser.py](file:///Users/ashishd/WORK/My-Learnings/Knowledge-Graph/parser.py) loop contains custom checks to drop temporary runtime lock files (e.g., hidden backup files beginning with `.~lock.`). This prevents file-read conflicts if you have the spreadsheet sheets open in LibreOffice or Microsoft Excel during execution.
2.  **Text Flattening vs. Structural Integrity:** Spreadsheet sheets are converted to standard lists-of-lists arrays (`tabular_data`) so cell relationships are preserved for the agent, while simultaneously appended as pipe-delimited strings (`|`) to the document's main text block to maximize downstream embedding search matching.
3.  **Deterministic Graph Constraints:** The Ollama model configuration sets the temperature parameter to a rigid `0.1` and uses Pydantic validation rules. This keeps model reasoning highly structured, prevents hallucinations, and enforces clean JSON output.

---

## 🚀 How to Set Up and Run the Application

### Prerequisites

Ensure you are using Python 3.10+ and have the Ollama service running locally with the `gemma4:31b-cloud` model pulled:
```bash
ollama pull gemma4:31b-cloud
```

### Step 1: Install Dependencies

Open your project directory in your terminal and install the extraction utility frameworks:
```bash
uv pip install -r requirements.txt
```

### Step 2: Place the Production Testing Dataset

Place your production-scale dataset directory (`nexus_production_scale_dataset/`) containing the 5 comprehensive engineering documents into the workspace root folder.

### Step 3: Run the Application Pipeline

Execute the main script to kick off layout parsing and relationship extraction:
```bash
python main.py
```

### Step 4: Verify the Graph Output

When the program finishes processing, it will write a unified graph blueprint to your root directory: `cloud_graph_blueprint.json`. Open this file to ensure your extracted entities are clean:

```json
{
  "nodes": [
    {
      "id": "p2122",
      "label": "DTC_CODE",
      "display_name": "P2122 - Accelerator Pedal Fault"
    }
  ],
  "edges": [
    {
      "source": "nexus_etc_software_sow_2026.pdf",
      "target": "p2122",
      "type": "GOVERNED_BY",
      "context": "Section 3 table configures severe mitigation strategies for P2122."
    }
  ]
}
```

---

## ➔ Immediate Next Steps

Once your `cloud_graph_blueprint.json` outputs successfully, the system is primed for **Step 3: Graph Database Persistence & GraphRAG Chat Retrieval Queries** using systems like Neo4j to execute advanced multi-hop entity resolution!