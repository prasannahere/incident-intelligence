"""Bounded background maintenance: retention, cleanup and idle polling hooks.

Will run scheduled housekeeping when the engine is idle or between polls: expire
old evidence snapshots per policy, compact lightweight metrics, and perform safe
cursor/backlog checks. Work stays bounded and must not block investigation slots.
"""