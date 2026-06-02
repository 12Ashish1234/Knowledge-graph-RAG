import os
import sys
import json
import re
import math
import ollama

# Add project root to sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, project_root)

from backend.config import EMBEDDING_MODEL

def normalize_cypher(cypher):
    """Normalize Cypher query strings to check semantic equivalence."""
    if not cypher:
        return ""
    # Strip whitespace, convert to lowercase
    normalized = re.sub(r'\s+', ' ', cypher).strip().lower()
    # Normalize node variable names and spaces inside braces
    normalized = re.sub(r'\{\s*', '{', normalized)
    normalized = re.sub(r'\s*\}', '}', normalized)
    return normalized

def calculate_jaccard_similarity(str1, str2):
    """Calculate Jaccard word-level similarity between two response strings."""
    words1 = set(re.findall(r'[a-zA-Z0-9_]+', str1.lower()))
    words2 = set(re.findall(r'[a-zA-Z0-9_]+', str2.lower()))
    
    # Remove common filler words
    stopwords = {"the", "is", "at", "which", "on", "in", "for", "of", "and", "a", "an", "to", "this", "that"}
    words1 = words1 - stopwords
    words2 = words2 - stopwords
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    return len(intersection) / len(union)

def calculate_cosine_similarity(v1, v2):
    """Calculate Cosine similarity between two vector lists."""
    dot_product = sum(x * y for x, y in zip(v1, v2))
    magnitude1 = math.sqrt(sum(x * x for x in v1))
    magnitude2 = math.sqrt(sum(x * x for x in v2))
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    return dot_product / (magnitude1 * magnitude2)

def analyze():
    raw_json_path = os.path.join(project_root, "Test_output/consistency_runs_raw.json")
    report_md_path = os.path.join(project_root, "Test_output/consistency_test_report.md")
    
    if not os.path.exists(raw_json_path):
        print(f"Error: Raw test results JSON not found at {raw_json_path}")
        return
        
    with open(raw_json_path, "r") as f:
        data = json.load(f)
        
    report_lines = []
    report_lines.append("# GraphRAG Query Consistency Verification Report\n")
    report_lines.append("This report evaluates the structural (Cypher syntax) and semantic consistency (Jaccard and Cosine similarity) of the GraphRAG query retrieval agent across 5 independent runs per question.\n")
    
    # Summary Table Headers
    report_lines.append("## Executive Summary\n")
    report_lines.append("| Row ID | Question | Intent Consistency | Cypher Consistency | Syntactic Sim (Jaccard) | Semantic Sim (Cosine) | Avg Duration (s) | Verdict |")
    report_lines.append("| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |")
    
    detail_sections = []
    
    total_cypher_score = 0
    total_jaccard_score = 0
    total_cosine_score = 0
    
    for q_data in data:
        row_id = q_data["row_id"]
        question = q_data["question"]
        runs = q_data["runs"]
        
        # 1. Intent Analysis
        intents = [r["intent"] for r in runs]
        unique_intents = set(intents)
        intent_consistency = (intents.count(max(unique_intents, key=intents.count)) / len(runs)) * 100
        
        # 2. Cypher Syntax Analysis
        cypher_queries = [r["cypher_query"] for r in runs]
        normalized_cyphers = [normalize_cypher(q) for q in cypher_queries]
        unique_cyphers = set(normalized_cyphers)
        
        # Calculate consistency based on frequency of the most common query
        if unique_cyphers:
            most_common_norm = max(unique_cyphers, key=normalized_cyphers.count)
            most_common_count = normalized_cyphers.count(most_common_norm)
            cypher_consistency = (most_common_count / len(runs)) * 100
        else:
            cypher_consistency = 100.0
            
        # 3. Syntactic Response Analysis (Jaccard)
        jaccards = []
        for i in range(len(runs)):
            for j in range(i + 1, len(runs)):
                jaccards.append(calculate_jaccard_similarity(runs[i]["response"], runs[j]["response"]))
        avg_jaccard = (sum(jaccards) / len(jaccards)) * 100 if jaccards else 100.0
        
        # 4. Semantic Response Analysis (Cosine Embedding)
        vectors = []
        print(f"Generating embeddings for Row {row_id} responses...")
        for r_info in runs:
            text = r_info["response"]
            try:
                embed_res = ollama.embed(model=EMBEDDING_MODEL, input=text)
                vectors.append(embed_res.embeddings[0])
            except Exception as e:
                print(f"  -> Error fetching embedding: {e}")
                vectors.append([0.0] * 768)  # fallback
                
        cosines = []
        for i in range(len(vectors)):
            for j in range(i + 1, len(vectors)):
                cosines.append(calculate_cosine_similarity(vectors[i], vectors[j]))
        avg_cosine = (sum(cosines) / len(cosines)) * 100 if cosines else 100.0
        
        # 5. Duration Statistics
        durations = [r["duration_seconds"] for r in runs]
        avg_duration = sum(durations) / len(durations)
        variance = sum((d - avg_duration) ** 2 for d in durations) / len(durations)
        std_dev = math.sqrt(variance)
        
        # Verdict calculation (Highly Consistent if Cypher stability >= 80% and Cosine similarity >= 85%)
        if cypher_consistency >= 80.0 and avg_cosine >= 85.0:
            verdict = "🟢 Highly Consistent"
        elif cypher_consistency >= 60.0 or avg_cosine >= 70.0:
            verdict = "🟡 Moderately Consistent"
        else:
            verdict = "🔴 Inconsistent"
            
        total_cypher_score += cypher_consistency
        total_jaccard_score += avg_jaccard
        total_cosine_score += avg_cosine
        
        # Append summary row
        short_q = question[:50] + "..." if len(question) > 50 else question
        report_lines.append(f"| {row_id} | {short_q} | {intent_consistency:.1f}% | {cypher_consistency:.1f}% | {avg_jaccard:.1f}% | {avg_cosine:.1f}% | {avg_duration:.2f}s | {verdict} |")
        
        # Build Detail Breakdown
        detail_lines = []
        detail_lines.append(f"### Row {row_id}: {question}\n")
        detail_lines.append(f"**Intent Classifications:** `{intents}`  ")
        detail_lines.append(f"**Vocabulary Consistency (Jaccard):** `{avg_jaccard:.1f}%` | **Semantic Consistency (Cosine):** `{avg_cosine:.1f}%`  ")
        detail_lines.append(f"**Performance:** Avg Duration: `{avg_duration:.2f}s` (StdDev: `{std_dev:.2f}s`)\n")
        
        detail_lines.append("#### Generated Cypher Syntax Breakdown:")
        unique_list = list(set(cypher_queries))
        for idx, uniq in enumerate(unique_list):
            count = cypher_queries.count(uniq)
            detail_lines.append(f"\n*   **Cypher Variation {idx+1}** (Frequency: {count}/5):")
            detail_lines.append(f"    ```cypher\n    {uniq if uniq else 'Vector routing selected / Empty Cypher'}\n    ```")
            
        detail_lines.append("\n#### Sample Response (Run 1):")
        sample_resp = runs[0]["response"].replace("\n", "\n> ")
        detail_lines.append(f"> {sample_resp}\n")
        detail_lines.append("-" * 40 + "\n")
        
        detail_sections.append("\n".join(detail_lines))
        
    # Calculate Overall Scores
    overall_cypher = total_cypher_score / len(data)
    overall_jaccard = total_jaccard_score / len(data)
    overall_cosine = total_cosine_score / len(data)
    
    report_lines.append("\n## Overall Metrics")
    report_lines.append(f"- **Overall Cypher Generation Stability**: **{overall_cypher:.1f}%**")
    report_lines.append(f"- **Overall Syntactic Response Consistency (Jaccard)**: **{overall_jaccard:.1f}%**")
    report_lines.append(f"- **Overall Semantic Response Consistency (Cosine Embedding)**: **{overall_cosine:.1f}%**\n")
    
    report_lines.append("## Detailed Query Breakdowns\n")
    report_lines.extend(detail_sections)
    
    # Write report file
    print(f"Writing consistency report to: {report_md_path}")
    with open(report_md_path, "w") as f:
        f.write("\n".join(report_lines))
        
    print("Analysis completed successfully.")

if __name__ == "__main__":
    analyze()
