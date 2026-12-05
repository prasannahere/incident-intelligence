"""Concrete ``IncidentSource`` clients (file-backed feed, alert API polling).

Will implement configured source clients that return replayable ``SourceEvent``
batches with cursor metadata, handle auth separately from evidence adapters,
and map external payloads into ``models`` without root-cause labels or answer
filenames visible to the investigator.
"""