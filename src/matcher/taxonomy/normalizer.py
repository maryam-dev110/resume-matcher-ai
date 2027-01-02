import json
import os
import re

DEFAULT_TAXONOMY_PATH = os.path.join("data", "taxonomy.json")

def load_taxonomy(path: str = DEFAULT_TAXONOMY_PATH) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def extract_skills(text: str, taxonomy: dict = None) -> dict:
    if not text or not text.strip():
        return {"canonical_skills": [], "matched_aliases": []}

    if taxonomy is None:
        taxonomy = load_taxonomy()

    canonical_found = set()
    aliases_found = set()

    for canonical, aliases in taxonomy.items():
        for alias in aliases:
            escaped = re.escape(alias)
            pattern = rf"(?<![A-Za-z0-9_+#.]){escaped}(?![A-Za-z0-9_+#.])"
            matches = re.findall(pattern, text, flags=re.IGNORECASE)
            if matches:
                canonical_found.add(canonical)
                for m in matches:
                    aliases_found.add(m.lower())

    return {
        "canonical_skills": sorted(canonical_found),
        "matched_aliases": sorted(aliases_found)
    }
