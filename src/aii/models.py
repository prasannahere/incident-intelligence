"""Shared typed records for incidents, evidence, runs and diagnoses.

Will define Pydantic/dataclass models used across intake, storage, investigation
and evaluation: ``SourceEvent``, ``Incident``, ``RunAttempt``, ``Evidence``,
``ToolResult``, ``Diagnosis``, usage counters, and enum-like status fields.
No I/O, SQL, or provider calls belong in this module.
"""