"""Top-level coordinator for one investigation attempt and service-wide lifecycle.

Will own ``EngineService``: on a claimed ``RunAttempt``, build scoped context,
invoke ``InvestigationEngine``, persist progress via repository callbacks, commit
terminal diagnosis or explicit failure, and release scheduler capacity. Does not
implement ranking, SQL, or source polling directly.
"""