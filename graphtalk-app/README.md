# GraphTalk - HR 지식그래프 탐색기

한국어 자연어로 Neo4j HR 온톨로지 그래프를 탐색하는 웹 애플리케이션입니다.

## 주요 기능

- **한국어 자연어 쿼리**: 한국어 질문을 Cypher 쿼리로 자동 변환
- **쿼리 투명성**: 생성된 Cypher 쿼리와 설명 표시
- **다양한 결과 뷰**: 테이블, 그래프, Raw JSON, Cypher 탭
- **인터랙티브 그래프**: Force-directed 그래프 시각화, 노드/엣지 인터랙션
- **전체화면 모드**: 그래프를 전체 화면으로 확대하여 탐색
- **스키마 탐색기**: 노드 라벨, 관계 타입, 속성 정보 조회 (접기/펼치기)
- **예시 쿼리**: 카테고리별 29개 예시 질문으로 빠른 탐색
- **도움말 툴팁**: 각 UI 요소에 (?) 아이콘으로 사용법 안내
- **노트 기능**: 노드/관계에 메모 첨부
- **안전한 읽기 전용**: Query Guard로 쓰기 작업 차단

## 기술 스택

- **Frontend**: Next.js 15, React 19, TypeScript, Tailwind CSS, Zustand
- **Backend**: FastAPI, Python 3.11+
- **Graph DB**: Neo4j 5.x
- **LLM**: OpenAI GPT-4o-mini
- **Metadata DB**: SQLite (Notes 저장)

## 프로젝트 구조

```
graphtalk-app/
├── backend/                # FastAPI 백엔드
│   ├── main.py            # FastAPI 앱 진입점
│   ├── config.py          # 환경 설정
│   ├── query_guard.py     # Cypher 쿼리 검증
│   ├── neo4j_client.py    # Neo4j 클라이언트
│   ├── schema_explorer.py # 스키마 탐색
│   ├── nl_to_cypher.py    # NL→Cypher 파이프라인
│   ├── notes_db.py        # 노트 데이터베이스
│   ├── schemas.py         # Pydantic 스키마
│   └── requirements.txt
├── frontend/              # Next.js 프론트엔드
│   ├── src/
│   │   ├── app/          # Next.js App Router
│   │   ├── components/   # React 컴포넌트
│   │   ├── lib/          # API 클라이언트, 상태 관리
│   │   └── types/        # TypeScript 타입
│   └── package.json
└── docs/                  # 문서
```

## 시작하기

### 사전 요구사항

- Python 3.11+
- Node.js 18+
- Neo4j 5.x (Docker 또는 로컬 설치)
- OpenAI API 키

### 1. Neo4j 실행

기존 hr-talent-matching-kg의 Neo4j를 사용하거나:

```bash
docker-compose up -d neo4j
```

### 2. 백엔드 설정

```bash
cd graphtalk-app/backend

# 가상환경 생성 (선택사항)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 환경변수 설정
# .env 파일에서 OPENAI_API_KEY 설정

# 서버 실행
python main.py
```

백엔드: http://localhost:8001

### 3. 프론트엔드 설정

```bash
cd graphtalk-app/frontend

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

프론트엔드: http://localhost:3000

## API 엔드포인트

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| `/api/chat` | POST | 한국어 질문 → Cypher → 결과 |
| `/api/schema` | GET | 온톨로지 스키마 정보 |
| `/api/expand` | POST | 노드 이웃 확장 |
| `/api/notes` | GET/POST | 노트 조회/생성 |
| `/api/notes/{id}` | GET/PUT/DELETE | 노트 CRUD |
| `/api/health` | GET | 헬스 체크 |

## 예시 질문

### 기본 조회
```
- "Python 스킬 레벨 4 이상인 사람 보여줘"
- "PM 역할 중에서 HR 도메인 경험 있는 사람 찾아줘"
- "가용률 50% 이상인 개발자 보여줘"
- "모든 스킬 목록 보여줘"
```

### 그래프 시각화
```
- "직원과 스킬 연결 그래프로 보여줘"
- "프로젝트와 도메인 관계 그래프로 보여줘"
- "스킬 계층 구조 그래프로 보여줘"
- "조직과 직원 연결 그래프로 보여줘"
```

### 복잡한 관계 탐색
```
- "홍길동과 같은 프로젝트 했던 사람 보여줘"
- "AI 도메인 프로젝트에서 PM 역할 했던 사람"
- "Machine Learning 상위 스킬 모두 보여줘"
- "Employee는 어떤 속성이 있어?"
```

## 그래프 인터랙션

| 동작 | 설명 |
|------|------|
| **노드 클릭** | 우측 패널에 노드 상세 정보 표시 |
| **노드 우클릭** | 연결된 이웃 노드 확장 |
| **노드 드래그** | 노드 위치 고정 |
| **휠 스크롤** | 확대/축소 |
| **캔버스 드래그** | 그래프 이동 |
| **전체화면 버튼** | 그래프를 전체 화면으로 확대 |

### 그래프 컨트롤

- **+/-**: 확대/축소
- **↻**: 화면 맞춤 (Fit to View)
- **⤢**: 전체 화면 모드
- **ESC**: 전체 화면 종료

## 안전 장치 (Query Guard)

다음 작업은 자동으로 차단됩니다:

- **쓰기 작업**: CREATE, MERGE, DELETE, SET, REMOVE, DROP
- **시스템 호출**: CALL, APOC, db.*, system.*
- **무제한 쿼리**: LIMIT 없는 쿼리에 자동으로 LIMIT 50 추가
- **알 수 없는 스키마**: 온톨로지에 없는 라벨/관계 사용 차단

## 개발 참고

- 온톨로지 계약서: `shared/ontology_contracts/hr_contract.json`
- API 스펙: `docs/api_spec.md`
- UI 스펙: `docs/ui_spec.md`

## 라이선스

MIT
