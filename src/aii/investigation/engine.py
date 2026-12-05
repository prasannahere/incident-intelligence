"""Investigation engine: hypotheses, tool loop, budgets and stopping rules.

Will implement ``InvestigationEngine`` that seeds candidates from diagnostics,
requests model decisions via ``model_client``, issues ``EvidenceQuery`` tools,
updates the ledger in ``state``, enforces token/step budgets, and yields a
proposed ``Diagnosis`` or explicit failure for ``verification``.
"""