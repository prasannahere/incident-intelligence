"""Incident intake: poll sources, validate, deduplicate and durably accept work.

Will implement ``IncidentIntake`` scheduled polling with cursor/batch limits,
call ``IncidentSource`` adapters, normalize events, enforce admission policy,
transactionally register incidents and queue jobs, and advance source progress
only after safe commit. No model calls or evidence reads in the poller.
"""