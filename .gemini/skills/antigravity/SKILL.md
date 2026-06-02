---
name: retrieval-consistency-verifier
description:
  Expertise in running consistency tests, executing multi-iteration queries,
  and compiling stability reports for the GraphRAG retrieval pipeline. Use when
  the user asks to "run consistency tests", "benchmark queries", "check retrieval
  stability", or "verify response consistency".
---

# GraphRAG Retrieval Consistency Verifier Skill

This skill allows a Gemini agent or user to automatically run, evaluate, and benchmark the consistency of the GraphRAG query retrieval agent. It parses test queries from a spreadsheet, executes them multiple times, and generates a quantitative consistency report.

## Capabilities

* **Automated Multi-Run Execution**: Automatically runs each query 5 times sequentially using the GraphRAG pipeline to evaluate structural and semantic variance.
* **ODS Parsing**: Reads benchmark queries directly from the OpenDocument Spreadsheet (`Test_output/cypher_query_consistency_testing.ods`) without requiring third-party library installations.
* **Cypher Syntax Analysis**: Tracks unique Cypher variations generated per question and calculates the structural consistency rate.
* **Semantic Consistency Evaluation**: Employs word-level Jaccard similarity to assess variations in the synthesized responses.
* **Performance Benchmark**: Calculates average query duration and standard deviation to detect query performance outliers.

---

## Skill Configuration & Directory Structure

```text
.gemini/skills/antigravity/
├── SKILLS.md                       # This skill definition file
└── scripts/
    ├── run_consistency_tests.py     # Script that executes multi-run query pipelines
    └── analyze_results.py           # Script that analyzes variations and compiles the report
```

---

## How to Run the Skill

To invoke this skill and evaluate query consistency:

### 1. Run the Multi-Run Query Tests
Execute the query runner script from the root workspace directory. This will execute each query 5 times and save the raw JSON execution traces.
```bash
.venv/bin/python .gemini/skills/antigravity/scripts/run_consistency_tests.py
```
*Output File*: `Test_output/consistency_runs_raw.json`

### 2. Run the Statistical Analysis
Execute the analyzer script to compute consistency percentages, Jaccard similarities, average durations, and generate the final verification report.
```bash
.venv/bin/python .gemini/skills/antigravity/scripts/analyze_results.py
```
*Output File*: `Test_output/consistency_test_report.md`

---

## Interpreting the Report

The analyzer outputs a report at `Test_output/consistency_test_report.md` containing:
1. **Executive Summary Table**:
   * **Intent Consistency**: Percentage of runs that classified intent under the same strategy (CYPHER vs. VECTOR).
   * **Cypher Consistency**: Percentage of runs that generated the most common Cypher query syntax.
   * **Avg Similarity**: Word-overlap Jaccard score across all run comparisons.
   * **Verdict**: Green (`🟢 Highly Consistent`), Yellow (`🟡 Moderately Consistent`), or Red (`🔴 Inconsistent`) status based on threshold limits (Highly Consistent if both Cypher and Semantic scores are >= 80%).
2. **Overall Metrics**: Overall Cypher generation stability and semantic consistency scores.
3. **Detailed Breakdown**: Exact Cypher query text variations, run counts, execution durations, and sample outputs for each test question.
