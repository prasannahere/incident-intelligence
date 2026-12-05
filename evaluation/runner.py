"""Orchestrate batch evaluation by invoking the engine programmatically.

Will drive repeated investigations over frozen splits, collect outputs and usage,
coordinate with the testbed fault controller for OTel scenarios, and write raw
run artifacts. Not a user-facing application; tests and CI may call it directly.
"""