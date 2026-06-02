import os
import sys
import time
import json
import zipfile
import xml.etree.ElementTree as ET

# Add project root to sys.path so we can import backend packages
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, project_root)

from backend.retrieval.agent import query_pipeline

def parse_questions_from_ods(file_path):
    """
    Parses questions from the cypher_query_consistency_testing.ods spreadsheet
    without requiring third-party libraries (pandas, odfpy, etc.).
    """
    questions = []
    try:
        with zipfile.ZipFile(file_path) as z:
            content_xml = z.read("content.xml")
            root = ET.fromstring(content_xml)
            # Find the first sheet table
            table = root.find('.//{urn:oasis:names:tc:opendocument:xmlns:table:1.0}table')
            if table is None:
                print("Error: Could not find table element in ODS file.")
                return questions
            
            rows = table.findall('.//{urn:oasis:names:tc:opendocument:xmlns:table:1.0}table-row')
            
            # Row 0 is the header row, process from Row 1 onwards
            for r_idx in range(1, len(rows)):
                row = rows[r_idx]
                cells = row.findall('.//{urn:oasis:names:tc:opendocument:xmlns:table:1.0}table-cell')
                row_data = []
                for cell in cells:
                    repeated = cell.get('{urn:oasis:names:tc:opendocument:xmlns:table:1.0}number-columns-repeated')
                    repeat_count = int(repeated) if repeated else 1
                    cell_text = "".join(cell.itertext()).strip()
                    row_data.extend([cell_text] * repeat_count)
                
                # Strip trailing empty cells
                while row_data and not row_data[-1].strip():
                    row_data.pop()
                    
                # Skip empty rows or rows that do not have a valid question
                if len(row_data) < 2 or not row_data[1].strip() or row_data[1].lower() == "question":
                    continue
                
                questions.append({
                    "id": row_data[0].strip() if len(row_data) > 0 else f"Q{r_idx}",
                    "question": row_data[1].strip()
                })
    except Exception as e:
        print(f"Error parsing ODS file: {e}")
    return questions

def run_tests():
    ods_path = os.path.join(project_root, "Test_output/cypher_query_consistency_testing.ods")
    output_dir = os.path.join(project_root, "Test_output")
    os.makedirs(output_dir, exist_ok=True)
    output_json_path = os.path.join(output_dir, "consistency_runs_raw.json")
    
    print(f"Reading questions from ODS sheet: {ods_path}")
    questions = parse_questions_from_ods(ods_path)
    if not questions:
        print("No questions found or failed to parse ODS file. Exiting.")
        return
        
    print(f"Found {len(questions)} queries to benchmark.")
    
    benchmark_results = []
    
    for idx, q_info in enumerate(questions):
        q_id = q_info["id"]
        query = q_info["question"]
        print(f"\n[{idx+1}/{len(questions)}] Benchmarking Row {q_id}: '{query}'")
        
        runs = []
        for run_idx in range(1, 6):
            print(f"  -> Run {run_idx}/5...")
            start_time = time.time()
            
            # Execute retrieval pipeline
            result = query_pipeline(query)
            
            end_time = time.time()
            duration = end_time - start_time
            
            runs.append({
                "run": run_idx,
                "duration_seconds": duration,
                "intent": result.get("intent", ""),
                "cypher_query": result.get("cypher_query", ""),
                "response": result.get("response", "")
            })
            
        benchmark_results.append({
            "row_id": q_id,
            "question": query,
            "runs": runs
        })
        
    # Write raw output results to JSON
    print(f"\nWriting raw results to {output_json_path}")
    with open(output_json_path, "w") as f:
        json.dump(benchmark_results, f, indent=2)
        
    print("Test run completed successfully.")

if __name__ == "__main__":
    run_tests()
