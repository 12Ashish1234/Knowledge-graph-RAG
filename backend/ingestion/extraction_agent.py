import json
from backend.core.graph_models import ExtractedGraphSubset
from backend.core.models import ExtractedDocument
from backend.config import GENERATOR_MODEL
from typing import Dict

# Import Ollama chat client
from ollama import chat

class CloudGraphExtractionAgent:
    def __init__(self):
        # Configure the local Ollama model from central config
        self.model_name = GENERATOR_MODEL

    def classify_file_role(self, doc: ExtractedDocument) -> str:
        """Classifies a document as DEFINITION or SPECIFICATION using the LLM."""
        system_prompt = """
        You are a systems engineering document classifier.
        Analyze the document metadata and content preview, and classify the document's primary role as either:
        - DEFINITION: Files containing raw tables, definitions, matrices, communication mappings, signal names, registers, or calibration variables (often spreadsheet sheets or configuration tables).
        - SPECIFICATION: Files containing narrative prose, requirements, standards, statements of work, software specifications, or architectural design descriptions.

        Respond with ONLY the word "DEFINITION" or "SPECIFICATION". Do not include any explanations, formatting, markdown blocks, or punctuation.
        """
        
        # Build context preview
        preview_text = doc.raw_text_content[:1500]
        sheet_names = list(doc.tabular_data.keys())
        sheet_info = f"Sheet Names: {sheet_names}" if sheet_names else "No tabular sheets."
        
        user_content = f"""
        Filename: {doc.file_name}
        Filetype: {doc.file_type}
        Tabular Info: {sheet_info}
        Text Preview:
        {preview_text}
        """
        
        try:
            print(f"Classifying role of document: {doc.file_name}...")
            response = chat(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ],
                options={"temperature": 0.0}
            )
            result = response.message.content.strip().upper()
            if "DEFINITION" in result:
                return "DEFINITION"
            return "SPECIFICATION"
        except Exception as e:
            print(f"  -> Error classifying file {doc.file_name}, defaulting to SPECIFICATION: {e}")
            return "SPECIFICATION"

    def extract_connections_from_doc(self, doc: ExtractedDocument, existing_nodes: list) -> ExtractedGraphSubset:
        """Sends clean document layouts directly to the cloud model for relationship schema validation."""
        
        system_prompt = """
        You are a highly precise systems engineering analysis tool.
        Your job is to read technical documentation (text and tabular sheets) and output clean, structured knowledge graph dependencies.
        You must analyze the text narrative and cell tables to identify logical entities (nodes) and their relationships (edges).
        
        You must strictly return a valid JSON object matching this structure:
        {
          "nodes": [
            {
              "id": "lowercase_id",
              "label": "UPPERCASE_LABEL", 
              "display_name": "Human Readable Name"
            }
          ],
          "edges": [
            {
              "source": "lowercase_id",
              "target": "lowercase_id",
              "type": "UPPERCASE_RELATION_TYPE",
              "context": "Short summary of why this connection exists"
            }
          ]
        }
        
        Formatting and Schema Rules:
        1. Node ID: A unique, strictly lowercase, alphanumeric identifier (e.g. 'hw_node_012', 'etc_accelpedal_pos_valid', 'iso26262', 'ecu_etc_pedal_command').
           - MUST use underscores ('_') as the ONLY separator.
           - MUST NOT contain any spaces, hyphens ('-'), periods ('.'), or file extensions.
           - Example: Use 'hw_node_012' instead of 'HW-NODE-012' or 'hw-node-012'.
        2. Node LABEL: A short, UPPERCASE word classifying the entity type logically (e.g. 'DOCUMENT', 'HARDWARE', 'SIGNAL', 'DTC', 'SAFETY_REQUIREMENT', 'MITIGATION', etc.). You have the flexibility to define descriptive labels.
        3. Edge TYPE: A short, UPPERCASE word describing the relationship between source and target nodes logically (e.g. 'REFERENCES', 'MAPS_TO', 'CALIBRATES', 'GOVERNS', 'IMPLEMENTS', 'DEPENDS_ON', etc.). You have the flexibility to define relationship types.
        4. Cross-Document References: Review the list of existing discovered nodes from other documents. If the current document links or references any of these existing entities, explicitly include those relationships in the "edges" list using their exact ID as source or target. Do not duplicate nodes that already exist in the list.
        5. Return ONLY the raw JSON output. No conversational greetings or trailing markdown notes.
        """

        # Format existing nodes list as reference context for LLM cross-document reasoning
        nodes_ref = ""
        if existing_nodes:
            nodes_ref = "\n--- DISCOVERED NODES FROM OTHER DOCUMENTS (FOR REFERENCE) ---\n"
            for n in existing_nodes:
                nodes_ref += f"- ID: {n['id']} | Label: {n['label']} | Name: {n['display_name']}\n"

        user_content = f"""
        Analyze the file named '{doc.file_name}' (Type: {doc.file_type}).
        Discover and extract all architectural entity intersections and relationships.
        {nodes_ref}
        --- TEXT BLOCK CONTENT ---
        {doc.raw_text_content}
        
        --- STRUCTURAL LAYOUT TABLES ---
        {json.dumps(doc.tabular_data)}
        """

        try:
            # Send context to local Ollama chat model
            response = chat(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ],
                options={"temperature": 0.1}
            )
            
            raw_reply = response.message.content.strip()
            
            # Clean markdown JSON text blocks if appended by the model
            if raw_reply.startswith("```json"):
                raw_reply = raw_reply.split("```json")[1].split("```")[0].strip()
            elif raw_reply.startswith("```"):
                raw_reply = raw_reply.split("```")[1].split("```")[0].strip()
                
            return ExtractedGraphSubset.model_validate_json(raw_reply)
            
        except Exception as e:
            print(f"  -> Ollama extraction parsing failed or timed out for {doc.file_name}: {e}")
            return ExtractedGraphSubset()

    def build_global_graph(self, inventory: Dict[str, ExtractedDocument]):
        global_nodes = {}
        global_edges = []

        # Dynamically classify files into definitions and specifications
        definitions = []
        specifications = []
        for file_name, doc in inventory.items():
            role = self.classify_file_role(doc)
            print(f"  -> File '{file_name}' classified as role: {role}")
            if role == "DEFINITION":
                definitions.append(file_name)
            else:
                specifications.append(file_name)

        # Process DEFINITION files first (sorted alphabetically for determinism), then SPECIFICATION files
        sorted_files = sorted(definitions) + sorted(specifications)
        print(f"Logical file processing order: {sorted_files}")

        print("\n--- INITIATING OLLAMA-POWERED REASONING RELATIONSHIP LOOP ---")
        for file_name in sorted_files:
            doc = inventory[file_name]
            print(f"\nOllama model parsing connections in: {file_name}...")
            
            # Prepare existing nodes list for reference context
            existing_nodes_list = []
            for n in global_nodes.values():
                existing_nodes_list.append({
                    "id": n.id,
                    "label": n.label,
                    "display_name": n.display_name
                })
                
            subset = self.extract_connections_from_doc(doc, existing_nodes_list)
            
            # Register newly discovered nodes and edges
            for node in subset.nodes:
                global_nodes[node.id] = node
            for edge in subset.edges:
                global_edges.append(edge)
                
        return {"nodes": list(global_nodes.values()), "edges": global_edges}
