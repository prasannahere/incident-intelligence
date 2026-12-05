"""Repository interface and domain-level persistence operations.

Will define the concrete repository API used by intake, scheduler, and service:
accept/quarantine incidents, claim/release run attempts, append evidence and tool
events, commit terminal outcomes, load historical context. SQL details stay in
``sqlite.py``.
"""