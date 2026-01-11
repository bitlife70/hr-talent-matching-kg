# Product Requirements Document
## HR Talent Search & Matching System (Ontology-based)

### 1. Purpose
Enable HR and project managers to search and match internal talent
based on skills, roles, experience, availability, and verified evidence.

### 2. Problems to Solve
- Keyword-based search returns unreliable results
- Self-declared skills lack trust
- No explainability in recommendations
- Difficult to match multi-dimensional requirements

### 3. Target Users
- HR Business Partners
- Project Managers
- AX / DX Program Managers

### 4. Core Use Cases
1. Search talent by role + skill + domain
2. Match candidates to project requirements
3. Rank candidates with weighted scores
4. Show evidence-based explanations

### 5. Success Criteria
- Search results are explainable
- Skill hierarchy & synonym expansion works
- Confidence-based ranking reduces false positives
- PoC runs with minimal HR data

### 6. Out of Scope (v0.1)
- External hiring
- Performance prediction ML
- ~~UI (API-only PoC)~~ → **Implemented in v0.2**

---

## GraphTalk UI (v0.2)

### 7. GraphTalk - Natural Language Graph Explorer

GraphTalk은 HR 온톨로지 지식그래프를 한국어 자연어로 탐색할 수 있는 웹 애플리케이션입니다.

#### 7.1 핵심 기능

| 기능 | 설명 |
|------|------|
| **자연어 질의** | 한국어 질문을 LLM이 Cypher 쿼리로 자동 변환 |
| **쿼리 투명성** | 생성된 Cypher 쿼리와 한국어 설명 표시 |
| **다중 뷰 결과** | 테이블, 그래프, JSON, Cypher 탭으로 결과 확인 |
| **인터랙티브 그래프** | 노드 클릭으로 상세 정보, 우클릭으로 이웃 확장 |
| **전체화면 그래프** | 그래프를 전체 화면으로 확대하여 탐색 |
| **스키마 탐색기** | 사이드바에서 노드 라벨, 관계 타입 확인 |
| **예시 쿼리** | 카테고리별 예시 질문 클릭으로 빠른 탐색 |
| **도움말 툴팁** | 각 UI 요소에 (?) 아이콘으로 사용법 안내 |
| **Query Guard** | 읽기 전용 쿼리만 허용, 위험한 작업 자동 차단 |

#### 7.2 UI 구성

```
┌─────────────────────────────────────────────────────────────────┐
│                         GraphTalk                               │
├──────────────┬────────────────────────────┬─────────────────────┤
│   Sidebar    │      Main Graph View       │    Right Panel      │
│              │                            │                     │
│ • Node Labels│  [Interactive Force Graph] │ • Selected Node     │
│ • Relations  │                            │   Properties        │
│ • Examples   │  Controls: +/- Zoom, Reset │ • Notes             │
│              │           Fullscreen       │                     │
├──────────────┴────────────────────────────┴─────────────────────┤
│                      Chat Panel                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Results: [Table] [Graph] [JSON] [Cypher]                │   │
│  └─────────────────────────────────────────────────────────┘   │
│  [질문을 입력하세요...                              ] [Send]    │
└─────────────────────────────────────────────────────────────────┘
```

#### 7.3 예시 질문

**기본 조회**
- "Python 스킬 레벨 4 이상인 직원 찾아줘"
- "서울 근무하는 PM 역할 직원 보여줘"
- "모든 스킬 목록과 보유 직원 수 알려줘"

**그래프 시각화**
- "직원과 스킬 연결 그래프로 보여줘"
- "프로젝트와 도메인 관계 그래프로 보여줘"
- "조직과 직원 연결 그래프로 보여줘"

**복잡한 관계 탐색**
- "김철수와 같은 프로젝트 했던 사람 보여줘"
- "AI 도메인 프로젝트에서 PM 역할 했던 사람"
- "Machine Learning 상위 스킬 모두 보여줘"

#### 7.4 기술 스택

- **Frontend**: Next.js 15, React 19, TypeScript, Tailwind CSS, Zustand
- **Backend**: FastAPI, Python 3.11+
- **Graph Visualization**: react-force-graph-2d (D3.js 기반)
- **LLM**: OpenAI GPT-4o-mini
- **Database**: Neo4j 5.x, SQLite (메타데이터)
