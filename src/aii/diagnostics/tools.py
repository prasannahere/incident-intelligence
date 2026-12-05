"""Registered diagnostic tool dispatch: map ``EvidenceQuery`` to adapter reads.

Will implement the tool registry invoked by ``InvestigationEngine``: authorize
queries via ``policy``, call evidence adapters (and optional retrieval), run
statistics/ranking/summaries, and return ``ToolResult`` with evidence IDs and
coverage metadata.
"""