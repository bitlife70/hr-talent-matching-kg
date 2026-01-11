"""Sample data for PoC testing.

Provides realistic HR data including:
- Employees with various skill levels
- Skill dictionary with hierarchy and synonyms
- Project history
- Availability information
"""
from datetime import date, timedelta
from app.models import (
    Base, engine, SessionLocal,
    Dept, Employee, SkillDictionary, SkillProfile,
    Project, ProjectAssignment, Availability
)


def load_sample_data():
    """Load sample data into PostgreSQL."""
    Base.metadata.create_all(engine)
    session = SessionLocal()

    try:
        # Clear existing data
        session.query(Availability).delete()
        session.query(ProjectAssignment).delete()
        session.query(SkillProfile).delete()
        session.query(Project).delete()
        session.query(Employee).delete()
        session.query(SkillDictionary).delete()
        session.query(Dept).delete()
        session.commit()

        # =====================
        # Departments (6 teams)
        # =====================
        depts = [
            Dept(dept_id="D001", dept_name="IT본부", parent_dept_id=None),
            Dept(dept_id="D002", dept_name="AI팀", parent_dept_id="D001"),
            Dept(dept_id="D003", dept_name="HR팀", parent_dept_id=None),
            Dept(dept_id="D004", dept_name="DX추진팀", parent_dept_id="D001"),
            Dept(dept_id="D005", dept_name="클라우드팀", parent_dept_id="D001"),
            Dept(dept_id="D006", dept_name="데이터팀", parent_dept_id="D001"),
        ]
        session.add_all(depts)
        session.commit()

        # =====================
        # Skill Dictionary (20+ skills with hierarchy)
        # =====================
        skills = [
            # Programming Languages
            SkillDictionary(skill_id="SK001", skill_name="Python", parent_skill_id=None,
                          synonyms="파이썬,py"),
            SkillDictionary(skill_id="SK002", skill_name="Java", parent_skill_id=None,
                          synonyms="자바"),
            SkillDictionary(skill_id="SK003", skill_name="JavaScript", parent_skill_id=None,
                          synonyms="JS,자바스크립트"),
            SkillDictionary(skill_id="SK004", skill_name="TypeScript", parent_skill_id="SK003",
                          synonyms="TS,타입스크립트"),
            SkillDictionary(skill_id="SK005", skill_name="Go", parent_skill_id=None,
                          synonyms="Golang,고랭"),
            SkillDictionary(skill_id="SK006", skill_name="Rust", parent_skill_id=None,
                          synonyms="러스트"),

            # AI/ML
            SkillDictionary(skill_id="SK010", skill_name="Machine Learning", parent_skill_id=None,
                          synonyms="ML,머신러닝,기계학습"),
            SkillDictionary(skill_id="SK011", skill_name="LLM", parent_skill_id="SK010",
                          synonyms="Large Language Model,대규모언어모델,GPT"),
            SkillDictionary(skill_id="SK012", skill_name="NLP", parent_skill_id="SK010",
                          synonyms="Natural Language Processing,자연어처리"),
            SkillDictionary(skill_id="SK013", skill_name="Computer Vision", parent_skill_id="SK010",
                          synonyms="CV,컴퓨터비전,이미지인식"),
            SkillDictionary(skill_id="SK014", skill_name="Deep Learning", parent_skill_id="SK010",
                          synonyms="DL,딥러닝"),
            SkillDictionary(skill_id="SK015", skill_name="RAG", parent_skill_id="SK011",
                          synonyms="Retrieval Augmented Generation"),

            # Data
            SkillDictionary(skill_id="SK020", skill_name="Data Analysis", parent_skill_id=None,
                          synonyms="데이터분석"),
            SkillDictionary(skill_id="SK021", skill_name="SQL", parent_skill_id="SK020",
                          synonyms=""),
            SkillDictionary(skill_id="SK022", skill_name="Neo4j", parent_skill_id="SK020",
                          synonyms="Graph DB,그래프DB,Cypher"),
            SkillDictionary(skill_id="SK023", skill_name="PostgreSQL", parent_skill_id="SK021",
                          synonyms="Postgres,포스트그레스"),
            SkillDictionary(skill_id="SK024", skill_name="MongoDB", parent_skill_id="SK020",
                          synonyms="몽고DB,NoSQL"),
            SkillDictionary(skill_id="SK025", skill_name="Spark", parent_skill_id="SK020",
                          synonyms="Apache Spark,스파크,PySpark"),

            # Cloud
            SkillDictionary(skill_id="SK030", skill_name="Cloud", parent_skill_id=None,
                          synonyms="클라우드"),
            SkillDictionary(skill_id="SK031", skill_name="AWS", parent_skill_id="SK030",
                          synonyms="Amazon Web Services"),
            SkillDictionary(skill_id="SK032", skill_name="Azure", parent_skill_id="SK030",
                          synonyms="Microsoft Azure"),
            SkillDictionary(skill_id="SK033", skill_name="GCP", parent_skill_id="SK030",
                          synonyms="Google Cloud Platform"),
            SkillDictionary(skill_id="SK034", skill_name="Kubernetes", parent_skill_id="SK030",
                          synonyms="K8s,쿠버네티스"),
            SkillDictionary(skill_id="SK035", skill_name="Docker", parent_skill_id="SK030",
                          synonyms="도커,컨테이너"),

            # Web
            SkillDictionary(skill_id="SK040", skill_name="React", parent_skill_id="SK003",
                          synonyms="리액트,ReactJS"),
            SkillDictionary(skill_id="SK041", skill_name="Next.js", parent_skill_id="SK040",
                          synonyms="넥스트,NextJS"),
            SkillDictionary(skill_id="SK042", skill_name="FastAPI", parent_skill_id="SK001",
                          synonyms="패스트API"),
            SkillDictionary(skill_id="SK043", skill_name="Spring Boot", parent_skill_id="SK002",
                          synonyms="스프링부트,Spring"),

            # Management
            SkillDictionary(skill_id="SK050", skill_name="Project Management", parent_skill_id=None,
                          synonyms="PM,프로젝트관리"),
            SkillDictionary(skill_id="SK051", skill_name="Agile", parent_skill_id="SK050",
                          synonyms="애자일,스크럼,Scrum"),
            SkillDictionary(skill_id="SK052", skill_name="Technical Writing", parent_skill_id=None,
                          synonyms="기술문서작성,Documentation"),
        ]
        session.add_all(skills)
        session.commit()

        # =====================
        # Employees (15 people)
        # =====================
        employees = [
            # AI팀
            Employee(emp_id="E001", name="홍길동", dept_id="D002",
                    job_level="과장", location="서울", employment_type="정규직"),
            Employee(emp_id="E002", name="김영희", dept_id="D002",
                    job_level="대리", location="서울", employment_type="정규직"),
            Employee(emp_id="E003", name="정수연", dept_id="D002",
                    job_level="사원", location="서울", employment_type="계약직"),

            # DX추진팀
            Employee(emp_id="E004", name="이철수", dept_id="D004",
                    job_level="차장", location="판교", employment_type="정규직"),
            Employee(emp_id="E005", name="최민준", dept_id="D004",
                    job_level="과장", location="판교", employment_type="정규직"),

            # HR팀
            Employee(emp_id="E006", name="박민수", dept_id="D003",
                    job_level="과장", location="서울", employment_type="정규직"),
            Employee(emp_id="E007", name="한지영", dept_id="D003",
                    job_level="대리", location="서울", employment_type="정규직"),

            # 클라우드팀
            Employee(emp_id="E008", name="윤서준", dept_id="D005",
                    job_level="과장", location="판교", employment_type="정규직"),
            Employee(emp_id="E009", name="강다은", dept_id="D005",
                    job_level="대리", location="판교", employment_type="정규직"),
            Employee(emp_id="E010", name="임현우", dept_id="D005",
                    job_level="사원", location="서울", employment_type="정규직"),

            # 데이터팀
            Employee(emp_id="E011", name="조예린", dept_id="D006",
                    job_level="차장", location="서울", employment_type="정규직"),
            Employee(emp_id="E012", name="송태호", dept_id="D006",
                    job_level="과장", location="서울", employment_type="정규직"),
            Employee(emp_id="E013", name="오민지", dept_id="D006",
                    job_level="대리", location="판교", employment_type="정규직"),

            # IT본부 (직속)
            Employee(emp_id="E014", name="권혁진", dept_id="D001",
                    job_level="부장", location="서울", employment_type="정규직"),
            Employee(emp_id="E015", name="신유나", dept_id="D001",
                    job_level="과장", location="서울", employment_type="정규직"),
        ]
        session.add_all(employees)
        session.commit()

        today = date.today()

        # =====================
        # Skill Profiles (다양한 스킬 조합)
        # =====================
        skill_profiles = [
            # E001 홍길동 - AI팀 테크리드, Python/LLM/PM
            SkillProfile(emp_id="E001", skill_id="SK001", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E001", skill_id="SK011", level=4, source="course",
                        confidence=0.7, last_verified_dt=today - timedelta(days=60)),
            SkillProfile(emp_id="E001", skill_id="SK015", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=20)),
            SkillProfile(emp_id="E001", skill_id="SK050", level=3, source="manager",
                        confidence=0.85, last_verified_dt=today - timedelta(days=90)),
            SkillProfile(emp_id="E001", skill_id="SK042", level=4, source="project",
                        confidence=0.9, last_verified_dt=today - timedelta(days=30)),

            # E002 김영희 - ML 스페셜리스트
            SkillProfile(emp_id="E002", skill_id="SK001", level=4, source="project",
                        confidence=0.9, last_verified_dt=today - timedelta(days=45)),
            SkillProfile(emp_id="E002", skill_id="SK010", level=5, source="test",
                        confidence=0.95, last_verified_dt=today - timedelta(days=20)),
            SkillProfile(emp_id="E002", skill_id="SK012", level=4, source="project",
                        confidence=0.9, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E002", skill_id="SK014", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=15)),
            SkillProfile(emp_id="E002", skill_id="SK025", level=3, source="course",
                        confidence=0.7, last_verified_dt=today - timedelta(days=100)),

            # E003 정수연 - 주니어 개발자
            SkillProfile(emp_id="E003", skill_id="SK001", level=3, source="course",
                        confidence=0.7, last_verified_dt=today - timedelta(days=60)),
            SkillProfile(emp_id="E003", skill_id="SK011", level=2, source="self",
                        confidence=0.4, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E003", skill_id="SK040", level=3, source="project",
                        confidence=0.75, last_verified_dt=today - timedelta(days=45)),

            # E004 이철수 - PM/테크 리더
            SkillProfile(emp_id="E004", skill_id="SK050", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=15)),
            SkillProfile(emp_id="E004", skill_id="SK051", level=5, source="course",
                        confidence=0.9, last_verified_dt=today - timedelta(days=100)),
            SkillProfile(emp_id="E004", skill_id="SK001", level=3, source="self",
                        confidence=0.5, last_verified_dt=today - timedelta(days=200)),
            SkillProfile(emp_id="E004", skill_id="SK002", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=180)),

            # E005 최민준 - 풀스택 개발자
            SkillProfile(emp_id="E005", skill_id="SK003", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=20)),
            SkillProfile(emp_id="E005", skill_id="SK004", level=4, source="project",
                        confidence=0.9, last_verified_dt=today - timedelta(days=25)),
            SkillProfile(emp_id="E005", skill_id="SK040", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=15)),
            SkillProfile(emp_id="E005", skill_id="SK041", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E005", skill_id="SK001", level=3, source="course",
                        confidence=0.7, last_verified_dt=today - timedelta(days=90)),

            # E006 박민수 - HR 도메인 + 분석
            SkillProfile(emp_id="E006", skill_id="SK020", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=40)),
            SkillProfile(emp_id="E006", skill_id="SK021", level=3, source="course",
                        confidence=0.7, last_verified_dt=today - timedelta(days=180)),
            SkillProfile(emp_id="E006", skill_id="SK011", level=2, source="self",
                        confidence=0.4, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E006", skill_id="SK052", level=4, source="manager",
                        confidence=0.85, last_verified_dt=today - timedelta(days=60)),

            # E007 한지영 - HR BA
            SkillProfile(emp_id="E007", skill_id="SK020", level=3, source="project",
                        confidence=0.8, last_verified_dt=today - timedelta(days=50)),
            SkillProfile(emp_id="E007", skill_id="SK021", level=4, source="test",
                        confidence=0.9, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E007", skill_id="SK052", level=3, source="manager",
                        confidence=0.75, last_verified_dt=today - timedelta(days=90)),

            # E008 윤서준 - 클라우드 아키텍트
            SkillProfile(emp_id="E008", skill_id="SK031", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=10)),
            SkillProfile(emp_id="E008", skill_id="SK034", level=5, source="test",
                        confidence=0.95, last_verified_dt=today - timedelta(days=20)),
            SkillProfile(emp_id="E008", skill_id="SK035", level=5, source="project",
                        confidence=0.9, last_verified_dt=today - timedelta(days=15)),
            SkillProfile(emp_id="E008", skill_id="SK005", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E008", skill_id="SK001", level=3, source="self",
                        confidence=0.6, last_verified_dt=today - timedelta(days=120)),

            # E009 강다은 - DevOps 엔지니어
            SkillProfile(emp_id="E009", skill_id="SK032", level=4, source="project",
                        confidence=0.9, last_verified_dt=today - timedelta(days=25)),
            SkillProfile(emp_id="E009", skill_id="SK034", level=4, source="course",
                        confidence=0.8, last_verified_dt=today - timedelta(days=45)),
            SkillProfile(emp_id="E009", skill_id="SK035", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E009", skill_id="SK001", level=3, source="project",
                        confidence=0.75, last_verified_dt=today - timedelta(days=60)),

            # E010 임현우 - 주니어 클라우드 엔지니어
            SkillProfile(emp_id="E010", skill_id="SK031", level=2, source="course",
                        confidence=0.6, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E010", skill_id="SK035", level=3, source="project",
                        confidence=0.75, last_verified_dt=today - timedelta(days=20)),
            SkillProfile(emp_id="E010", skill_id="SK001", level=2, source="course",
                        confidence=0.6, last_verified_dt=today - timedelta(days=90)),

            # E011 조예린 - 데이터 아키텍트
            SkillProfile(emp_id="E011", skill_id="SK020", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=10)),
            SkillProfile(emp_id="E011", skill_id="SK021", level=5, source="test",
                        confidence=0.95, last_verified_dt=today - timedelta(days=15)),
            SkillProfile(emp_id="E011", skill_id="SK022", level=4, source="project",
                        confidence=0.9, last_verified_dt=today - timedelta(days=20)),
            SkillProfile(emp_id="E011", skill_id="SK023", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=10)),
            SkillProfile(emp_id="E011", skill_id="SK025", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E011", skill_id="SK001", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=25)),

            # E012 송태호 - 데이터 엔지니어
            SkillProfile(emp_id="E012", skill_id="SK025", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=15)),
            SkillProfile(emp_id="E012", skill_id="SK001", level=4, source="project",
                        confidence=0.9, last_verified_dt=today - timedelta(days=20)),
            SkillProfile(emp_id="E012", skill_id="SK021", level=4, source="test",
                        confidence=0.85, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E012", skill_id="SK031", level=3, source="course",
                        confidence=0.7, last_verified_dt=today - timedelta(days=60)),

            # E013 오민지 - 데이터 분석가
            SkillProfile(emp_id="E013", skill_id="SK020", level=4, source="project",
                        confidence=0.9, last_verified_dt=today - timedelta(days=20)),
            SkillProfile(emp_id="E013", skill_id="SK001", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=25)),
            SkillProfile(emp_id="E013", skill_id="SK010", level=3, source="course",
                        confidence=0.7, last_verified_dt=today - timedelta(days=45)),
            SkillProfile(emp_id="E013", skill_id="SK022", level=3, source="project",
                        confidence=0.8, last_verified_dt=today - timedelta(days=30)),

            # E014 권혁진 - IT본부장
            SkillProfile(emp_id="E014", skill_id="SK050", level=5, source="manager",
                        confidence=0.95, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E014", skill_id="SK030", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=60)),
            SkillProfile(emp_id="E014", skill_id="SK052", level=4, source="manager",
                        confidence=0.85, last_verified_dt=today - timedelta(days=45)),

            # E015 신유나 - 시니어 아키텍트
            SkillProfile(emp_id="E015", skill_id="SK002", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=15)),
            SkillProfile(emp_id="E015", skill_id="SK043", level=5, source="project",
                        confidence=0.95, last_verified_dt=today - timedelta(days=20)),
            SkillProfile(emp_id="E015", skill_id="SK034", level=4, source="course",
                        confidence=0.8, last_verified_dt=today - timedelta(days=45)),
            SkillProfile(emp_id="E015", skill_id="SK031", level=4, source="project",
                        confidence=0.85, last_verified_dt=today - timedelta(days=30)),
            SkillProfile(emp_id="E015", skill_id="SK050", level=3, source="manager",
                        confidence=0.75, last_verified_dt=today - timedelta(days=90)),
        ]
        session.add_all(skill_profiles)
        session.commit()

        # =====================
        # Projects (7개 - 다양한 도메인)
        # =====================
        projects = [
            Project(project_id="P001", project_name="HR Analytics 플랫폼",
                   project_type="신규개발", domain="HR",
                   start_dt=today - timedelta(days=180), end_dt=today - timedelta(days=30),
                   status="완료", priority="high", budget="5억",
                   description="인사 데이터 기반 이직 예측, 성과 분석, 인력 배치 최적화를 위한 통합 분석 플랫폼 구축"),
            Project(project_id="P002", project_name="AI 챗봇 구축",
                   project_type="신규개발", domain="AI",
                   start_dt=today - timedelta(days=120), end_dt=None,
                   status="진행중", priority="high", budget="3억",
                   description="GPT 기반 사내 업무 지원 챗봇. FAQ 자동 응답, 문서 검색, 업무 프로세스 안내 기능 포함"),
            Project(project_id="P003", project_name="데이터 레이크 구축",
                   project_type="DX", domain="Data",
                   start_dt=today - timedelta(days=90), end_dt=None,
                   status="진행중", priority="high", budget="8억",
                   description="전사 데이터 통합 저장소 구축. AWS S3 + Spark 기반 빅데이터 분석 인프라 구성"),
            Project(project_id="P004", project_name="클라우드 마이그레이션",
                   project_type="인프라", domain="Cloud",
                   start_dt=today - timedelta(days=200), end_dt=today - timedelta(days=60),
                   status="완료", priority="high", budget="10억",
                   description="온프레미스 시스템의 AWS 클라우드 전환. 200개 이상 서버 마이그레이션 및 아키텍처 현대화"),
            Project(project_id="P005", project_name="고객 추천 시스템",
                   project_type="신규개발", domain="AI",
                   start_dt=today - timedelta(days=150), end_dt=today - timedelta(days=20),
                   status="완료", priority="medium", budget="2억",
                   description="협업 필터링 + 딥러닝 기반 개인화 상품 추천 엔진. A/B 테스트 결과 전환율 15% 향상"),
            Project(project_id="P006", project_name="사내 포털 리뉴얼",
                   project_type="리뉴얼", domain="Web",
                   start_dt=today - timedelta(days=60), end_dt=None,
                   status="진행중", priority="medium", budget="1.5억",
                   description="레거시 사내 포털 현대화. React + Next.js 기반 SPA 전환, 모바일 반응형 UI 적용"),
            Project(project_id="P007", project_name="Knowledge Graph 구축",
                   project_type="PoC", domain="Data",
                   start_dt=today - timedelta(days=30), end_dt=None,
                   status="진행중", priority="medium", budget="0.5억",
                   description="Neo4j 기반 HR 지식 그래프 PoC. 직원 스킬, 프로젝트 이력, 조직 관계 시각화 및 인재 검색"),
        ]
        session.add_all(projects)
        session.commit()

        # =====================
        # Project Assignments (다양한 협업 관계)
        # =====================
        assignments = [
            # P001 HR Analytics - HR팀 + AI팀 협업
            ProjectAssignment(emp_id="E001", project_id="P001", role="Tech Lead",
                            start_dt=today - timedelta(days=180),
                            end_dt=today - timedelta(days=30), allocation_percent=50),
            ProjectAssignment(emp_id="E006", project_id="P001", role="Business Analyst",
                            start_dt=today - timedelta(days=180),
                            end_dt=today - timedelta(days=30), allocation_percent=100),
            ProjectAssignment(emp_id="E007", project_id="P001", role="Data Analyst",
                            start_dt=today - timedelta(days=180),
                            end_dt=today - timedelta(days=30), allocation_percent=80),
            ProjectAssignment(emp_id="E011", project_id="P001", role="Data Architect",
                            start_dt=today - timedelta(days=180),
                            end_dt=today - timedelta(days=30), allocation_percent=30),

            # P002 AI 챗봇 - AI팀 중심
            ProjectAssignment(emp_id="E001", project_id="P002", role="Tech Lead",
                            start_dt=today - timedelta(days=120),
                            end_dt=None, allocation_percent=50),
            ProjectAssignment(emp_id="E002", project_id="P002", role="ML Engineer",
                            start_dt=today - timedelta(days=120),
                            end_dt=None, allocation_percent=80),
            ProjectAssignment(emp_id="E003", project_id="P002", role="Developer",
                            start_dt=today - timedelta(days=90),
                            end_dt=None, allocation_percent=100),

            # P003 데이터 레이크 - 데이터팀 중심
            ProjectAssignment(emp_id="E004", project_id="P003", role="PM",
                            start_dt=today - timedelta(days=90),
                            end_dt=None, allocation_percent=100),
            ProjectAssignment(emp_id="E011", project_id="P003", role="Data Architect",
                            start_dt=today - timedelta(days=90),
                            end_dt=None, allocation_percent=70),
            ProjectAssignment(emp_id="E012", project_id="P003", role="Data Engineer",
                            start_dt=today - timedelta(days=90),
                            end_dt=None, allocation_percent=100),
            ProjectAssignment(emp_id="E008", project_id="P003", role="Cloud Architect",
                            start_dt=today - timedelta(days=90),
                            end_dt=None, allocation_percent=30),

            # P004 클라우드 마이그레이션 - 클라우드팀 중심
            ProjectAssignment(emp_id="E008", project_id="P004", role="Cloud Architect",
                            start_dt=today - timedelta(days=200),
                            end_dt=today - timedelta(days=60), allocation_percent=100),
            ProjectAssignment(emp_id="E009", project_id="P004", role="DevOps Engineer",
                            start_dt=today - timedelta(days=200),
                            end_dt=today - timedelta(days=60), allocation_percent=100),
            ProjectAssignment(emp_id="E015", project_id="P004", role="Tech Advisor",
                            start_dt=today - timedelta(days=200),
                            end_dt=today - timedelta(days=60), allocation_percent=20),

            # P005 고객 추천 시스템 - AI팀 + 데이터팀
            ProjectAssignment(emp_id="E002", project_id="P005", role="ML Lead",
                            start_dt=today - timedelta(days=150),
                            end_dt=today - timedelta(days=20), allocation_percent=50),
            ProjectAssignment(emp_id="E013", project_id="P005", role="Data Analyst",
                            start_dt=today - timedelta(days=150),
                            end_dt=today - timedelta(days=20), allocation_percent=100),
            ProjectAssignment(emp_id="E012", project_id="P005", role="Data Engineer",
                            start_dt=today - timedelta(days=150),
                            end_dt=today - timedelta(days=20), allocation_percent=50),

            # P006 사내 포털 - DX팀 + 클라우드팀
            ProjectAssignment(emp_id="E005", project_id="P006", role="Frontend Lead",
                            start_dt=today - timedelta(days=60),
                            end_dt=None, allocation_percent=100),
            ProjectAssignment(emp_id="E010", project_id="P006", role="Backend Developer",
                            start_dt=today - timedelta(days=60),
                            end_dt=None, allocation_percent=100),
            ProjectAssignment(emp_id="E015", project_id="P006", role="Backend Lead",
                            start_dt=today - timedelta(days=60),
                            end_dt=None, allocation_percent=50),

            # P007 Knowledge Graph - 다양한 팀 참여
            ProjectAssignment(emp_id="E001", project_id="P007", role="Tech Lead",
                            start_dt=today - timedelta(days=30),
                            end_dt=None, allocation_percent=30),
            ProjectAssignment(emp_id="E011", project_id="P007", role="Data Architect",
                            start_dt=today - timedelta(days=30),
                            end_dt=None, allocation_percent=50),
            ProjectAssignment(emp_id="E013", project_id="P007", role="Data Analyst",
                            start_dt=today - timedelta(days=30),
                            end_dt=None, allocation_percent=80),
            ProjectAssignment(emp_id="E006", project_id="P007", role="Domain Expert",
                            start_dt=today - timedelta(days=30),
                            end_dt=None, allocation_percent=20),
        ]
        session.add_all(assignments)
        session.commit()

        # =====================
        # Availability (15명)
        # =====================
        availabilities = [
            Availability(emp_id="E001", status="partially_available",
                        available_from=today, allocation_percent=20),
            Availability(emp_id="E002", status="partially_available",
                        available_from=today, allocation_percent=20),
            Availability(emp_id="E003", status="unavailable",
                        available_from=today + timedelta(days=30), allocation_percent=0),
            Availability(emp_id="E004", status="unavailable",
                        available_from=today + timedelta(days=60), allocation_percent=0),
            Availability(emp_id="E005", status="unavailable",
                        available_from=today + timedelta(days=30), allocation_percent=0),
            Availability(emp_id="E006", status="partially_available",
                        available_from=today, allocation_percent=80),
            Availability(emp_id="E007", status="available",
                        available_from=today, allocation_percent=100),
            Availability(emp_id="E008", status="partially_available",
                        available_from=today, allocation_percent=70),
            Availability(emp_id="E009", status="available",
                        available_from=today, allocation_percent=100),
            Availability(emp_id="E010", status="unavailable",
                        available_from=today + timedelta(days=30), allocation_percent=0),
            Availability(emp_id="E011", status="partially_available",
                        available_from=today, allocation_percent=30),
            Availability(emp_id="E012", status="unavailable",
                        available_from=today + timedelta(days=60), allocation_percent=0),
            Availability(emp_id="E013", status="partially_available",
                        available_from=today, allocation_percent=20),
            Availability(emp_id="E014", status="partially_available",
                        available_from=today, allocation_percent=50),
            Availability(emp_id="E015", status="partially_available",
                        available_from=today, allocation_percent=50),
        ]
        session.add_all(availabilities)
        session.commit()

        print("=" * 50)
        print("Sample data loaded successfully!")
        print("=" * 50)
        print(f"  Departments: {len(depts)}")
        print(f"  Employees: {len(employees)}")
        print(f"  Skills: {len(skills)}")
        print(f"  Skill Profiles: {len(skill_profiles)}")
        print(f"  Projects: {len(projects)}")
        print(f"  Assignments: {len(assignments)}")
        print(f"  Availabilities: {len(availabilities)}")
        print("=" * 50)

    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


if __name__ == "__main__":
    load_sample_data()
