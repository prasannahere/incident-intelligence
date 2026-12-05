"""Shared pytest fixtures for unit, contract, integration and e2e tests.

Will provide in-memory repositories, stub adapters, deterministic model fakes,
temporary ``var/`` directories, and helpers to invoke investigation APIs without
starting the full daemon unless an e2e test requires it.
"""