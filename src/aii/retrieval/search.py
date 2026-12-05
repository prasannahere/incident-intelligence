"""Scoped search over prepared indexes within incident/time filters.

Will execute bounded queries, return ranked snippets with source evidence IDs,
and honor policy limits on result count and token expansion for model context.
"""