"""Investigation scheduler: claim eligible jobs under capacity and spend limits.

Will implement ``InvestigationScheduler`` that queries the repository for queued
work, atomically claims a ``RunAttempt``, respects global concurrency and budget
pauses, and dispatches claimed attempts to ``EngineService``. Surfaces visible
wait/pause reasons instead of silent drops.
"""