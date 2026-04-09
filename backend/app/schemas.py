from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    message: str = Field(..., description="Status message")


class SampleResponse(BaseModel):
    """Sample response structure"""
    patient_id: str
    extracted: Dict[str, Any]
    phenotype: Dict[str, Any]
    hypertensia: Dict[str, Any]
    recommendations: Dict[str, Any]


class RunResponse(BaseModel):
    """Main analysis response"""
    patient_id: str = Field(..., description="Patient ID")
    extracted: Dict[str, Any] = Field(...,
                                      description="Extracted patient data from DOCX")
    phenotype: Dict[str, Any] = Field(...,
                                      description="Phenotype clustering result")
    hypertensia: Dict[str, Any] = Field(...,
                                        description="Hypertensia stage prediction")
    recommendations: Dict[str,
                          Any] = Field(..., description="LLM-generated recommendations")
    processing_time: float = Field(...,
                                   description="Total processing time in seconds")
    request_id: str = Field(..., description="Unique request identifier")

    class Config:
        json_schema_extra = {
            "example": {
                "patient_id": "12",
                "extracted": {
                    "patient_id": "12",
                    "age": "45",
                    "gender": "male"
                },
                "phenotype": {
                    "patient_id": "12",
                    "phenotype_cluster": 1
                },
                "hypertensia": {
                    "patient_id": "12",
                    "hypertensia_stage": 2
                },
                "recommendations": {
                    "summary": "Рекомендации для пациента..."
                },
                "processing_time": 12.5,
                "request_id": "req_1234567890"
            }
        }
