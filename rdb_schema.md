# Minimal RDB Schema for PoC

## employee
(emp_id, name, dept_id, job_level, location, employment_type)

## dept
(dept_id, dept_name, parent_dept_id)

## skill_dictionary
(skill_id, skill_name, parent_skill_id, synonyms)

## skill_profile
(emp_id, skill_id, level, source, confidence, last_verified_dt)

## project
(project_id, project_name, project_type, domain, start_dt, end_dt)

## project_assignment
(emp_id, project_id, role, start_dt, end_dt, allocation_percent)

## availability
(emp_id, status, available_from, allocation_percent)
