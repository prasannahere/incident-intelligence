"""Operational health, heartbeat and machine-readable readiness signals.

Will expose stalls, dependency degradation, admission pauses, and last-success
timestamps for intake/scheduler paths. Expected: small records written under
``var/health`` or via repository flags so operators can inspect engine state
without a custom UI.
"""