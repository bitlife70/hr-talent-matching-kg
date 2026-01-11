"""Neo4j Knowledge Graph connection and schema management.

Based on ontology.md:
- Classes: Employee, OrgUnit, JobRole, Skill, Project, Domain, Course, Availability, Requirement
- Key relationship: HAS_SKILL with properties (level, confidence, source, last_updated)
"""
from contextlib import contextmanager
from neo4j import GraphDatabase
from config import Config


class GraphDB:
    """Neo4j connection and schema manager."""

    def __init__(self):
        self._driver = GraphDatabase.driver(
            Config.NEO4J_URI,
            auth=(Config.NEO4J_USER, Config.NEO4J_PASSWORD)
        )

    def close(self):
        self._driver.close()

    @contextmanager
    def session(self):
        session = self._driver.session()
        try:
            yield session
        finally:
            session.close()

    def init_schema(self):
        """Initialize Neo4j constraints and indexes based on ontology."""
        constraints = [
            # Unique constraints for node identifiers
            "CREATE CONSTRAINT emp_id IF NOT EXISTS FOR (e:Employee) REQUIRE e.emp_id IS UNIQUE",
            "CREATE CONSTRAINT skill_id IF NOT EXISTS FOR (s:Skill) REQUIRE s.skill_id IS UNIQUE",
            "CREATE CONSTRAINT dept_id IF NOT EXISTS FOR (o:OrgUnit) REQUIRE o.dept_id IS UNIQUE",
            "CREATE CONSTRAINT project_id IF NOT EXISTS FOR (p:Project) REQUIRE p.project_id IS UNIQUE",
            "CREATE CONSTRAINT role_name IF NOT EXISTS FOR (r:JobRole) REQUIRE r.name IS UNIQUE",
            "CREATE CONSTRAINT domain_name IF NOT EXISTS FOR (d:Domain) REQUIRE d.name IS UNIQUE",
            "CREATE CONSTRAINT course_id IF NOT EXISTS FOR (c:Course) REQUIRE c.course_id IS UNIQUE",
        ]

        indexes = [
            # Indexes for search performance
            "CREATE INDEX emp_name IF NOT EXISTS FOR (e:Employee) ON (e.name)",
            "CREATE INDEX skill_name IF NOT EXISTS FOR (s:Skill) ON (s.skill_name)",
            "CREATE INDEX skill_synonyms IF NOT EXISTS FOR (s:Skill) ON (s.synonyms)",
        ]

        with self.session() as session:
            for constraint in constraints:
                try:
                    session.run(constraint)
                except Exception as e:
                    if "already exists" not in str(e).lower():
                        raise

            for index in indexes:
                try:
                    session.run(index)
                except Exception as e:
                    if "already exists" not in str(e).lower():
                        raise

    def clear_all(self):
        """Clear all nodes and relationships (for testing/reset)."""
        with self.session() as session:
            session.run("MATCH (n) DETACH DELETE n")

    def execute_query(self, query: str, parameters: dict = None):
        """Execute a Cypher query and return results."""
        with self.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]

    def execute_write(self, query: str, parameters: dict = None):
        """Execute a write query."""
        with self.session() as session:
            session.run(query, parameters or {})


# Singleton instance
graph_db = GraphDB()
