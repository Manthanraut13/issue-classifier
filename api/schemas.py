"""
Pydantic Schemas for FastAPI

Defines request/response models for the API endpoints as specified in 06_API_SPEC.md.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator


# Request models

class PredictRequest(BaseModel):
    """Request for single issue classification."""
    title: str = Field(..., min_length=1, max_length=300, description="Issue title (1-300 chars)")
    body: str = Field("", max_length=20000, description="Issue body (<= 20k chars, optional)")
    repo: Optional[str] = Field(None, description="Repository name (owner/name), optional for /predict")
    top_k_duplicates: int = Field(5, ge=1, le=50, description="Number of duplicate candidates to return")
    
    @validator("title")
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Title must not be empty")
        return v.strip()
    
    @validator("body", always=True)
    def body_default_empty(cls, v):
        return v or ""


class BatchPredictRequest(BaseModel):
    """Request for batch issue classification (up to 500 issues)."""
    issues: List[PredictRequest] = Field(
        ..., 
        description="List of issues to classify (max 500)",
        max_items=500
    )
    
    @validator("issues")
    def issues_not_empty(cls, v):
        if not v:
            raise ValueError("Must provide at least one issue")
        return v


class DuplicateRequest(BaseModel):
    """Request for duplicate detection."""
    title: str = Field(..., min_length=1, max_length=300, description="Issue title")
    body: str = Field("", max_length=20000, description="Issue body")
    repo: Optional[str] = Field(None, description="Repository name (owner/name)")
    top_k: int = Field(10, ge=1, le=100, description="Number of similar issues to return")
    similarity_threshold: float = Field(0.5, ge=0.0, le=1.0, description="Minimum cosine similarity threshold")


class IssueFetchRequest(BaseModel):
    """Request for fetching a live GitHub issue and classifying it."""
    url: str = Field(..., description="Full GitHub issue URL (e.g., https://github.com/owner/repo/issues/1234)")
    top_k_duplicates: int = Field(5, ge=1, le=50, description="Number of duplicate candidates")


class MetricsRequest(BaseModel):
    """Request for stored metrics."""
    pass  # No parameters needed


# Response models

class CategoryResponse(BaseModel):
    """Category prediction response."""
    label: str
    confidence: float


class PriorityResponse(BaseModel):
    """Priority prediction response."""
    label: str
    confidence: float


class ComponentResponse(BaseModel):
    """Component prediction response with top-3."""
    label: str
    top3: List[tuple[str, float]]  # List of (label, confidence) tuples


class DuplicateResponse(BaseModel):
    """Duplicate detection response."""
    number: int
    title: str
    similarity: float
    url: str


class PredictResponse(BaseModel):
    """Full prediction response for /predict endpoint."""
    category: CategoryResponse
    priority: PriorityResponse
    component: ComponentResponse
    team: str
    duplicates: List[DuplicateResponse]
    model_version: str


# API metadata

class HealthResponse(BaseModel):
    """Response for /health endpoint."""
    status: str
    model_version: str
    uptime: Optional[float] = None


# Error responses

class ErrorResponse(BaseModel):
    """Generic error response."""
    detail: str