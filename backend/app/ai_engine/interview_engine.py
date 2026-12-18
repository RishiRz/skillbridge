import re
import uuid
from typing import Any, Dict, List


QUESTION_BANK: Dict[str, List[Dict[str, Any]]] = {
    "Full-Stack Software Engineer": [
        {
            "topic": "REST API & Security",
            "question": "How do you design stateless authentication using JWTs in a Next.js + FastAPI architecture, and what security pitfalls should you avoid?",
            "expected_keywords": ["jwt", "stateless", "expiration", "bcrypt", "cors", "https", "secret", "authorization"],
            "rubric_criteria": ["Explains token flow & signing", "Mentions password hashing & expiry", "Addresses storage/CORS/security"],
        },
        {
            "topic": "React & Performance",
            "question": "When a dashboard renders heavy charts and frequent API updates, how do you structure state, data fetching, and rendering to keep the UI responsive?",
            "expected_keywords": ["memo", "loading", "skeleton", "debounce", "state", "server", "cache", "re-render"],
            "rubric_criteria": ["Identifies re-render bottlenecks", "Describes loading/error UX", "Suggests concrete React optimization"],
        },
        {
            "topic": "Database Modeling",
            "question": "In MongoDB, when would you embed sub-documents vs reference separate collections by ObjectId? Give an example from an analytics app.",
            "expected_keywords": ["embed", "reference", "objectid", "index", "query", "growth", "one-to-many", "schema"],
            "rubric_criteria": ["Contrasts embedding vs referencing", "Discusses indexes & query patterns", "Provides concrete example"],
        },
        {
            "topic": "Debugging & Collaboration",
            "question": "Tell me about a challenging full-stack bug you diagnosed. How did you isolate the root cause across frontend, API, and database?",
            "expected_keywords": ["logs", "network", "reproduce", "root cause", "test", "fix", "impact"],
            "rubric_criteria": ["Uses structured troubleshooting", "Shows cross-layer isolation", "Mentions verification/testing"],
        },
    ],
    "Backend Engineer": [
        {
            "topic": "Async Concurrency",
            "question": "Why does FastAPI perform well for I/O-bound workloads, and what happens if you accidentally run blocking synchronous database calls inside async endpoints?",
            "expected_keywords": ["event loop", "async", "await", "blocking", "concurrency", "thread", "throughput"],
            "rubric_criteria": ["Explains asyncio event loop", "Identifies blocking impact", "Recommends async drivers like PyMongo Async"],
        },
        {
            "topic": "API Reliability",
            "question": "How do you validate user inputs, handle errors cleanly, and enforce authorization on user-owned resources in a REST API?",
            "expected_keywords": ["pydantic", "status code", "401", "403", "422", "ownership", "validation"],
            "rubric_criteria": ["Mentions schema validation", "Distinguishes 401 vs 403", "Explains resource ownership checks"],
        },
        {
            "topic": "Indexing & Scaling",
            "question": "How do database indexes improve read performance, and what trade-offs do they introduce on write-heavy collections?",
            "expected_keywords": ["b-tree", "scan", "write", "overhead", "compound", "unique", "latency"],
            "rubric_criteria": ["Explains query scan reduction", "Notes write/storage trade-off", "Mentions compound or unique indexes"],
        },
    ],
    "AI / ML Engineer": [
        {
            "topic": "NLP & Fallbacks",
            "question": "In a production skill extraction pipeline, why combine rule-based dictionaries with spaCy or Sentence Transformers rather than relying on a single black-box model?",
            "expected_keywords": ["precision", "fallback", "explainability", "latency", "embedding", "recall", "hybrid"],
            "rubric_criteria": ["Explains explainability & determinism", "Discusses graceful fallback", "Addresses semantic recall"],
        },
        {
            "topic": "Similarity & Ranking",
            "question": "How do cosine similarity and normalized embeddings help match candidate skills with job descriptions when wording differs?",
            "expected_keywords": ["cosine", "vector", "embedding", "semantic", "threshold", "normalize", "similarity"],
            "rubric_criteria": ["Defines vector cosine similarity", "Explains synonym/phrasing handling", "Mentions thresholding/calibration"],
        },
        {
            "topic": "Evaluation Metrics",
            "question": "How would you evaluate whether your resume skill extractor is improving without overfitting to a small sample of resumes?",
            "expected_keywords": ["precision", "recall", "f1", "validation", "ground truth", "test set", "bias"],
            "rubric_criteria": ["Uses Precision/Recall/F1", "Mentions labeled validation set", "Addresses generalization"],
        },
    ],
    "Frontend Engineer": [
        {
            "topic": "Accessibility & Design Systems",
            "question": "How do you build reusable UI components in React and Tailwind CSS that remain accessible via keyboard and screen readers?",
            "expected_keywords": ["aria", "semantic", "keyboard", "focus", "contrast", "label", "button"],
            "rubric_criteria": ["Mentions semantic HTML", "Addresses keyboard focus & ARIA", "Considers contrast/states"],
        },
        {
            "topic": "Next.js Architecture",
            "question": "How do you decide between Server Components and Client Components in the Next.js App Router?",
            "expected_keywords": ["use client", "bundle", "interactivity", "hooks", "server", "ssr", "fetch"],
            "rubric_criteria": ["Explains client interactivity hooks", "Mentions bundle size benefits", "Gives clear boundary example"],
        },
        {
            "topic": "UX States",
            "question": "Why are skeleton loaders, empty states, and inline validation important in SaaS dashboards?",
            "expected_keywords": ["perceived performance", "onboarding", "error", "layout shift", "feedback", "empty"],
            "rubric_criteria": ["Explains perceived speed", "Covers onboarding empty states", "Addresses clear error recovery"],
        },
    ],
}


def generate_interview_questions(role: str, difficulty: str, count: int) -> List[Dict[str, Any]]:
    """Select role-relevant interview questions with explicit rubric criteria."""
    matched_bank = QUESTION_BANK.get("Full-Stack Software Engineer", [])
    lower_role = role.lower()
    for key, items in QUESTION_BANK.items():
        if key.lower() in lower_role or any(tok in lower_role for tok in key.lower().split()):
            matched_bank = items
            break

    selected = matched_bank[:count]
    output: List[Dict[str, Any]] = []
    for idx, q in enumerate(selected):
        prompt_prefix = ""
        if difficulty == "Advanced":
            prompt_prefix = "[Deep Dive] "
        elif difficulty == "Beginner":
            prompt_prefix = "[Foundational] "
        output.append({
            "question_id": f"q_{idx + 1}_{uuid.uuid4().hex[:6]}",
            "topic": q["topic"],
            "question": f"{prompt_prefix}{q['question']}",
            "expected_keywords": q["expected_keywords"],
            "rubric_criteria": q["rubric_criteria"],
        })
    return output


def evaluate_interview_answers(
    questions: List[Dict[str, Any]],
    answers: List[Dict[str, str]],
) -> Dict[str, Any]:
    """
    Evaluate written interview responses using transparent objective checks
    plus structured rubric feedback.
    """
    answer_map = {a["question_id"]: a["answer"] for a in answers}
    results: List[Dict[str, Any]] = []
    total_score = 0.0

    for q in questions:
        qid = q["question_id"]
        raw_ans = answer_map.get(qid, "").strip()
        lower_ans = raw_ans.lower()
        words = re.findall(r"\b\w+\b", raw_ans)
        word_count = len(words)

        expected = q.get("expected_keywords", [])
        matched_concepts = [kw for kw in expected if kw.lower() in lower_ans]
        missing_concepts = [kw for kw in expected if kw.lower() not in lower_ans]

        keyword_ratio = (len(matched_concepts) / max(1, len(expected)))
        depth_score = min(1.0, word_count / 55.0)
        has_example = bool(re.search(r"\b(for example|e\.g\.|instance|such as|because|therefore)\b", lower_ans))

        rubric_score = round(
            min(100.0, (keyword_ratio * 60.0) + (depth_score * 30.0) + (10.0 if has_example else 0.0)),
            1,
        )
        total_score += rubric_score

        feedback_parts: List[str] = []
        if matched_concepts:
            feedback_parts.append(f"Good coverage of key concepts: {', '.join(matched_concepts[:4])}.")
        else:
            feedback_parts.append("Your answer missed core technical terminology expected by the rubric.")

        if word_count < 25:
            feedback_parts.append("Expand your explanation with architectural reasoning and trade-offs.")
        if not has_example:
            feedback_parts.append("Include a concrete example or 'why/because' trade-off to strengthen impact.")
        if missing_concepts:
            feedback_parts.append(f"Consider addressing: {', '.join(missing_concepts[:3])}.")

        results.append({
            "question_id": qid,
            "question": q["question"],
            "topic": q["topic"],
            "answer": raw_ans,
            "rubric_score": rubric_score,
            "objective_metrics": {
                "word_count": word_count,
                "keyword_coverage_percent": round(keyword_ratio * 100.0, 1),
                "has_structured_reasoning": has_example,
            },
            "ai_feedback": " ".join(feedback_parts),
            "matched_concepts": matched_concepts,
            "missing_concepts": missing_concepts,
        })

    overall_score = round(total_score / max(1, len(results)), 1)
    summary_feedback = (
        f"Evaluated {len(results)} response(s) via deterministic rubric scoring "
        f"(concept coverage + explanation depth + concrete reasoning). Average score: {overall_score}%."
    )

    return {
        "overall_score": overall_score,
        "evaluation_mode": "configurable_rubric_evaluator",
        "results": results,
        "summary_feedback": summary_feedback,
    }
