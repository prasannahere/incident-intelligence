"""SQLite-backed ``Repository`` implementation and connection management.

Will open ``var/engine.sqlite``, run migrations, enforce transactions/uniqueness
for dedupe and claims, reject stale completion tokens, and map rows to ``models``.
Handles concurrency for single-host deployment; no investigation logic here.
"""