# System Architecture

## Overview
RDB → Semantic Mapping → Knowledge Graph → Matching Engine → API

## Components
1. PostgreSQL
   - Employee master
   - Skill profile
   - Project history

2. Mapping Layer
   - Transforms RDB rows into graph nodes & relationships

3. Neo4j Knowledge Graph
   - Stores ontology-based HR knowledge

4. Matching Engine
   - Filters candidates by MUST conditions
   - Calculates weighted matching scores

5. FastAPI
   - Exposes search & matching APIs

## Data Flow
1. Extract HR data from RDB
2. Normalize skills using skill_dictionary
3. Create/update nodes & relationships in Neo4j
4. Execute semantic queries
5. Apply scoring & explanation logic

---

## GraphTalk Architecture (v0.2)

### System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              GraphTalk System                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐       │
│  │   Frontend      │     │    Backend      │     │   External      │       │
│  │   (Next.js)     │────▶│   (FastAPI)     │────▶│   Services      │       │
│  │   Port: 3000    │◀────│   Port: 8001    │◀────│                 │       │
│  └─────────────────┘     └─────────────────┘     └─────────────────┘       │
│          │                       │                       │                 │
│          │                       ▼                       │                 │
│          │               ┌───────────────┐               │                 │
│          │               │ Query Guard   │               │                 │
│          │               │ (Validation)  │               │                 │
│          │               └───────────────┘               │                 │
│          │                       │                       │                 │
│          │           ┌───────────┴───────────┐           │                 │
│          │           ▼                       ▼           │                 │
│          │   ┌───────────────┐       ┌───────────────┐   │                 │
│          │   │   Neo4j       │       │   OpenAI      │   │                 │
│          │   │   (Graph DB)  │       │   (LLM API)   │   │                 │
│          │   │   Port: 7687  │       │               │   │                 │
│          │   └───────────────┘       └───────────────┘   │                 │
│          │                                               │                 │
│          ▼                                               │                 │
│   ┌───────────────┐                                      │                 │
│   │   SQLite      │                                      │                 │
│   │   (Notes DB)  │                                      │                 │
│   └───────────────┘                                      │                 │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Frontend Architecture (Next.js 15 + React 19)

```
frontend/src/
├── app/
│   ├── layout.tsx          # 루트 레이아웃
│   ├── page.tsx            # 메인 페이지
│   └── globals.css         # 전역 스타일
├── components/
│   ├── Sidebar.tsx         # 좌측 패널 (스키마, 예시)
│   ├── ChatPanel.tsx       # 채팅 인터페이스
│   ├── GraphView.tsx       # Force Graph 시각화
│   ├── RightPanel.tsx      # 우측 패널 (노드 상세)
│   ├── ResultTabs.tsx      # 결과 탭 (Table/Graph/JSON/Cypher)
│   └── HelpTooltip.tsx     # 도움말 툴팁
├── lib/
│   ├── api.ts              # API 클라이언트
│   ├── store.ts            # Zustand 상태 관리
│   └── utils.ts            # 유틸리티 함수
└── types/
    └── index.ts            # TypeScript 타입 정의
```

### Backend Architecture (FastAPI + Python)

```
backend/
├── main.py                 # FastAPI 앱 진입점
├── config.py               # 환경 설정 (pydantic-settings)
├── schemas.py              # Pydantic 요청/응답 스키마
├── neo4j_client.py         # Neo4j 연결 및 쿼리 실행
├── query_guard.py          # Cypher 쿼리 검증 및 필터링
├── schema_explorer.py      # 온톨로지 스키마 탐색
├── nl_to_cypher.py         # NL → Cypher 변환 파이프라인
├── notes_db.py             # SQLite 노트 저장소
└── requirements.txt        # Python 의존성
```

### Key Modules

| Module | Purpose |
|--------|---------|
| `neo4j_client.py` | Neo4j 드라이버 래퍼, 쿼리 실행, 노드/엣지 추출 |
| `query_guard.py` | 읽기 전용 검증, LIMIT 자동 추가, 스키마 검증 |
| `schema_explorer.py` | 온톨로지 계약서 파싱, LLM 프롬프트 컨텍스트 생성 |
| `nl_to_cypher.py` | OpenAI 호출, 쿼리 생성/수정, 결과 파싱 |

### NL-to-Cypher Pipeline

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  한국어     │───▶│  Schema     │───▶│  OpenAI     │───▶│  Query      │
│  질문       │    │  Context    │    │  GPT-4o     │    │  Guard      │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
                         │                   │                   │
                         ▼                   ▼                   ▼
                   ┌───────────┐       ┌───────────┐       ┌───────────┐
                   │ 노드 라벨 │       │ Cypher    │       │ 검증된    │
                   │ 관계 타입 │       │ 쿼리 생성 │       │ 쿼리 실행 │
                   │ 예시 쿼리 │       │ 설명 생성 │       │           │
                   └───────────┘       └───────────┘       └───────────┘
```

### Query Guard Rules

| Rule | Action |
|------|--------|
| CREATE, MERGE, DELETE, SET, REMOVE | 차단 |
| CALL, APOC, db.*, system.* | 차단 |
| LIMIT 없음 | 자동 추가 (기본 50) |
| 알 수 없는 라벨/관계 | 경고 |
| 깊이 > max_depth | 제한 |

### Graph Visualization (react-force-graph-2d)

- **Force Simulation**: D3.js 기반 물리 시뮬레이션
- **Charge Strength**: -300 (노드 간 반발력)
- **Link Distance**: 100px (엣지 길이)
- **Link Curvature**: 0.2 (엣지 곡률)
- **Node Colors**: 라벨별 고유 색상 (Employee: 파랑, Skill: 초록, etc.)

### State Management (Zustand)

```typescript
// 주요 Store
- useChatStore: 채팅 메시지, 로딩 상태
- useGraphStore: 노드/엣지, 선택된 노드
- useUIStore: 활성 탭, 사이드바 상태
- useSchemaStore: 온톨로지 스키마 캐시
```

### Ontology Contract

`shared/ontology_contracts/hr_contract.json`:
- 노드 라벨 정의 (속성, 설명)
- 관계 타입 정의 (source, target, 속성)
- 예시 질문-쿼리 쌍 (29개)
- 쿼리 카테고리 (basic, aggregation, graph_visualization)
