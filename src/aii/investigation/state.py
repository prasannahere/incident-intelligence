"""In-memory evidence and hypothesis ledger for one run attempt.

Will track evidence items, tool history, candidate services, support/contradiction
links, and model turn metadata during an investigation. Serializable snapshots may
be passed to progress callbacks; no direct SQLite imports.
"""