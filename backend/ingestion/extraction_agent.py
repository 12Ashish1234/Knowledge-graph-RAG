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

    def extract_connections_from_doc(self, doc: ExtractedDocument) -> ExtractedGraphSubset:
        """Sends clean document layouts directly to the cloud model for relationship schema validation."""
        
        system_prompt = """
        You are a highly precise Automotive DevSecOps systems tool. Your job is to read engineering documentation and output clean, structured knowledge graph dependencies.
        You must analyze the text narrative and the extracted cell matrix tables to map explicit connections.
        
        You must strictly return a valid JSON object matching this structure:
        {
          "nodes": [{"id": "lowercase_id", "label": "DOCUMENT|SIGNAL|HARDWARE_ID|DTC_CODE", "display_name": "Human Readable Name"}],
          "edges": [{"source": "lowercase_id", "target": "lowercase_id", "type": "REFERENCES|MAPS_TO|CALIBRATES|GOVERNED_BY", "context": "Reasoning context summary"}]
        }
        Return ONLY the raw JSON output. No conversational greetings or trailing markdown notes.
        """

        user_content = f"""
        Analyze the file named '{doc.file_name}' (Type: {doc.file_type}).
        Discover and extract all architectural entity intersections.
        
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

        print("\n--- INITIATING OLLAMA-POWERED REASONING RELATIONSHIP LOOP ---")
        for file_name, doc in inventory.items():
            print(f"Ollama model parsing connections in: {file_name}...")
            subset = self.extract_connections_from_doc(doc)
            
            for node in subset.nodes:
                global_nodes[node.id] = node
            for edge in subset.edges:
                global_edges.append(edge)
                
        return {"nodes": list(global_nodes.values()), "edges": global_edges}
