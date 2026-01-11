"""HR Talent Matching System - Main Application.

FastAPI application for ontology-based talent search and matching.
"""
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import router
from app.graph_db import graph_db

app = FastAPI(
    title="HR Talent Matching API",
    description="""
    Ontology-based talent search and matching system.

    ## Features
    - Semantic skill matching with hierarchy and synonym expansion
    - Confidence-weighted scoring based on skill source and recency
    - Explainable results ("why this person")

    ## Key Concepts
    - **Skill Hierarchy**: LLM is a child of Machine Learning, so searching for ML includes LLM experts
    - **Confidence Weights**: Project-verified skills (0.9) are weighted higher than self-declared (0.4)
    - **Recency Factor**: Recent verifications (< 3 months) get full weight, older ones are discounted
    """,
    version="0.1.0",
)

# CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1", tags=["talent"])


@app.on_event("startup")
async def startup():
    """Initialize database schema on startup."""
    graph_db.init_schema()


@app.on_event("shutdown")
async def shutdown():
    """Close database connections on shutdown."""
    graph_db.close()


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
