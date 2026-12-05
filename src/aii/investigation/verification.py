"""Diagnosis schema validation and citation resolution before commit.

Will verify proposed reports against ``Diagnosis`` models, ensure every citation
maps to evidence observed during the attempt, and return pass/fail with reasons.
Blocks fabricated or out-of-scope references from becoming durable results.
"""