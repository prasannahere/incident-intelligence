"""LLM provider client: structured requests and typed responses for investigation.

Will wrap the configured model API with retries, timeouts, usage accounting, and
schema-constrained outputs (tool requests, hypothesis updates, draft conclusions).
Loads prompt templates from ``prompts/``; keeps provider-specific code isolated.
"""