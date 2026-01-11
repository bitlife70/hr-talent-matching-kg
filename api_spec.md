# API Specification

## Matching Engine API (v0.1)

### POST /search
Search talent directly

#### Request
```json
{
  "roles": ["PM"],
  "skills": [
    {"name":"Python","minLevel":4},
    {"name":"LLM","minLevel":3}
  ],
  "domain": "HR",
  "availability": 50
}
```

#### Response
```json
{
  "results": [
    {
      "empId": "E001",
      "name": "홍길동",
      "score": 0.87,
      "why": [
        "Python level 4 (project, verified 2025-11)",
        "LLM level 3 (course)",
        "HR AX project PM",
        "Available 60%"
      ]
    }
  ]
}
```

---

## GraphTalk API (v0.2)

Base URL: `http://localhost:8001`

### POST /api/chat
한국어 자연어 질문을 Cypher 쿼리로 변환하고 실행

#### Request
```json
{
  "message": "Python 스킬 레벨 4 이상인 직원 보여줘",
  "top_k": 50
}
```

#### Response
```json
{
  "interpretation_ko": "Python 스킬 레벨이 4 이상인 직원을 검색합니다.",
  "cypher": "MATCH (e:Employee)-[r:HAS_SKILL]->(s:Skill {name: 'Python'}) WHERE r.level >= 4 RETURN e, r, s LIMIT 50",
  "params": {},
  "rows": [
    {
      "e": {"_type": "node", "id": "4:xxx:37", "label": "Employee", "name": "홍길동", "emp_id": "E001"},
      "r": {"_type": "relationship", "id": "5:xxx:1", "type": "HAS_SKILL", "level": 4},
      "s": {"_type": "node", "id": "4:xxx:6", "label": "Skill", "name": "Python"}
    }
  ],
  "graph": {
    "nodes": [
      {"id": "4:xxx:37", "label": "Employee", "properties": {"name": "홍길동", "emp_id": "E001"}},
      {"id": "4:xxx:6", "label": "Skill", "properties": {"name": "Python"}}
    ],
    "edges": [
      {"id": "5:xxx:1", "type": "HAS_SKILL", "source": "4:xxx:37", "target": "4:xxx:6", "properties": {"level": 4}}
    ]
  },
  "why": ["예시 쿼리를 기반으로 생성됨"],
  "error": null
}
```

### GET /api/schema
온톨로지 스키마 정보 조회

#### Response
```json
{
  "labels": [
    {
      "name": "Employee",
      "description_ko": "직원 정보",
      "properties": [
        {"name": "emp_id", "type": "string", "description_ko": "사원번호"},
        {"name": "name", "type": "string", "description_ko": "이름"},
        {"name": "location", "type": "string", "description_ko": "근무지"}
      ]
    }
  ],
  "relationships": [
    {
      "type": "HAS_SKILL",
      "description_ko": "직원이 보유한 스킬",
      "source": "Employee",
      "target": "Skill",
      "properties": [
        {"name": "level", "type": "integer", "description_ko": "스킬 레벨 (1-5)"},
        {"name": "confidence", "type": "float", "description_ko": "신뢰도"}
      ]
    }
  ],
  "examples": [
    {
      "question_ko": "Python 스킬 가진 직원 보여줘",
      "cypher": "MATCH (e:Employee)-[r:HAS_SKILL]->(s:Skill {name: 'Python'}) RETURN e, r.level LIMIT 50",
      "category": "basic"
    }
  ]
}
```

### POST /api/expand
노드의 이웃 노드 확장

#### Request
```json
{
  "node_id": "4:0e3f93b5-6c98-4d71-9a69-4a2a5d44335e:37",
  "depth": 1,
  "limit": 20
}
```

#### Response
```json
{
  "graph": {
    "nodes": [...],
    "edges": [...]
  },
  "error": null
}
```

### GET /api/notes
노트 목록 조회

#### Query Parameters
- `entity_type`: "node" | "relationship" (optional)
- `entity_id`: 엔티티 ID (optional)

#### Response
```json
{
  "notes": [
    {
      "id": 1,
      "entity_type": "node",
      "entity_id": "4:xxx:37",
      "content": "핵심 인재로 관리 필요",
      "created_at": "2025-01-11T10:30:00Z",
      "updated_at": "2025-01-11T10:30:00Z"
    }
  ]
}
```

### POST /api/notes
새 노트 생성

#### Request
```json
{
  "entity_type": "node",
  "entity_id": "4:xxx:37",
  "content": "핵심 인재로 관리 필요"
}
```

### GET /api/notes/{id}
특정 노트 조회

### PUT /api/notes/{id}
노트 수정

#### Request
```json
{
  "content": "수정된 노트 내용"
}
```

### DELETE /api/notes/{id}
노트 삭제

### GET /api/health
서버 상태 확인

#### Response
```json
{
  "status": "ok",
  "neo4j": "connected",
  "timestamp": "2025-01-11T10:30:00Z"
}
```

---

## Error Responses

모든 API는 오류 시 다음 형식으로 응답:

```json
{
  "error": "에러 메시지 (한국어)",
  "detail": "상세 오류 정보 (optional)"
}
```

### HTTP Status Codes

| Code | Description |
|------|-------------|
| 200 | 성공 |
| 400 | 잘못된 요청 (쿼리 검증 실패 등) |
| 500 | 서버 오류 |
