"""Configuration loading and validation for service and experiment settings.

Will read YAML/env references (non-secret paths and secret names only), apply
defaults for poll intervals, concurrency, budgets, source identities, and
adapter selection. Expected: typed settings object and explicit validation errors
before any network or database access.
"""