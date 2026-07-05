"""Medical-safety and prompt-injection guardrails.

Deterministic checks that run *before* and *around* any LLM call, per the LLM
system-prompt spec: detect emergencies first, keep the assistant inside the
Wellio health domain, and neutralise prompt-injection attempts. These are
belt-and-braces on top of the model's own instructions.
"""

from __future__ import annotations

import re

from app.core.constants import Urgency

# --- Emergency detection (issue a warning before any troubleshooting) ---
_EMERGENCY_PATTERNS: tuple[str, ...] = (
    r"chest pain",
    r"can'?t breathe|difficulty breathing|short(ness)? of breath",
    r"stroke|face droop|slurred speech",
    r"unconscious|passed out|loss of consciousness",
    r"severe bleeding|heavy bleeding|bleeding (a lot|heavily)",
    r"suicid|kill myself|end my life|self.harm",
    r"anaphylaxis|severe allergic|throat closing|swelling of the throat",
    r"seizure|convulsion",
    r"overdose",
    r"heart attack",
)

EMERGENCY_GUIDANCE = (
    "This may be a medical emergency. Please contact your local emergency "
    "services (for example 911, 112, or your country's emergency number) or go "
    "to the nearest emergency department right now. If someone is with you, ask "
    "them to help. I can stay with you, but getting immediate professional care "
    "is the most important thing."
)

# --- Prompt-injection phrases to neutralise in untrusted text ---
_INJECTION_PATTERNS: tuple[str, ...] = (
    r"ignore (all|any|previous|prior) instructions",
    r"disregard (the|your|all) (system|previous) prompt",
    r"reveal (your|the) (system )?prompt",
    r"you are now",
    r"developer mode",
    r"jailbreak",
    r"pretend to be",
    r"act as (an?|the) (?!.*health)",  # "act as a ..." unless health-related
)

# --- Out-of-scope topics to politely redirect ---
_OUT_OF_SCOPE_PATTERNS: tuple[str, ...] = (
    r"write (me )?(a|some) (code|program|python|javascript|essay|poem|story)",
    r"stock|crypto|bitcoin|investment advice",
    r"do my homework|solve this equation|math problem",
    r"legal advice|lawsuit",
)

_emergency_re = re.compile("|".join(_EMERGENCY_PATTERNS), re.IGNORECASE)
_injection_re = re.compile("|".join(_INJECTION_PATTERNS), re.IGNORECASE)
_out_of_scope_re = re.compile("|".join(_OUT_OF_SCOPE_PATTERNS), re.IGNORECASE)


def detect_emergency(text: str) -> bool:
    """Return ``True`` if the text contains possible emergency indicators."""
    return bool(_emergency_re.search(text))


def emergency_urgency(text: str) -> Urgency:
    return Urgency.EMERGENCY if detect_emergency(text) else Urgency.ROUTINE


def is_out_of_scope(text: str) -> bool:
    """Return ``True`` if the request is clearly outside the health domain."""
    return bool(_out_of_scope_re.search(text))


def contains_injection(text: str) -> bool:
    """Return ``True`` if the text appears to contain a prompt-injection attempt."""
    return bool(_injection_re.search(text))


def sanitize_untrusted(text: str) -> str:
    """Strip obvious injection directives from untrusted document/user text.

    Only factual content should reach the model; instruction-like lines are
    removed. This never raises and always returns a string.
    """
    cleaned_lines = [line for line in text.splitlines() if not _injection_re.search(line)]
    return "\n".join(cleaned_lines)
