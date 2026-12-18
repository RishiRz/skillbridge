from typing import Any, Dict, List
from app.ai_engine.nlp_extractor import nlp_extractor
from app.ai_engine.skill_catalog import canonicalize_skill, get_resources_for_skill


def compute_job_match(
    user_skill_names: List[str],
    job_doc: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Compute weighted skill match score with transparent base formula + semantic bonus.
    Base Formula: (Matched Required Weight / Total Required Weight) * 100
    """
    user_lower = {s.strip().lower(): s.strip() for s in user_skill_names if s.strip()}
    user_canonical = set()
    for s in user_skill_names:
        entry = canonicalize_skill(s)
        user_canonical.add(entry["name"].lower() if entry else s.strip().lower())

    requirements = job_doc.get("required_skills", [])
    if not requirements:
        return {
            "match_score": 0.0,
            "base_score": 0.0,
            "semantic_bonus": 0.0,
            "matched_skills": [],
            "semantic_matched_skills": [],
            "missing_skills": [],
            "explanation": "This job posting has no structured required skills configured.",
            "scoring_mode": "no_requirements",
            "details": [],
        }

    total_weight = sum(float(req.get("weight", 1.0)) for req in requirements) or 1.0
    matched_weight = 0.0
    semantic_weight = 0.0
    matched_skills: List[str] = []
    semantic_matched_skills: List[str] = []
    missing_skills: List[str] = []
    details: List[Dict[str, Any]] = []
    used_transformer = False

    for req in requirements:
        req_name = str(req["name"])
        weight = float(req.get("weight", 1.0))
        required_flag = bool(req.get("required", True))
        req_entry = canonicalize_skill(req_name)
        req_canon = req_entry["name"].lower() if req_entry else req_name.lower()

        if req_canon in user_canonical or req_name.lower() in user_lower:
            matched_weight += weight
            matched_skills.append(req_name)
            details.append({
                "skill": req_name,
                "status": "matched",
                "weight": weight,
                "similarity": 1.0,
                "required": required_flag,
            })
            continue

        # Check semantic similarity (Transformer embedding if loaded, else curated relatedness)
        best_sim = 0.0
        if user_skill_names:
            for user_skill in user_skill_names[:20]:
                emb_sim = nlp_extractor.compute_cosine_similarity(req_name, user_skill)
                if emb_sim is not None:
                    used_transformer = True
                    best_sim = max(best_sim, emb_sim)

            if not used_transformer and req_entry:
                related_lower = {r.lower() for r in req_entry["related"]}
                if related_lower.intersection(user_canonical):
                    best_sim = 0.62

        if best_sim >= 0.58:
            semantic_weight += weight * (best_sim * 0.5)
            semantic_matched_skills.append(req_name)
            details.append({
                "skill": req_name,
                "status": "semantic_match",
                "weight": weight,
                "similarity": round(best_sim, 2),
                "required": required_flag,
            })
        else:
            missing_skills.append(req_name)
            details.append({
                "skill": req_name,
                "status": "missing",
                "weight": weight,
                "similarity": round(best_sim, 2),
                "required": required_flag,
            })

    base_score = round((matched_weight / total_weight) * 100.0, 1)
    semantic_bonus = round((semantic_weight / total_weight) * 100.0, 1)
    match_score = round(min(100.0, base_score + semantic_bonus), 1)
    scoring_mode = "transformer_embeddings_plus_weights" if used_transformer else "weighted_rule_plus_relatedness"

    if not user_skill_names:
        explanation = "No user skills found yet. Upload a resume or add skills to compute your match."
    elif not missing_skills:
        explanation = f"Strong alignment! You directly match all {len(matched_skills)} required skills for {job_doc.get('title')}."
    else:
        explanation = (
            f"Matched {len(matched_skills)}/{len(requirements)} skills directly "
            f"(base score {base_score}%). "
            + (f"Found {len(semantic_matched_skills)} transferable/related skill(s) (+{semantic_bonus}%). " if semantic_matched_skills else "")
            + f"Closing gaps in {', '.join(missing_skills[:3])} will boost readiness significantly."
        )

    return {
        "match_score": match_score,
        "base_score": base_score,
        "semantic_bonus": semantic_bonus,
        "matched_skills": matched_skills,
        "semantic_matched_skills": semantic_matched_skills,
        "missing_skills": missing_skills,
        "explanation": explanation,
        "scoring_mode": scoring_mode,
        "details": details,
    }


def build_skill_gap_analysis(
    user_skills: List[Dict[str, Any]],
    job_doc: Dict[str, Any],
) -> Dict[str, Any]:
    """Build prioritized skill gaps and category radar chart metrics against a target job."""
    proficiency_map = {
        (canonicalize_skill(s["skill_name"])["name"].lower() if canonicalize_skill(s["skill_name"]) else s["skill_name"].lower()): int(s.get("proficiency", 3))
        for s in user_skills
    }
    user_skill_names = [s["skill_name"] for s in user_skills]
    match_result = compute_job_match(user_skill_names, job_doc)

    prioritized_gaps: List[Dict[str, Any]] = []
    category_totals: Dict[str, Dict[str, float]] = {}

    for req in job_doc.get("required_skills", []):
        req_name = str(req["name"])
        weight = float(req.get("weight", 1.0))
        entry = canonicalize_skill(req_name)
        category = entry["category"] if entry else "General"
        canon_key = entry["name"].lower() if entry else req_name.lower()

        current_lvl = proficiency_map.get(canon_key, 0)
        target_lvl = 4 if weight >= 1.4 else 3

        cat_bucket = category_totals.setdefault(category, {"current": 0.0, "required": 0.0})
        cat_bucket["current"] += min(current_lvl, target_lvl)
        cat_bucket["required"] += target_lvl

        if current_lvl == 0:
            priority = "High" if weight >= 1.4 or req.get("required", True) else "Medium"
            prioritized_gaps.append({
                "skill": req_name,
                "category": category,
                "priority": priority,
                "importance_weight": weight,
                "current_level": 0,
                "target_level": target_lvl,
                "resources": get_resources_for_skill(req_name),
            })
        elif current_lvl < target_lvl:
            prioritized_gaps.append({
                "skill": req_name,
                "category": category,
                "priority": "Low",
                "importance_weight": weight,
                "current_level": current_lvl,
                "target_level": target_lvl,
                "resources": get_resources_for_skill(req_name),
            })

    priority_rank = {"High": 0, "Medium": 1, "Low": 2}
    prioritized_gaps.sort(key=lambda g: (priority_rank[g["priority"]], -g["importance_weight"], g["skill"]))

    category_metrics = []
    for category, scores in category_totals.items():
        req_total = scores["required"] or 1.0
        category_metrics.append({
            "category": category,
            "current_score": round((scores["current"] / req_total) * 100.0, 1),
            "required_score": 100.0,
        })

    return {
        "target_job_id": str(job_doc["_id"]),
        "target_job_title": job_doc["title"],
        "overall_readiness": match_result["match_score"],
        "matched_count": len(match_result["matched_skills"]),
        "missing_count": len(match_result["missing_skills"]),
        "prioritized_gaps": prioritized_gaps,
        "category_metrics": category_metrics,
        "recommendations_summary": match_result["explanation"],
    }


def generate_roadmap_tasks(
    prioritized_gaps: List[Dict[str, Any]],
    weekly_hours: int,
    duration_weeks: int,
    target_job_title: str,
) -> List[Dict[str, Any]]:
    """Convert prioritized skill gaps into structured phased weekly learning tasks."""
    tasks: List[Dict[str, Any]] = []
    gaps_to_plan = prioritized_gaps[: max(4, min(12, duration_weeks * 2))]

    if not gaps_to_plan:
        # User already meets core skills -> generate portfolio & interview mastery tasks
        gaps_to_plan = [
            {
                "skill": "System Design",
                "priority": "Medium",
                "resources": get_resources_for_skill("System Design"),
            },
            {
                "skill": "Automated Testing",
                "priority": "Medium",
                "resources": get_resources_for_skill("Automated Testing"),
            },
        ]

    total = len(gaps_to_plan)
    for idx, gap in enumerate(gaps_to_plan):
        skill = gap["skill"]
        priority = gap.get("priority", "Medium")
        resources = gap.get("resources") or get_resources_for_skill(skill)
        primary_res = resources[0]
        week = min(duration_weeks, (idx * duration_weeks) // max(1, total) + 1)

        if week <= max(1, duration_weeks // 3):
            phase = "Phase 1: Core Foundations"
        elif week <= max(2, (duration_weeks * 2) // 3):
            phase = "Phase 2: Applied Project Building"
        else:
            phase = "Phase 3: Interview & Production Readiness"

        est_hours = max(3, min(weekly_hours, 6 if priority == "High" else 4))
        tasks.append({
            "phase": phase,
            "week": week,
            "order": idx + 1,
            "skill": skill,
            "title": f"Master {skill} fundamentals & build a mini-module",
            "description": (
                f"Study core {skill} concepts using {primary_res['provider']}, "
                f"then apply {skill} inside a portfolio task tailored for {target_job_title}."
            ),
            "estimated_hours": est_hours,
            "priority": priority,
            "completed": False,
            "resource_title": primary_res["title"],
            "resource_url": primary_res["url"],
            "completed_at": None,
        })

    return tasks
