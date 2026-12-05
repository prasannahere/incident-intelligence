"""Composition root: construct and inject runtime components from config.

Will instantiate the chosen incident-source adapter, evidence adapters, SQLite
repository, diagnostics toolchain, investigation engine, scheduler/intake helpers,
and return a wired ``EngineService``. Model output must not select backends;
only configuration and this module choose implementations.
"""