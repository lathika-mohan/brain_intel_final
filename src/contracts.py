from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Dict, Any
  
# --- Matches TelemetryContext.tsx requirements ---  
class TelemetryPayloadContract(BaseModel):
    asset_id: str = Field(..., description="Unique ID of physical asset (e.g., g101, c204)")
    timestamp: datetime = Field(..., description="ISO 8601 UTC timestamp")
    readings: Dict[str, float] = Field(..., description="Key-value metrics (vibration, temperature, pressure)")
  
# --- Matches GraphRagPanel.tsx schema requirements ---  
class GraphNode(BaseModel):
    id: str = Field(..., description="Database entity ID matching components or logs")
    label: str = Field(..., description="Entity class (e.g., GasTurbine, FailureLog)")
    properties: Dict[str, Any] = Field(default_factory=dict)
  
class GraphEdge(BaseModel):
    source: str = Field(..., description="Origin node reference ID")
    target: str = Field(..., description="Destination node reference ID")
    relationship_type: str = Field(..., description="Semantic verb linking nodes")
  
class GraphVisualizationPayload(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
  
# --- Matches ShapExplainability.tsx requirements ---  
class FeatureImportanceWeight(BaseModel):
    feature_name: str = Field(..., description="Sensor metric evaluation label")
    shap_value: float = Field(..., description="Raw SHAP value impact metric")
  
class PredictiveMaintenanceExplanationPayload(BaseModel):
    asset_id: str
    prediction_timestamp: datetime
    remaining_useful_life_hours: float
    failure_probability: float = Field(..., ge=0.0, le=1.0)
    local_shap_contributions: List[FeatureImportanceWeight]
    root_cause_explanation_nl: str = Field(..., description="Natural Language diagnosis text")
