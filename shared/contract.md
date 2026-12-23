# Data handoff contract

Preserve original CSV and JSONL files. Use batch ID, file SHA-256 and source
row identity for landed records. Each record receives one final accepted,
rejected or quarantined outcome. Reconcile the source count before loading
facts.

Sales fact grain is one accepted transaction ID. Product history uses
half-open validity intervals. The local Spark event flattening output
includes source identity and parsed fields. Oracle independently validates
the original JSONL; the Glue job writes classified Parquet for cataloguing.
