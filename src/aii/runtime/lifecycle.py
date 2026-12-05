"""Process lifecycle: startup reconciliation, shutdown drain and signal handling.

Will implement ``RunLifecycle`` to reconcile interrupted attempts on startup,
register graceful shutdown hooks, drain in-flight investigations, and coordinate
with the service so stale completion tokens are rejected. Bridges OS/process
supervisor concerns to repository state.
"""