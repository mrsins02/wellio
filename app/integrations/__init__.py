"""External integrations behind stable interfaces (storage, LLM, extraction).

Each integration exposes a provider protocol plus at least one default
implementation that works without external credentials, so the platform runs
end-to-end out of the box and swaps in production providers via configuration.
"""
