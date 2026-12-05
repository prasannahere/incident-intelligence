"""RCAEval evidence adapter: read sanitized recorded telemetry for development.

Will load metrics/logs/traces from ``data/evidence`` for a scoped service and time
window, normalize units and service identity, attach provenance, and return
explicit empty/unavailable/error states. Never reads ``data/private`` labels.
"""