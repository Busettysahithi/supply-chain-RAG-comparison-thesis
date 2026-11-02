"""Constants shared across pipelines, golden set and evaluation."""

# The single fixed refusal sentence. The generator prompt instructs the model
# to output exactly this; refusal detection and unanswerable references use it.
REFUSAL = (
    "I cannot answer this question because the retrieved DataCo evidence does not contain "
    "enough information."
)

# Wording that asserts causation; forbidden in reference answers (scope: descriptive only).
CAUSAL_PATTERNS = [
    r"\bbecause\b", r"\bcaused?\b", r"\bcauses\b", r"\bdue to\b", r"\bleads? to\b",
    r"\bresults? in\b", r"\bdrives?\b", r"\bdriven by\b",
]
