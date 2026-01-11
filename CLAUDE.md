# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

HR Talent Search & Matching System using ontology-based knowledge graphs. Semantic talent search with explainable, confidence-based matching - NOT a simple keyword search.

## Tech Stack

- **Language**: Python 3.11+
- **Graph DB**: Neo4j (Knowledge Graph store)
- **RDB**: PostgreSQL (source of truth)
- **API**: FastAPI

## Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize sample data (PostgreSQL → Neo4j)
python scripts/init_data.py

# Run API server (development)
python main.py
# or
uvicorn main:app --reload --port 8000

# API documentation
# http://localhost:8000/docs
```

## Architecture

```
PostgreSQL → Semantic Mapping → Neo4j Knowledge Graph → Matching Engine → FastAPI
     ↓              ↓                    ↓                    ↓
  models.py    ingestion.py         graph_db.py      matching_engine.py → api.py
```

### Key Modules

| Module | Purpose |
|--------|---------|
| `app/graph_db.py` | Neo4j connection, schema initialization |
| `app/models.py` | SQLAlchemy models (RDB schema) |
| `app/ingestion.py` | RDB → Neo4j data sync |
| `app/matching_engine.py` | Core scoring with confidence/recency |
| `app/schemas.py` | Pydantic API schemas |
| `app/api.py` | FastAPI endpoints |

## Ontology (Knowledge Graph Schema)

**Nodes**: Employee, OrgUnit, JobRole, Skill, Project, Domain, Availability

**Key Relationships**:
- `(Employee)-[HAS_SKILL {level, confidence, source, last_verified_dt}]->(Skill)`
- `(Skill)-[IS_A]->(Skill)` — skill hierarchy
- `(Employee)-[BELONGS_TO]->(OrgUnit)`
- `(Employee)-[PLAYS_ROLE]->(JobRole)`
- `(Employee)-[WORKED_ON]->(Project)-[IN_DOMAIN]->(Domain)`

## Matching Algorithm

### Scoring Formula
```
score = Σ (skill_level/required_level) × confidence × source_weight × recency_factor × skill_weight + availability_bonus
```

### Confidence Weights by Source
- project: 0.9, manager: 0.8, test: 0.85, course: 0.65, self: 0.4

### Recency Factor
- <3 months: 1.0, <6 months: 0.9, <12 months: 0.75, else: 0.6

## Implementation Rules

- Skill matching MUST use hierarchy (IS_A) and synonym expansion
- Self-declared skills weighted lower than verified skills
- Every result MUST include `why` explanation array
- DO NOT flatten graph queries into simple table joins

## Specification Files

| File | Purpose |
|------|---------|
| prd.md | Product requirements and use cases |
| architecture.md | System components and data flow |
| onthology.md | Graph classes and relationships |
| rdb_schema.md | PostgreSQL table definitions |
| mapping_rules.yaml | RDB to Neo4j transformation rules |
| matching_rules.yaml | Scoring algorithm and weights |
| api_spec.md | REST API endpoints and payloads |

---

## GraphTalk Application (v0.2)

### Overview

GraphTalk은 한국어 자연어로 Neo4j HR 온톨로지 그래프를 탐색하는 웹 애플리케이션입니다.

### Tech Stack

- **Frontend**: Next.js 15, React 19, TypeScript, Tailwind CSS, Zustand
- **Backend**: FastAPI, Python 3.11+
- **Graph Visualization**: react-force-graph-2d
- **LLM**: OpenAI GPT-4o-mini

### Development Commands

```bash
# Backend (Port 8001)
cd graphtalk-app/backend
pip install -r requirements.txt
python main.py

# Frontend (Port 3000)
cd graphtalk-app/frontend
npm install
npm run dev
```

### Project Structure

```
graphtalk-app/
├── backend/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Environment settings
│   ├── neo4j_client.py      # Neo4j connection & query
│   ├── query_guard.py       # Cypher validation
│   ├── schema_explorer.py   # Ontology schema parsing
│   ├── nl_to_cypher.py      # NL → Cypher pipeline
│   └── notes_db.py          # SQLite notes storage
├── frontend/src/
│   ├── app/                 # Next.js App Router
│   ├── components/
│   │   ├── Sidebar.tsx      # Schema & examples
│   │   ├── ChatPanel.tsx    # Chat interface
│   │   ├── GraphView.tsx    # Force graph visualization
│   │   ├── ResultTabs.tsx   # Table/Graph/JSON/Cypher tabs
│   │   └── HelpTooltip.tsx  # Help tooltips
│   ├── lib/
│   │   ├── api.ts           # API client
│   │   └── store.ts         # Zustand stores
│   └── types/
└── shared/
    └── ontology_contracts/
        └── hr_contract.json # Schema + examples
```

### Key Modules

| Module | Purpose |
|--------|---------|
| `neo4j_client.py` | Neo4j driver wrapper, query execution, node/edge extraction |
| `query_guard.py` | Read-only validation, auto LIMIT, schema validation |
| `schema_explorer.py` | Parse ontology contract, generate LLM prompt context |
| `nl_to_cypher.py` | OpenAI API call, query generation/repair, result parsing |
| `GraphView.tsx` | Force-directed graph with D3.js, fullscreen mode |
| `ResultTabs.tsx` | Multi-tab result display with graph fullscreen |

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/chat` | POST | NL question → Cypher → results |
| `/api/schema` | GET | Ontology schema info |
| `/api/expand` | POST | Expand node neighbors |
| `/api/notes` | GET/POST | Notes CRUD |
| `/api/health` | GET | Health check |

### Graph Visualization Settings

```typescript
// GraphView.tsx force simulation
d3Force('charge').strength(-300)  // Node repulsion
d3Force('link').distance(100)     // Link distance
linkCurvature: 0.2                // Curved edges
linkColor: '#64748b'              // Visible edge color
```

### Ontology Contract

Located at `shared/ontology_contracts/hr_contract.json`:
- Node labels with properties (Employee, Skill, Project, etc.)
- Relationship types (HAS_SKILL, BELONGS_TO, WORKED_ON, etc.)
- 29 example question-query pairs
- Query categories: basic, aggregation, graph_visualization

### Implementation Rules

- Graph queries with "그래프", "관계", "연결" keywords MUST return relationships in RETURN clause
- Use `_find_exact_example()` for known graph visualization queries
- Apply `_ensure_relationship_in_return()` post-processing for graph queries
- Neo4j driver 5.x uses `_start_node_element_id` / `_end_node_element_id` for relationship endpoints
