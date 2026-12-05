"""OpenTelemetry Demo evidence adapter: live metrics, logs and traces.

Will query the isolated demo observability backend with authorized credentials,
bound read limits, and consistent service/time normalization. Returns observations
for diagnostics tools; does not control fault injection or hidden ground truth.
"""