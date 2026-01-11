"""Matching Engine with confidence-based scoring and explainability.

Based on matching_rules.yaml:
- Step 1: Filtering (MUST conditions)
- Step 2: Weighted scoring with confidence, recency, skill level
- Step 3: Explainability - "why this person" for each candidate

Scoring formula:
  score = Σ (skill_level/required_level) × confidence × recency_factor × skill_weight + availability_bonus
"""
from datetime import date, datetime
from dataclasses import dataclass, field
from typing import Optional
from app.graph_db import graph_db
from config import Config


@dataclass
class SkillRequirement:
    name: str
    min_level: int = 1
    weight: float = 1.0


@dataclass
class SearchRequest:
    roles: list[str] = field(default_factory=list)
    skills: list[SkillRequirement] = field(default_factory=list)
    domain: Optional[str] = None
    availability: int = 0  # Minimum required allocation percent


@dataclass
class SkillEvidence:
    """Evidence for a matched skill."""
    skill_name: str
    level: int
    required_level: int
    source: str
    confidence: float
    last_verified: str
    recency_factor: float
    contribution: float  # Contribution to final score


@dataclass
class MatchResult:
    """Detailed match result with explainability."""
    emp_id: str
    name: str
    score: float
    skill_evidences: list[SkillEvidence]
    role_match: Optional[str]
    domain_match: Optional[str]
    availability_percent: int
    why: list[str]  # Human-readable explanations


class MatchingEngine:
    """Ontology-based talent matching with explainability."""

    def __init__(self):
        self.confidence_weights = Config.CONFIDENCE_WEIGHTS
        self.recency_factors = Config.RECENCY_FACTORS

    def search(self, request: SearchRequest) -> list[MatchResult]:
        """Execute semantic talent search."""
        candidates = self._find_candidates(request)
        filtered = self._apply_filters(candidates, request)
        scored = self._score_and_explain(filtered, request)
        scored.sort(key=lambda x: x.score, reverse=True)
        return scored

    def _find_candidates(self, request: SearchRequest) -> list[dict]:
        """Find candidates with semantic skill matching."""
        # Get all employees with their data
        query = """
        MATCH (e:Employee)
        OPTIONAL MATCH (e)-[:HAS_AVAILABILITY]->(a:Availability)
        WITH e, a
        OPTIONAL MATCH (e)-[:PLAYS_ROLE]->(r:JobRole)
        WITH e, a, collect(DISTINCT r.name) as roles
        OPTIONAL MATCH (e)-[:WORKED_ON]->(p:Project)-[:IN_DOMAIN]->(d:Domain)
        WITH e, a, roles, collect(DISTINCT d.name) as domains
        RETURN e.emp_id as emp_id,
               e.name as name,
               e.job_level as job_level,
               a.allocation_percent as availability_percent,
               a.status as availability_status,
               roles,
               domains
        """
        employees = graph_db.execute_query(query)

        # Get skills for each employee
        candidates = []
        for emp in employees:
            emp_id = emp.get("emp_id")
            if not emp_id:
                continue

            # Get employee's skills with relationship properties
            skill_query = """
            MATCH (e:Employee {emp_id: $emp_id})-[hs:HAS_SKILL]->(s:Skill)
            RETURN s.skill_id as skill_id,
                   s.skill_name as skill_name,
                   s.synonyms as synonyms,
                   hs.level as level,
                   hs.confidence as confidence,
                   hs.source as source,
                   hs.last_verified_dt as last_verified_dt
            """
            skills = graph_db.execute_query(skill_query, {"emp_id": emp_id})

            candidates.append({
                "emp_id": emp_id,
                "name": emp.get("name", ""),
                "job_level": emp.get("job_level", ""),
                "availability_percent": emp.get("availability_percent") or 0,
                "availability_status": emp.get("availability_status", ""),
                "roles": emp.get("roles", []),
                "domains": emp.get("domains", []),
                "skills": skills,
            })

        # Filter by skill requirements if specified
        if request.skills:
            skill_names = [s.name.lower() for s in request.skills]
            filtered_candidates = []
            for candidate in candidates:
                has_match = False
                for skill in candidate["skills"]:
                    skill_name = (skill.get("skill_name") or "").lower()
                    synonyms = (skill.get("synonyms") or "").lower()
                    for req_name in skill_names:
                        if req_name in skill_name or req_name in synonyms:
                            has_match = True
                            break
                    if has_match:
                        break
                if has_match:
                    filtered_candidates.append(candidate)
            return filtered_candidates

        return candidates

    def _apply_filters(self, candidates: list[dict], request: SearchRequest) -> list[dict]:
        """Apply MUST filters: role, availability."""
        filtered = []
        for candidate in candidates:
            # Role filter
            if request.roles:
                candidate_roles = candidate.get("roles", [])
                # Filter out None values
                candidate_roles = [r for r in candidate_roles if r]
                if not any(r in candidate_roles for r in request.roles):
                    continue

            # Availability filter
            if request.availability > 0:
                avail_percent = candidate.get("availability_percent") or 0
                if avail_percent < request.availability:
                    continue

            filtered.append(candidate)
        return filtered

    def _score_and_explain(
        self, candidates: list[dict], request: SearchRequest
    ) -> list[MatchResult]:
        """Calculate scores and generate explanations."""
        results = []

        for candidate in candidates:
            skill_evidences = []
            total_score = 0.0
            why = []

            # Score each required skill
            for req_skill in request.skills:
                evidence = self._match_skill(candidate["skills"], req_skill)
                if evidence:
                    skill_evidences.append(evidence)
                    total_score += evidence.contribution
                    why.append(self._format_skill_evidence(evidence))

            # Availability bonus
            avail_percent = candidate.get("availability_percent") or 0
            if avail_percent > request.availability:
                bonus = (avail_percent - request.availability) / 100 * 0.1
                total_score += bonus
            why.append(f"가용률 {avail_percent}%")

            # Role match info
            role_match = None
            if request.roles:
                candidate_roles = [r for r in candidate.get("roles", []) if r]
                matched_roles = [r for r in candidate_roles if r in request.roles]
                if matched_roles:
                    role_match = matched_roles[0]
                    why.insert(0, f"역할: {role_match}")

            # Domain match info
            domain_match = None
            if request.domain:
                domains = [d for d in candidate.get("domains", []) if d]
                if request.domain in domains:
                    domain_match = request.domain
                    why.append(f"도메인 경험: {domain_match}")

            # Normalize score
            if request.skills:
                max_possible = sum(s.weight for s in request.skills) + 0.5
                normalized_score = min(total_score / max_possible, 1.0)
            else:
                normalized_score = 0.5

            results.append(MatchResult(
                emp_id=candidate["emp_id"],
                name=candidate["name"],
                score=round(normalized_score, 2),
                skill_evidences=skill_evidences,
                role_match=role_match,
                domain_match=domain_match,
                availability_percent=avail_percent,
                why=why,
            ))

        return results

    def _match_skill(
        self, skills_data: list[dict], requirement: SkillRequirement
    ) -> Optional[SkillEvidence]:
        """Find best matching skill for a requirement."""
        best_match = None
        best_contribution = -1

        for skill in skills_data:
            skill_name = skill.get("skill_name") or ""
            synonyms = skill.get("synonyms") or ""

            if not self._skill_matches(skill_name, synonyms, requirement.name):
                continue

            level = skill.get("level") or 0
            source = skill.get("source") or "self"
            confidence = skill.get("confidence") or 0.5
            last_verified = skill.get("last_verified_dt") or ""

            # Source-based confidence weight
            source_weight = self.confidence_weights.get(source, 0.4)
            effective_confidence = confidence * source_weight

            # Recency factor
            recency = self._calculate_recency(last_verified)

            # Level ratio
            level_ratio = min(level / requirement.min_level, 1.0) if requirement.min_level > 0 else 1.0

            # Final contribution
            contribution = level_ratio * effective_confidence * recency * requirement.weight

            if contribution > best_contribution:
                best_contribution = contribution
                best_match = SkillEvidence(
                    skill_name=skill_name,
                    level=level,
                    required_level=requirement.min_level,
                    source=source,
                    confidence=confidence,
                    last_verified=last_verified,
                    recency_factor=recency,
                    contribution=round(contribution, 3),
                )

        return best_match

    def _skill_matches(self, skill_name: str, synonyms: str, target: str) -> bool:
        """Check if skill matches target (by name or synonym)."""
        target_lower = target.lower()
        if skill_name.lower() == target_lower:
            return True
        if target_lower in skill_name.lower():
            return True
        if synonyms:
            synonym_list = [s.strip().lower() for s in synonyms.split(",")]
            if target_lower in synonym_list:
                return True
        return False

    def _calculate_recency(self, last_verified: str) -> float:
        """Calculate recency factor based on last verification date."""
        if not last_verified:
            return self.recency_factors[None]

        try:
            verified_date = datetime.strptime(str(last_verified), "%Y-%m-%d").date()
            months_ago = (date.today() - verified_date).days / 30

            for months_threshold, factor in sorted(
                [(k, v) for k, v in self.recency_factors.items() if k is not None]
            ):
                if months_ago < months_threshold:
                    return factor

            return self.recency_factors[None]
        except (ValueError, TypeError):
            return self.recency_factors[None]

    def _format_skill_evidence(self, evidence: SkillEvidence) -> str:
        """Format skill evidence as human-readable explanation."""
        source_labels = {
            "project": "프로젝트",
            "manager": "관리자 평가",
            "test": "테스트",
            "course": "교육",
            "self": "자기신고",
        }
        source_label = source_labels.get(evidence.source, evidence.source)

        recency_label = ""
        if evidence.recency_factor >= 1.0:
            recency_label = "최근"
        elif evidence.recency_factor >= 0.9:
            recency_label = "6개월 내"
        elif evidence.recency_factor >= 0.75:
            recency_label = "1년 내"

        return (
            f"{evidence.skill_name} Lv.{evidence.level} "
            f"({source_label}, {recency_label}, "
            f"신뢰도 {evidence.confidence:.0%})"
        )


# Singleton instance
matching_engine = MatchingEngine()
