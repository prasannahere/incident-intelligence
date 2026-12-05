"""Service process entrypoint for ``python -m aii``.

Will parse no custom CLI product surface; instead loads validated config, runs
``bootstrap`` wiring, and starts the long-lived ``EngineService`` daemon loop.
Code expected: thin ``main()`` that delegates to bootstrap and blocks until shutdown.
"""