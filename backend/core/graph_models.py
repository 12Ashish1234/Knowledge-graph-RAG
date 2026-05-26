from pydantic import BaseModel, Field
from typing import List

class EntityNode(BaseModel):
    id: str = Field(..., description="Unique lowercase identifier, e.g., 'p2001' or 'hardware_map'")
    label: str = Field(..., description="The type of entity: DOCUMENT, SIGNAL, HARDWARE_ID, or DTC_CODE")
    display_name: str = Field(..., description="The human-readable name extracted from text")

class RelationshipEdge(BaseModel):
    source: str = Field(..., description="The 'id' of the starting node")
    target: str = Field(..., description="The 'id' of the destination node")
    type: str = Field(..., description="The type of relationship: REFERENCES, MAPS_TO, CALIBRATES, or GOVERNED_BY")
    context: str = Field(..., description="A short summary of why this structural connection exists")

class ExtractedGraphSubset(BaseModel):
    nodes: List[EntityNode] = Field(default_factory=list)
    edges: List[RelationshipEdge] = Field(default_factory=list)
