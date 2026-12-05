"""Private ground-truth labels loaded only inside evaluation.

Will read ``data/private`` mappings and fault manifests for scoring comparisons.
Must never be imported by service or investigation runtime code paths.
"""