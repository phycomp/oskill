"""Provenance / license helpers (design §5.8).

Only procedural origin is produced in this phase. CC0 and AI fields have
strict required-key checks so a future builder cannot silently downgrade.
"""

AI_FORBIDDEN_CATEGORIES = {
    "foundation",
    "floor",
    "wall",
    "roof",
    "stair",
    "road",
    "fence",
    "terrain",
    "curb",
}


def procedural(author_tool="bpy"):
    """Return a provenance block for a self-owned procedural module.

    AI is explicitly disabled; no source_url / sha256_source is fabricated.
    """
    return {
        "origin": "procedural",
        "author_tool": author_tool,
        "source_url": None,
        "license": "self-owned (repo author)",
        "license_file": None,
        "download_date": None,
        "sha256_source": None,
        "ai": {
            "enabled": False,
            "provider": None,
            "model": None,
            "prompt_id": None,
            "cost_estimate": None,
        },
    }


def validate(provenance, category=None):
    """Validate a provenance block. Return list of error strings (empty = OK)."""
    errors = []
    if not isinstance(provenance, dict):
        return ["provenance is not an object"]
    origin = provenance.get("origin")
    if origin == "procedural":
        if provenance.get("license") != "self-owned (repo author)":
            errors.append("procedural license must be self-owned (repo author)")
        if provenance.get("source_url") is not None:
            errors.append("procedural must not set source_url")
        ai = provenance.get("ai") or {}
        if ai.get("enabled") not in (False, None):
            errors.append("procedural provenance requires ai.enabled=false")
    elif origin == "cc0":
        for key in ("source_url", "download_date", "sha256_source", "license_file"):
            if not provenance.get(key):
                errors.append(f"cc0 requires {key}")
        if provenance.get("license") != "CC0-1.0":
            errors.append("cc0 license must be CC0-1.0")
    elif origin == "ai_generated":
        ai = provenance.get("ai") or {}
        for key in ("provider", "model", "cost_estimate"):
            if not ai.get(key):
                errors.append(f"ai_generated requires ai.{key}")
        if ai.get("enabled") is not True:
            errors.append("ai_generated requires ai.enabled=true")
        if not provenance.get("source_url"):
            errors.append("ai_generated requires source_url (generation record)")
        if not provenance.get("license"):
            errors.append("ai_generated requires license (per provider terms)")
        if category in AI_FORBIDDEN_CATEGORIES:
            errors.append(f"ai_generated forbidden for structural category {category}")
    else:
        errors.append(f"unknown provenance origin: {origin}")
    return errors
