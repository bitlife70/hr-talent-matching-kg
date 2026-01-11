"""Pydantic schemas for API requests and responses.

Based on api_spec.md - POST /search endpoint.
"""
from typing import Optional
from pydantic import BaseModel, Field


class SkillRequirementSchema(BaseModel):
    """Skill requirement in search request."""
    name: str = Field(..., description="Skill name (supports synonyms)")
    minLevel: int = Field(default=1, ge=1, le=5, description="Minimum required level (1-5)")
    weight: float = Field(default=1.0, ge=0, le=2, description="Importance weight for scoring")


class SearchRequestSchema(BaseModel):
    """Talent search request."""
    roles: list[str] = Field(default=[], description="Required roles (e.g., PM, Developer)")
    skills: list[SkillRequirementSchema] = Field(default=[], description="Required skills with levels")
    domain: Optional[str] = Field(default=None, description="Preferred domain experience")
    availability: int = Field(default=0, ge=0, le=100, description="Minimum required availability %")

    model_config = {
        "json_schema_extra": {
            "example": {
                "roles": ["PM"],
                "skills": [
                    {"name": "Python", "minLevel": 4},
                    {"name": "LLM", "minLevel": 3}
                ],
                "domain": "HR",
                "availability": 50
            }
        }
    }


class SkillEvidenceSchema(BaseModel):
    """Evidence for a matched skill."""
    skillName: str
    level: int
    requiredLevel: int
    source: str
    confidence: float
    lastVerified: Optional[str]
    recencyFactor: float
    contribution: float


class MatchResultSchema(BaseModel):
    """Individual match result with explanation."""
    empId: str
    name: str
    score: float = Field(..., ge=0, le=1, description="Match score (0-1)")
    skillEvidences: list[SkillEvidenceSchema] = Field(
        default=[], description="Detailed skill match evidence"
    )
    roleMatch: Optional[str] = Field(default=None, description="Matched role if any")
    domainMatch: Optional[str] = Field(default=None, description="Matched domain if any")
    availabilityPercent: int = Field(..., description="Current availability %")
    why: list[str] = Field(..., description="Human-readable explanations")


class SearchResponseSchema(BaseModel):
    """Talent search response."""
    results: list[MatchResultSchema]
    totalCount: int
    query: SearchRequestSchema

    model_config = {
        "json_schema_extra": {
            "example": {
                "results": [
                    {
                        "empId": "E001",
                        "name": "홍길동",
                        "score": 0.87,
                        "skillEvidences": [
                            {
                                "skillName": "Python",
                                "level": 5,
                                "requiredLevel": 4,
                                "source": "project",
                                "confidence": 0.95,
                                "lastVerified": "2025-11-01",
                                "recencyFactor": 1.0,
                                "contribution": 0.45
                            }
                        ],
                        "roleMatch": "PM",
                        "domainMatch": "HR",
                        "availabilityPercent": 50,
                        "why": [
                            "역할: PM",
                            "Python Lv.5 (프로젝트, 최근, 신뢰도 95%)",
                            "가용률 50%"
                        ]
                    }
                ],
                "totalCount": 1,
                "query": {
                    "roles": ["PM"],
                    "skills": [{"name": "Python", "minLevel": 4}],
                    "domain": "HR",
                    "availability": 50
                }
            }
        }
    }
