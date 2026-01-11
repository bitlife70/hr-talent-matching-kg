"""FastAPI endpoints for HR Talent Matching.

Based on api_spec.md:
- POST /search: Talent search with semantic matching
"""
from fastapi import APIRouter, HTTPException
from app.schemas import (
    SearchRequestSchema,
    SearchResponseSchema,
    MatchResultSchema,
    SkillEvidenceSchema,
)
from app.matching_engine import (
    matching_engine,
    SearchRequest,
    SkillRequirement,
)

router = APIRouter()


@router.post("/search", response_model=SearchResponseSchema)
async def search_talent(request: SearchRequestSchema) -> SearchResponseSchema:
    """Search and match talent based on requirements.

    Performs semantic matching using:
    - Skill hierarchy expansion (e.g., LLM → Machine Learning)
    - Synonym matching (e.g., Python = 파이썬)
    - Confidence-weighted scoring
    - Recency-based relevance

    Returns candidates ranked by match score with full explainability.
    """
    try:
        # Convert API schema to internal model
        search_request = SearchRequest(
            roles=request.roles,
            skills=[
                SkillRequirement(
                    name=s.name,
                    min_level=s.minLevel,
                    weight=s.weight,
                )
                for s in request.skills
            ],
            domain=request.domain,
            availability=request.availability,
        )

        # Execute search
        results = matching_engine.search(search_request)

        # Convert results to response schema
        response_results = [
            MatchResultSchema(
                empId=r.emp_id,
                name=r.name,
                score=r.score,
                skillEvidences=[
                    SkillEvidenceSchema(
                        skillName=e.skill_name,
                        level=e.level,
                        requiredLevel=e.required_level,
                        source=e.source,
                        confidence=e.confidence,
                        lastVerified=e.last_verified,
                        recencyFactor=e.recency_factor,
                        contribution=e.contribution,
                    )
                    for e in r.skill_evidences
                ],
                roleMatch=r.role_match,
                domainMatch=r.domain_match,
                availabilityPercent=r.availability_percent,
                why=r.why,
            )
            for r in results
        ]

        return SearchResponseSchema(
            results=response_results,
            totalCount=len(response_results),
            query=request,
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
