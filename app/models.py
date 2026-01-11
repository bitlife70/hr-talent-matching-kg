"""SQLAlchemy models based on rdb_schema.md.

Tables:
- employee: (emp_id, name, dept_id, job_level, location, employment_type)
- dept: (dept_id, dept_name, parent_dept_id)
- skill_dictionary: (skill_id, skill_name, parent_skill_id, synonyms)
- skill_profile: (emp_id, skill_id, level, source, confidence, last_verified_dt)
- project: (project_id, project_name, project_type, domain, start_dt, end_dt)
- project_assignment: (emp_id, project_id, role, start_dt, end_dt, allocation_percent)
- availability: (emp_id, status, available_from, allocation_percent)
"""
from datetime import date
from sqlalchemy import (
    create_engine, Column, String, Integer, Float, Date, ForeignKey, Text
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from config import Config

Base = declarative_base()


class Dept(Base):
    __tablename__ = "dept"

    dept_id = Column(String(50), primary_key=True)
    dept_name = Column(String(200), nullable=False)
    parent_dept_id = Column(String(50), ForeignKey("dept.dept_id"), nullable=True)

    employees = relationship("Employee", back_populates="dept")


class Employee(Base):
    __tablename__ = "employee"

    emp_id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    dept_id = Column(String(50), ForeignKey("dept.dept_id"))
    job_level = Column(String(20))
    location = Column(String(100))
    employment_type = Column(String(50))

    dept = relationship("Dept", back_populates="employees")
    skill_profiles = relationship("SkillProfile", back_populates="employee")
    project_assignments = relationship("ProjectAssignment", back_populates="employee")
    availability = relationship("Availability", back_populates="employee", uselist=False)


class SkillDictionary(Base):
    __tablename__ = "skill_dictionary"

    skill_id = Column(String(50), primary_key=True)
    skill_name = Column(String(200), nullable=False)
    parent_skill_id = Column(String(50), ForeignKey("skill_dictionary.skill_id"), nullable=True)
    synonyms = Column(Text)  # Comma-separated synonyms


class SkillProfile(Base):
    __tablename__ = "skill_profile"

    emp_id = Column(String(50), ForeignKey("employee.emp_id"), primary_key=True)
    skill_id = Column(String(50), ForeignKey("skill_dictionary.skill_id"), primary_key=True)
    level = Column(Integer, nullable=False)  # 1-5
    source = Column(String(50))  # self, project, course, test, manager
    confidence = Column(Float)  # 0-1
    last_verified_dt = Column(Date)

    employee = relationship("Employee", back_populates="skill_profiles")
    skill = relationship("SkillDictionary")


class Project(Base):
    __tablename__ = "project"

    project_id = Column(String(50), primary_key=True)
    project_name = Column(String(200), nullable=False)
    project_type = Column(String(100))
    domain = Column(String(100))
    start_dt = Column(Date)
    end_dt = Column(Date)
    status = Column(String(50))  # 진행중, 완료, 보류
    description = Column(String(500))  # 프로젝트 설명
    budget = Column(String(50))  # 예산 규모
    priority = Column(String(20))  # high, medium, low

    assignments = relationship("ProjectAssignment", back_populates="project")


class ProjectAssignment(Base):
    __tablename__ = "project_assignment"

    emp_id = Column(String(50), ForeignKey("employee.emp_id"), primary_key=True)
    project_id = Column(String(50), ForeignKey("project.project_id"), primary_key=True)
    role = Column(String(100))
    start_dt = Column(Date)
    end_dt = Column(Date)
    allocation_percent = Column(Integer)

    employee = relationship("Employee", back_populates="project_assignments")
    project = relationship("Project", back_populates="assignments")


class Availability(Base):
    __tablename__ = "availability"

    emp_id = Column(String(50), ForeignKey("employee.emp_id"), primary_key=True)
    status = Column(String(50))  # available, partially_available, unavailable
    available_from = Column(Date)
    allocation_percent = Column(Integer)  # Available capacity

    employee = relationship("Employee", back_populates="availability")


# Database setup
engine = create_engine(Config.POSTGRES_URI)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    """Create all tables."""
    Base.metadata.create_all(engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
