"""RDB to Neo4j ingestion logic.

Based on mapping_rules.yaml and ontology.md:
- Transforms relational data into graph nodes and relationships
- Preserves skill hierarchy for semantic expansion
- Maintains confidence and verification metadata on HAS_SKILL edges
"""
from sqlalchemy import text
from app.models import SessionLocal
from app.graph_db import graph_db


def ingest_all():
    """Run full ingestion from PostgreSQL to Neo4j."""
    print("Starting ingestion...")

    # Initialize Neo4j schema
    graph_db.init_schema()

    db = SessionLocal()
    try:
        ingest_departments(db)
        ingest_skills(db)
        ingest_employees(db)
        ingest_skill_profiles(db)
        ingest_projects(db)
        ingest_project_assignments(db)
        ingest_availability(db)
        print("Ingestion completed successfully!")
    finally:
        db.close()


def ingest_departments(db):
    """Ingest OrgUnit nodes from dept table."""
    print("  Ingesting departments...")

    query = """
    MERGE (o:OrgUnit {dept_id: $dept_id})
    SET o.dept_name = $dept_name
    """

    results = db.execute(
        text("SELECT dept_id, dept_name, parent_dept_id FROM dept")
    ).fetchall()

    for row in results:
        graph_db.execute_write(query, {
            "dept_id": row.dept_id,
            "dept_name": row.dept_name,
        })

    # Create hierarchy relationships
    parent_query = """
    MATCH (child:OrgUnit {dept_id: $child_id})
    MATCH (parent:OrgUnit {dept_id: $parent_id})
    MERGE (child)-[:PART_OF]->(parent)
    """

    for row in results:
        if row.parent_dept_id:
            graph_db.execute_write(parent_query, {
                "child_id": row.dept_id,
                "parent_id": row.parent_dept_id,
            })


def ingest_skills(db):
    """Ingest Skill nodes with hierarchy from skill_dictionary."""
    print("  Ingesting skills...")

    query = """
    MERGE (s:Skill {skill_id: $skill_id})
    SET s.skill_name = $skill_name,
        s.synonyms = $synonyms
    """

    results = db.execute(
        text("SELECT skill_id, skill_name, parent_skill_id, synonyms FROM skill_dictionary")
    ).fetchall()

    for row in results:
        graph_db.execute_write(query, {
            "skill_id": row.skill_id,
            "skill_name": row.skill_name,
            "synonyms": row.synonyms or "",
        })

    # Create skill hierarchy (child IS_A parent)
    parent_query = """
    MATCH (child:Skill {skill_id: $child_id})
    MATCH (parent:Skill {skill_id: $parent_id})
    MERGE (child)-[:IS_A]->(parent)
    """

    for row in results:
        if row.parent_skill_id:
            graph_db.execute_write(parent_query, {
                "child_id": row.skill_id,
                "parent_id": row.parent_skill_id,
            })


def ingest_employees(db):
    """Ingest Employee nodes."""
    print("  Ingesting employees...")

    query = """
    MERGE (e:Employee {emp_id: $emp_id})
    SET e.name = $name,
        e.job_level = $job_level,
        e.location = $location,
        e.employment_type = $employment_type
    """

    dept_query = """
    MATCH (e:Employee {emp_id: $emp_id})
    MATCH (o:OrgUnit {dept_id: $dept_id})
    MERGE (e)-[:BELONGS_TO]->(o)
    """

    results = db.execute(
        text("SELECT emp_id, name, dept_id, job_level, location, employment_type FROM employee")
    ).fetchall()

    for row in results:
        graph_db.execute_write(query, {
            "emp_id": row.emp_id,
            "name": row.name,
            "job_level": row.job_level,
            "location": row.location,
            "employment_type": row.employment_type,
        })

        if row.dept_id:
            graph_db.execute_write(dept_query, {
                "emp_id": row.emp_id,
                "dept_id": row.dept_id,
            })


def ingest_skill_profiles(db):
    """Ingest HAS_SKILL relationships with properties.

    Critical properties (from ontology.md):
    - level (1~5)
    - confidence (0~1)
    - source (self, project, course, test, manager)
    - last_verified_dt
    """
    print("  Ingesting skill profiles...")

    query = """
    MATCH (e:Employee {emp_id: $emp_id})
    MATCH (s:Skill {skill_id: $skill_id})
    MERGE (e)-[r:HAS_SKILL]->(s)
    SET r.level = $level,
        r.confidence = $confidence,
        r.source = $source,
        r.last_verified_dt = $last_verified_dt
    """

    results = db.execute(
        text("SELECT emp_id, skill_id, level, source, confidence, last_verified_dt FROM skill_profile")
    ).fetchall()

    for row in results:
        graph_db.execute_write(query, {
            "emp_id": row.emp_id,
            "skill_id": row.skill_id,
            "level": row.level,
            "confidence": row.confidence,
            "source": row.source,
            "last_verified_dt": str(row.last_verified_dt) if row.last_verified_dt else None,
        })


def ingest_projects(db):
    """Ingest Project and Domain nodes."""
    print("  Ingesting projects...")

    project_query = """
    MERGE (p:Project {project_id: $project_id})
    SET p.name = $name,
        p.type = $type,
        p.start_date = $start_date,
        p.end_date = $end_date,
        p.status = $status,
        p.description = $description,
        p.budget = $budget,
        p.priority = $priority
    """

    domain_query = """
    MERGE (d:Domain {name: $domain})
    """

    project_domain_query = """
    MATCH (p:Project {project_id: $project_id})
    MATCH (d:Domain {name: $domain})
    MERGE (p)-[:IN_DOMAIN]->(d)
    """

    results = db.execute(
        text("SELECT project_id, project_name, project_type, domain, start_dt, end_dt, status, description, budget, priority FROM project")
    ).fetchall()

    for row in results:
        graph_db.execute_write(project_query, {
            "project_id": row.project_id,
            "name": row.project_name,
            "type": row.project_type,
            "start_date": str(row.start_dt) if row.start_dt else None,
            "end_date": str(row.end_dt) if row.end_dt else None,
            "status": row.status if row.status else ("완료" if row.end_dt else "진행중"),
            "description": row.description if row.description else None,
            "budget": row.budget if row.budget else None,
            "priority": row.priority if row.priority else "medium",
        })

        if row.domain:
            graph_db.execute_write(domain_query, {"domain": row.domain})
            graph_db.execute_write(project_domain_query, {
                "project_id": row.project_id,
                "domain": row.domain,
            })


def ingest_project_assignments(db):
    """Ingest WORKED_ON relationships and JobRole nodes."""
    print("  Ingesting project assignments...")

    role_query = """
    MERGE (r:JobRole {name: $role})
    """

    worked_on_query = """
    MATCH (e:Employee {emp_id: $emp_id})
    MATCH (p:Project {project_id: $project_id})
    MERGE (e)-[w:WORKED_ON]->(p)
    SET w.role = $role,
        w.start_dt = $start_dt,
        w.end_dt = $end_dt,
        w.allocation_percent = $allocation_percent
    """

    plays_role_query = """
    MATCH (e:Employee {emp_id: $emp_id})
    MATCH (r:JobRole {name: $role})
    MERGE (e)-[:PLAYS_ROLE]->(r)
    """

    results = db.execute(
        text("SELECT emp_id, project_id, role, start_dt, end_dt, allocation_percent FROM project_assignment")
    ).fetchall()

    for row in results:
        if row.role:
            graph_db.execute_write(role_query, {"role": row.role})

        graph_db.execute_write(worked_on_query, {
            "emp_id": row.emp_id,
            "project_id": row.project_id,
            "role": row.role,
            "start_dt": str(row.start_dt) if row.start_dt else None,
            "end_dt": str(row.end_dt) if row.end_dt else None,
            "allocation_percent": row.allocation_percent,
        })

        if row.role:
            graph_db.execute_write(plays_role_query, {
                "emp_id": row.emp_id,
                "role": row.role,
            })


def ingest_availability(db):
    """Ingest HAS_AVAILABILITY relationships."""
    print("  Ingesting availability...")

    query = """
    MATCH (e:Employee {emp_id: $emp_id})
    MERGE (a:Availability {emp_id: $emp_id})
    SET a.status = $status,
        a.available_from = $available_from,
        a.allocation_percent = $allocation_percent
    MERGE (e)-[:HAS_AVAILABILITY]->(a)
    """

    results = db.execute(
        text("SELECT emp_id, status, available_from, allocation_percent FROM availability")
    ).fetchall()

    for row in results:
        graph_db.execute_write(query, {
            "emp_id": row.emp_id,
            "status": row.status,
            "available_from": str(row.available_from) if row.available_from else None,
            "allocation_percent": row.allocation_percent,
        })


if __name__ == "__main__":
    ingest_all()
