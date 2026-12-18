import re
from typing import Any, Dict, List, Tuple
from app.config import get_settings
from app.ai_engine.skill_catalog import SKILL_CATALOG, SKILL_BY_LOWER


class NLPExtractor:
    """Hybrid skill extractor using spaCy + Sentence Transformers with honest rule-based fallback."""

    def __init__(self) -> None:
        self._spacy_checked = False
        self._nlp = None
        self._st_checked = False
        self._embedder = None

    def _load_spacy(self) -> Any:
        if self._spacy_checked:
            return self._nlp
        self._spacy_checked = True
        settings = get_settings()
        if not settings.ENABLE_SPACY:
            return None
        try:
            import spacy  # type: ignore
            self._nlp = spacy.load(settings.SPACY_MODEL)
        except Exception:
            self._nlp = None
        return self._nlp

    def _load_embedder(self) -> Any:
        if self._st_checked:
            return self._embedder
        self._st_checked = True
        settings = get_settings()
        if not settings.ENABLE_SENTENCE_TRANSFORMERS:
            return None
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore
            self._embedder = SentenceTransformer(settings.EMBEDDING_MODEL)
        except Exception:
            self._embedder = None
        return self._embedder

    def get_capabilities(self) -> Dict[str, bool | str]:
        nlp = self._load_spacy()
        embedder = self._load_embedder()
        mode = "rule_based_nlp"
        if nlp is not None and embedder is not None:
            mode = "spacy_plus_sentence_transformers"
        elif nlp is not None:
            mode = "spacy_plus_rule_based"
        elif embedder is not None:
            mode = "sentence_transformers_plus_rule_based"
        return {
            "spacy_available": nlp is not None,
            "sentence_transformers_available": embedder is not None,
            "rule_based_fallback": True,
            "active_mode": mode,
        }

    def compute_cosine_similarity(self, text_a: str, text_b: str) -> float | None:
        embedder = self._load_embedder()
        if embedder is None:
            return None
        try:
            vectors = embedder.encode([text_a, text_b], normalize_embeddings=True)
            score = float((vectors[0] * vectors[1]).sum())
            return max(0.0, min(1.0, score))
        except Exception:
            return None

    def extract_skills(self, text: str) -> Tuple[List[Dict[str, object]], Dict[str, bool | str]]:
        """Extract canonical technical & soft skills with confidence and extraction source."""
        found: Dict[str, Dict[str, object]] = {}
        lowered = text.lower()

        # 1. Curated rule-based boundary matching
        for entry in SKILL_CATALOG:
            terms = [entry["name"], *entry["aliases"]]
            hit_count = 0
            for term in terms:
                escaped = re.escape(term.lower())
                # Handle C++ / HTML/CSS / CI/CD cleanly without breaking word boundaries
                pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
                matches = re.findall(pattern, lowered)
                hit_count += len(matches)

            if hit_count > 0:
                confidence = min(0.98, 0.72 + (hit_count * 0.06))
                found[entry["name"]] = {
                    "name": entry["name"],
                    "category": entry["category"],
                    "skill_type": entry["skill_type"],
                    "confidence": round(confidence, 2),
                    "source": "dictionary",
                }

        # 2. Optional spaCy noun-chunk enrichment if model is installed
        nlp = self._load_spacy()
        if nlp is not None:
            doc = nlp(text[:25000])
            candidates = {chunk.text.strip().lower() for chunk in doc.noun_chunks}
            candidates.update({ent.text.strip().lower() for ent in doc.ents})
            for candidate in candidates:
                entry = SKILL_BY_LOWER.get(candidate)
                if entry and entry["name"] not in found:
                    found[entry["name"]] = {
                        "name": entry["name"],
                        "category": entry["category"],
                        "skill_type": entry["skill_type"],
                        "confidence": 0.78,
                        "source": "spacy_nlp",
                    }

        ordered = sorted(found.values(), key=lambda item: (-float(item["confidence"]), str(item["name"])))
        return ordered, self.get_capabilities()


nlp_extractor = NLPExtractor()
