"""Configuration settings for the HR Talent Matching System."""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Neo4j
    NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

    # PostgreSQL (psycopg3 uses postgresql+psycopg://)
    POSTGRES_URI = os.getenv(
        "POSTGRES_URI",
        "postgresql+psycopg://postgres:password@localhost:5432/hr_talent"
    )

    # Confidence weights by source (from matching_rules.yaml)
    CONFIDENCE_WEIGHTS = {
        "project": 0.9,
        "manager": 0.8,
        "test": 0.85,
        "course": 0.65,
        "self": 0.4,
    }

    # Recency factors (from matching_rules.yaml)
    RECENCY_FACTORS = {
        3: 1.0,    # < 3 months
        6: 0.9,    # < 6 months
        12: 0.75,  # < 12 months
        None: 0.6, # else
    }
