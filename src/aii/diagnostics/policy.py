"""Scope, budget and permission enforcement for diagnostic operations.

Will validate service/time windows, per-attempt tool budgets, global limits, and
incident-scoped evidence access before any adapter or retrieval call. Central
gate so the engine cannot bypass bounds by naming arbitrary operations.
"""