"""Pseudonymous participant IDs for the Mish repository.

Recruitment-platform IDs (Prolific IDs in the Foucault datasets, worker codes in Seow & Gillan 2020) are replaced by
h + the first 16 hex digits of SHA-256("mish-v1|" + ID). Any "sub-" prefix is kept. Lab-assigned study codes
(Nassar SP_..., ADL_B_..., Loosen numbers, Bruckner sub-N) are already pseudonymous and are left as they are.
The hash is deterministic, so anyone holding the original public data can map their own reruns onto these IDs.
"""
import hashlib, re

PLATFORM = re.compile(r"^(sub-)?([0-9a-f]{24}|[0-9A-Z]{29})$")
QUOTED = re.compile(r'"((?:sub-)?(?:[0-9a-f]{24}|[0-9A-Z]{29}))"')


def tok(core):
    return "h" + hashlib.sha256(("mish-v1|" + core).encode()).hexdigest()[:16]


def pseudo(s):
    """Pseudonymize one ID string if it is a platform ID; otherwise return it unchanged."""
    if not isinstance(s, str):
        return s
    m = PLATFORM.match(s)
    return (m.group(1) or "") + tok(m.group(2)) if m else s


def pseudo_json(x):
    """Pseudonymize platform IDs anywhere in parsed JSON (string values and dict keys)."""
    if isinstance(x, dict):
        return {pseudo(k): pseudo_json(v) for k, v in x.items()}
    if isinstance(x, list):
        return [pseudo_json(v) for v in x]
    return pseudo(x)


def pseudo_text(s):
    """Pseudonymize quoted platform IDs in raw JSON text, leaving every other byte unchanged (reversible)."""
    return QUOTED.sub(lambda m: '"' + pseudo(m.group(1)) + '"', s)


def restore_text(s, originals):
    """Undo pseudo_text using the original IDs (e.g. collected from the raw data)."""
    back = {pseudo(o): o for o in originals if PLATFORM.match(o)}
    return re.sub(r'"((?:sub-)?h[0-9a-f]{16})"', lambda m: '"' + back.get(m.group(1), m.group(1)) + '"', s)
