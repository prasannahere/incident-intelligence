"""Train/validation/holdout splits and frozen experiment cohort definitions.

Will materialize reproducible case lists from configuration, pin random seeds, and
export split manifests under ``artifacts/`` for published results.
"""