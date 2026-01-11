# HR Ontology v0.1

## Classes
- Employee
- OrgUnit
- JobRole
- Skill
- Project
- Domain
- Course
- Availability
- Requirement

## Relationships
- Employee BELONGS_TO OrgUnit
- Employee PLAYS_ROLE JobRole
- Employee HAS_SKILL Skill
- Employee WORKED_ON Project
- Project IN_DOMAIN Domain
- Employee COMPLETED Course
- Employee HAS_AVAILABILITY Availability
- Requirement REQUIRES_SKILL Skill
- Requirement REQUIRES_ROLE JobRole

## HAS_SKILL Properties
- level (1~5)
- confidence (0~1)
- source (self, project, course, test, manager)
- last_updated (date)
