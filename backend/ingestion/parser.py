import os
import fitz  # PyMuPDF
import openpyxl
from docx import Document
from backend.core.models import ExtractedDocument
from typing import Dict, List, Any

class CloudNexusIngestionEngine:
    def __init__(self, sandbox_path: str):
        self.sandbox_path = sandbox_path
        self.inventory: Dict[str, ExtractedDocument] = {}

    def parse_all(self) -> Dict[str, ExtractedDocument]:
        for file in os.listdir(self.sandbox_path):
            file_path = os.path.join(self.sandbox_path, file)
            if os.path.isdir(file_path) or file.startswith("~") or file.startswith("."):
                continue
                
            ext = file.split(".")[-1].lower()
            print(f"Ingesting Core Layout: {file} [{ext.upper()}]")
            
            if ext == "docx":
                self.inventory[file] = self._parse_docx(file_path)
            elif ext == "xlsx":
                self.inventory[file] = self._parse_xlsx(file_path)
            elif ext == "pdf":
                self.inventory[file] = self._parse_pdf(file_path)
        return self.inventory

    def _parse_docx(self, path: str) -> ExtractedDocument:
        doc = Document(path)
        text_runs = [p.text for p in doc.paragraphs if p.text.strip()]
        
        # Simple table extraction if present in specification text
        tables_data = {}
        for idx, table in enumerate(doc.tables):
            grid = []
            for row in table.rows:
                grid.append([cell.text.strip() for cell in row.cells])
            tables_data[f"Word_Table_{idx}"] = grid
            
        return ExtractedDocument(
            file_name=os.path.basename(path),
            file_type="docx",
            raw_text_content="\n".join(text_runs),
            tabular_data=tables_data
        )

    def _parse_xlsx(self, path: str) -> ExtractedDocument:
        wb = openpyxl.load_workbook(path, data_only=True)
        tables_data = {}
        text_accumulator = []
        
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            grid = []
            for row in ws.iter_rows(values_only=True):
                row_str = [str(cell) if cell is not None else "" for cell in row]
                if any(row_str):
                    grid.append(row_str)
            tables_data[sheet_name] = grid
            
            text_accumulator.append(f"Sheet '{sheet_name}' data stream:")
            for r in grid:
                text_accumulator.append(" | ".join(r))
                
        return ExtractedDocument(
            file_name=os.path.basename(path),
            file_type="xlsx",
            raw_text_content="\n".join(text_accumulator),
            tabular_data=tables_data
        )

    def _parse_pdf(self, path: str) -> ExtractedDocument:
        doc = fitz.open(path)
        text_accumulator = []
        tables_data = {}
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            text_accumulator.append(page.get_text("text"))
            
            tabs = page.find_tables()
            if tabs:
                for idx, tab in enumerate(tabs):
                    tables_data[f"PDF_Page_{page_num}_Table_{idx}"] = tab.extract()
                    
        return ExtractedDocument(
            file_name=os.path.basename(path),
            file_type="pdf",
            raw_text_content="\n".join(text_accumulator),
            tabular_data=tables_data
        )
