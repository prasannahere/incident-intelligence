"""Abstract interfaces for incident sources, evidence, models and repositories.

Will declare protocols/ABCs: ``IncidentSource`` (poll/cursor), evidence adapter
capabilities, ``ModelClient``, progress callbacks, and ``Repository`` operations
(accept, claim, commit, load evidence). Implementations live in adapters/storage;
callers depend on these contracts only.
"""