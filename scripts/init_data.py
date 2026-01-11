"""Initialize sample data and sync to Neo4j.

Run this script to set up the PoC with sample data:
    python scripts/init_data.py
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.sample_data import load_sample_data
from app.ingestion import ingest_all
from app.graph_db import graph_db


def main():
    print("=" * 50)
    print("HR Talent Matching PoC - Data Initialization")
    print("=" * 50)

    # Step 1: Clear Neo4j
    print("\n[1/3] Clearing Neo4j database...")
    graph_db.clear_all()

    # Step 2: Load sample data to PostgreSQL
    print("\n[2/3] Loading sample data to PostgreSQL...")
    load_sample_data()

    # Step 3: Ingest to Neo4j
    print("\n[3/3] Syncing data to Neo4j Knowledge Graph...")
    ingest_all()

    print("\n" + "=" * 50)
    print("Initialization complete!")
    print("Run the API server: python main.py")
    print("API docs: http://localhost:8000/docs")
    print("=" * 50)


if __name__ == "__main__":
    main()
