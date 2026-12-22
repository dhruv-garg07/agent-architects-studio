"""Choose which LLM providers the app may use.

LLM_PROVIDERS is a comma-separated list, for example:

    LLM_PROVIDERS=openrouter,together

Valid names: cohere, openrouter, together, claude. Only listed providers are
used, so only their keys are needed. If it is unset or blank, every provider
that has a key is used. The fallback order does not depend on the list order.

This does not affect the /api/anthropic relay, where callers send their own key.
"""
import os

KNOWN_PROVIDERS = ("cohere", "openrouter", "together", "claude")


def provider_enabled(name: str) -> bool:
    chosen = {p.strip().lower() for p in os.environ.get("LLM_PROVIDERS", "").split(",") if p.strip()}
    unknown = chosen.difference(KNOWN_PROVIDERS)
    if unknown:
        print(f"[LLM] Ignoring unknown names in LLM_PROVIDERS: {sorted(unknown)}. Valid: {', '.join(KNOWN_PROVIDERS)}")
    return not chosen or name in chosen


def provider_key(name: str, key):
    """Return the key if this provider is enabled, otherwise an empty string."""
    return (key or "") if provider_enabled(name) else ""
