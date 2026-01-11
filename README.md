# HR Talent Matching Knowledge Graph

온톨로지 기반 HR 인재 검색/매칭 시스템입니다. 시맨틱 검색, 신뢰도 기반 스코어링, 설명가능한 결과를 제공합니다.

## 시스템 구성

```
┌─────────────────────────────────────────────────────────────────┐
│                    HR Talent Matching System                     │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │  PostgreSQL  │───▶│    Neo4j     │◀───│   FastAPI    │      │
│  │  (RDB 원천)  │    │ (Knowledge   │    │  (REST API)  │      │
│  │   :5433      │    │   Graph)     │    │   :8000      │      │
│  └──────────────┘    │   :7687      │    └──────────────┘      │
│                      └──────────────┘                           │
│                             ▲                                   │
│                             │                                   │
│  ┌──────────────────────────┴────────────────────────────────┐ │
│  │                      GraphTalk                             │ │
│  │  ┌──────────────┐    ┌──────────────┐    ┌─────────────┐  │ │
│  │  │   Next.js    │───▶│   FastAPI    │───▶│   OpenAI    │  │ │
│  │  │ (Frontend)   │    │  (Backend)   │    │ (NL→Cypher) │  │ │
│  │  │   :3000      │    │   :8001      │    └─────────────┘  │ │
│  │  └──────────────┘    └──────────────┘                      │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## 빠른 시작

### 사전 요구사항

- Python 3.11+
- Node.js 18+
- Docker Desktop
- OpenAI API 키

### 1. 전체 시스템 시작

```batch
# Windows
start_all.bat
```

또는 수동으로:

```bash
# 1. Docker 컨테이너 시작
docker-compose up -d

# 2. HR Talent API 시작 (터미널 1)
python main.py

# 3. GraphTalk API 시작 (터미널 2)
cd graphtalk-app/backend
python main.py

# 4. GraphTalk 프론트엔드 시작 (터미널 3)
cd graphtalk-app/frontend
npm run dev
```

### 2. 접속 URL

| 서비스 | URL | 설명 |
|--------|-----|------|
| Neo4j Browser | http://localhost:7474 | 그래프 DB 직접 조회 |
| HR Talent API | http://localhost:8000/docs | 인재 매칭 API |
| GraphTalk API | http://localhost:8001/docs | NL→Cypher API |
| GraphTalk UI | http://localhost:3000 | 채팅 인터페이스 |

### 3. 전체 시스템 종료

```batch
stop_all.bat
```

## 프로젝트 구조

```
hr-talent-matching-kg/
├── app/                      # HR Talent Matching 핵심 모듈
│   ├── api.py               # FastAPI 엔드포인트
│   ├── graph_db.py          # Neo4j 연결 및 스키마
│   ├── matching_engine.py   # 매칭 알고리즘
│   ├── models.py            # SQLAlchemy 모델
│   ├── ingestion.py         # RDB→Neo4j 동기화
│   └── schemas.py           # Pydantic 스키마
├── graphtalk-app/           # GraphTalk (NL→Cypher 탐색기)
│   ├── backend/             # FastAPI 백엔드
│   │   ├── main.py
│   │   ├── query_guard.py   # 쿼리 안전 검증
│   │   ├── nl_to_cypher.py  # OpenAI 기반 변환
│   │   └── ...
│   ├── frontend/            # Next.js 프론트엔드
│   │   ├── src/
│   │   └── ...
│   └── README.md
├── shared/
│   └── ontology_contracts/  # 온톨로지 스키마 계약서
│       └── hr_contract.json
├── scripts/
│   └── init_data.py         # 샘플 데이터 초기화
├── specs/                   # 설계 문서
│   ├── prd.md
│   ├── architecture.md
│   ├── ontology.md
│   └── ...
├── docker-compose.yml       # Neo4j + PostgreSQL
├── main.py                  # HR Talent API 진입점
├── start_all.bat           # 전체 시작 스크립트
├── stop_all.bat            # 전체 종료 스크립트
└── README.md
```

## 주요 기능

### 1. HR Talent Matching API

신뢰도 기반 인재 매칭 시스템:

```bash
# 인재 검색 예시
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{
    "roles": ["Developer"],
    "skills": [{"name": "Python", "minLevel": 4, "weight": 1.0}],
    "availability": 50
  }'
```

**스코어링 공식**:
```
score = Σ (level/required) × confidence × source_weight × recency × weight
```

- **신뢰도 가중치**: project(0.9), manager(0.8), test(0.85), course(0.65), self(0.4)
- **최신성**: <3개월(1.0), <6개월(0.9), <12개월(0.75), 이후(0.6)

### 2. GraphTalk (자연어 그래프 탐색)

한국어로 Neo4j 지식그래프를 탐색:

```
"Python 스킬 레벨 4 이상인 사람 보여줘"
"홍길동과 같은 프로젝트 했던 사람 찾아줘"
"PM 역할 중에서 HR 도메인 경험 있는 사람"
```

**안전 장치**:
- 쓰기 작업 자동 차단 (CREATE, DELETE 등)
- LIMIT 자동 추가 (기본 50개)
- 온톨로지에 없는 스키마 사용 차단

## 온톨로지 (Knowledge Graph Schema)

### 노드 타입

| 라벨 | 설명 | 주요 속성 |
|------|------|----------|
| Employee | 직원 | emp_id, name, job_level |
| Skill | 스킬/역량 | skill_name, synonyms |
| Project | 프로젝트 | name, type, start/end |
| JobRole | 직무 역할 | name (Developer, PM 등) |
| Domain | 산업 도메인 | name (HR, Finance 등) |
| OrgUnit | 조직 단위 | dept_id, name |
| Availability | 가용성 | status, allocation_percent |

### 관계 타입

| 관계 | 설명 | 속성 |
|------|------|------|
| HAS_SKILL | 직원→스킬 | level, confidence, source |
| WORKED_ON | 직원→프로젝트 | role, start, end |
| PLAYS_ROLE | 직원→역할 | - |
| IN_DOMAIN | 프로젝트→도메인 | - |
| IS_A | 스킬→상위스킬 | 계층 구조 |

## 환경 설정

### .env 파일 (프로젝트 루트)

```env
# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# PostgreSQL
POSTGRES_URI=postgresql+psycopg://postgres:password@localhost:5433/hr_talent
```

### graphtalk-app/backend/.env

```env
# Neo4j (동일)
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# OpenAI (필수)
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

## 개발 명령어

```bash
# 의존성 설치
pip install -r requirements.txt
cd graphtalk-app/frontend && npm install

# 샘플 데이터 초기화
python scripts/init_data.py

# 테스트
curl http://localhost:8000/api/v1/health
curl http://localhost:8001/api/health
```

## 트러블슈팅

### Docker 시작 실패
```
Docker Desktop이 실행 중인지 확인하세요.
```

### 포트 충돌
```bash
# 사용 중인 포트 확인
netstat -ano | findstr :8000
netstat -ano | findstr :8001
netstat -ano | findstr :3000
```

### OpenAI API 오류
```
graphtalk-app/backend/.env에서 OPENAI_API_KEY 확인
```

## 라이선스

MIT
