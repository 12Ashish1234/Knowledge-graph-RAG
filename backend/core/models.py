from pydantic import BaseModel, Field
from typing import List, Dict, Any

class ExtractedDocument(BaseModel):
    file_name: str = Field(..., description="The exact filename inside the folder")
    file_type: str = Field(..., description="docx, xlsx, or pdf")
    raw_text_content: str = Field(..., description="The full narrative prose extracted from the document")
    tabular_data: Dict[str, List[List[Any]]] = Field(
        default_factory=dict, 
        description="Key: Sheet/Table Name. Value: A 2D array representing rows and columns"
    )
