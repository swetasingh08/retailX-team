# RETAILX Data Engineering

An end-to-end Oracle warehouse and AWS data lake pipeline for retail CSV and JSONL files. Both workstreams share batch identity and reconcile their outputs.

## Project Overview

RETAILX investigates retail source data, applies quality rules, models
historical product changes and supports sales and inventory analysis. The
project covers profiling, Oracle warehouse modelling, SQL analytics,
Python/PySpark processing, AWS deployment, reliability testing and documentation.

The Oracle warehouse and AWS data lake are separate workstreams connected
through batch identity and an S3 sales export.

## Architecture

![RETAILX data platform architecture](docs/RETAILX_Architecture_Diagram.png)


## Architecture Deliverables

- [Architecture and technology stack report](docs/RETAILX_Architecture_Report.pdf)
- [Architecture diagram](docs/RETAILX_Architecture_Diagram.png)
- [Report generator](docs/build_architecture_report.py)

## Grain and Assumptions

- **Sales** — One accepted transaction ID per fact row.
- **Product** — One version per product and effective start, with a half-open
  validity interval. The baseline begins at 1900-01-01 because no earlier
  effective date is supplied. Updates begin at India-local midnight.
- **Customer** — A missing customer uses dimension key 0. Known unmatched
  references are rejected during validation.
- **Amounts** — Oracle NUMBER and Parquet decimal values preserve two-decimal
  sales amounts. Compare count and net exactly.
- **Inventory** — Movements are signed. Absolute on-hand needs an authoritative
  opening balance. The analytics report marks missing openings explicitly.
- **Identity** — File SHA-256, batch ID and source row identify landed records.
  Preserve original files. Validate before deduplicating. Conflicting valid
  keys are quarantined.

## Setup

Open the project root in VS Code. Use Python 3.12, Oracle 19c or later, and
an Oracle project schema. SQL Developer or a worksheet supporting script
execution can run the SQL files. For Spark, use a compatible Java and PySpark
environment. Glue runs its own Spark environment.

```powershell
python -m pip install -r requirements.txt
python -m pip install -r python/ingestion/requirements.txt
python -m pip install pandas pyspark pyarrow

$env:ORACLE_DSN = "localhost:1521/FREEPDB1"
$env:ORACLE_USER = "PL_RETAIL"
```

Replace the example Oracle values with the project schema and service.

The Python loader prompts for the schema password. Keep credentials out of
source files and submission evidence.

## Run Order

Run from the repository root. Use a disposable schema for the synthetic pilot.
DDL commits implicitly. Install each schema once and inspect errors before
continuing. Do not rerun table creation over existing objects.

| Order | Work package | Files and action |
|---|---|---|
| 1 | WP1 | Run `python python/profiling/wp1_profiling.py`. Review reports under `wp1_output/`. |
| 2 | WP2 | Run [install_wp2.sql](oracle/install_wp2.sql) as a SQL script. Load the sample, then the full batch. |
| 3 | WP3 | Run [install_wp3.sql](oracle/install_wp3.sql) once. Load the warehouse and verify history and revenue. |
| 4 | WP4 | Run [01_reports.sql](oracle/analytics/01_reports.sql). Follow the [tuning runbook](oracle/analytics/WP4_RUNBOOK.md). |
| 5 | WP5 | Run tests, the parameterized runner and PySpark transformation. See [WP5](python/runner/WP5_RUNBOOK.md). |
| 6 | WP6 | Follow [WP6](aws/WP6_RUNBOOK.md) for S3, Glue, Catalog, Athena and Step Functions. |
| 7 | WP7 | Follow [WP7](python/runner/WP7_RUNBOOK.md) for schema changes, duplicate batches and reconciliation. |
| 8 | WP8 | Collect evidence and prepare individual [viva notes](docs/viva.md). |

For SQL clients without nested script support, run the included files in the
order shown in each installer. Verify package status before loading.

## Pilot and Full Batch

### Run Unit Tests

```powershell
python -m unittest discover -s tests -v
```

### Run Sample Batch

```powershell
python -m python.runner.run_pipeline --root tests/sample --batch sample_v1 --execute --warehouse
```

### Run Full Batch

```powershell
python -m python.runner.run_pipeline --root data/raw --batch oct26_v1 --execute --warehouse
```

The runner commits raw landing before validation. Validation and warehouse
changes share a transaction. A failed reconciliation rolls back derived
changes. Keep sample and full batches separate. Use the same batch ID for an
identical retry.

The optional WP7 gate holds closed-batch replays before opening Oracle.

## Oracle Verification

Run [04_reconciliation.sql](oracle/validation/04_reconciliation.sql) with
the desired batch ID.

Run [03_verify.sql](oracle/warehouse/validation/03_verify.sql)
with the same batch.

Check file-level differences, fact count, net revenue and product validity
intervals.

### WP2 Previously Reported Results

| Classification | Records |
|---|---:|
| Source count | 384,160 |
| Accepted | 382,031 |
| Rejected | 1,634 |
| Duplicate quarantined | 495 |
| Difference | 0 |

**Reconciliation**

```text
384,160 = 382,031 + 1,634 + 495
```

### WP3 Previously Reported Results

| Source | Sales count | Net revenue |
|---|---:|---:|
| STAGING | 299,055 | 2,141,334,875.63 |
| FACT | 299,055 | 2,141,334,875.63 |
| Difference | 0 | 0.00 |

## Cloud Execution

The project bucket is `retailx-datawarehouse-2026`. The reported AWS region
is `ap-southeast-1` (Asia Pacific, Singapore).

### S3 prefixes

| Prefix | Purpose |
|---|---|
| `raw/` | Original source files |
| `processed/` | Classified Parquet outputs |
| `curated/` | Committed Oracle sales export |
| `rejects/` | Rejected records, where published |
| `quarantine/` | Held inputs, where published |
| `code/wp5/` | Python code and tests, if uploaded |
| `reports/wp1/` | Profiling evidence |
| `reports/wp4/` | SQL tuning evidence |
| `reports/wp5/` | Processing and test evidence |
| `reports/wp6/` | Cloud execution evidence |
| `reports/wp7/` | Incident evidence |
| `athena-results/` | Athena query results |

The reported S3 event demonstration uses Lambda
`retailx-wp6-s3-trigger` and CloudWatch log group
`/aws/lambda/retailx-wp6-s3-trigger`. A successful invocation, a controlled
failure, a subsequent successful invocation and an S3 object-created event
were shown in the shared logs. This Lambda demonstrates event logging.
The Glue/Step Functions verification workflow has separate execution evidence.

The AWS runbook gives the catalog DDL, Glue job arguments, workflow rendering
and controlled mismatch test.

Use the actual bucket and deployed function/job names. The raw publisher is
optional when files already exist in the required layout.

Follow [WP6 Runbook](aws/WP6_RUNBOOK.md).

### AWS Components

| Component | Purpose |
|---|---|
| Amazon S3 | Raw and processed data storage |
| AWS Glue PySpark | Flatten, validate and transform data |
| Glue Data Catalog | Dataset metadata and partitions |
| Amazon Athena | Query curated Parquet data |
| AWS Lambda | Workflow verification and S3 event processing |
| AWS Step Functions | Workflow orchestration |
| Amazon CloudWatch | Execution logs and monitoring |

### WP6 Evidence

- S3 raw and processed folders
- Glue successful job run
- Glue Catalog tables
- Athena query results
- Lambda execution logs
- CloudWatch logs
- Successful workflow execution
- Controlled failure and recovery
- Cost and cleanup evidence

Save actual execution IDs and logs. Cloud deployment is not implied
by the presence of scripts.

## Technology Stack

| Technology | Usage |
|---|---|
| Python | Ingestion, profiling and orchestration |
| Pandas | Data profiling |
| Oracle Database | Relational warehouse |
| SQL | Analytics and reconciliation |
| PL/SQL | Database-side validation |
| PySpark | Distributed transformations |
| Parquet | Curated columnar storage |
| AWS S3 | Data lake storage |
| AWS Glue | ETL and catalog |
| Athena | Cloud analytics |
| Lambda | Event processing |
| Step Functions | Workflow orchestration |
| CloudWatch | Logging |
| VS Code | Development environment |
| unittest | Unit testing |

## Evidence and Ownership

See the [evidence index](docs/evidence/README.md) and
[viva guide](docs/viva.md).

Keep private data, credentials and raw reject payloads out of submitted logs.
Each member should verify their contribution and explain a trade-off.

## Work Package Summary

| Work Package | Description |
|---|---|
| WP1 | Data profiling |
| WP2 | Oracle ingestion and quality controls |
| WP3 | Warehouse and historical correctness |
| WP4 | Advanced SQL analytics |
| WP5 | Python and PySpark engineering |
| WP6 | AWS deployment and orchestration |
| WP7 | Reliability, reconciliation and incident response |
| WP8 | Documentation and viva |

## Additional AWS Analysis Notes

The following figures and catalog names were supplied in the project notes.
They describe a separately reported AWS analysis and require confirmation
against the actual catalog, query results and batch before submission.
The Oracle results above are the reference for the Oracle workstream.

### Reported catalog

The notes name the Glue database `retailx_db` and list these tables:

| Type | Tables |
|---|---|
| Dimensions | `dim_customer`, `dim_date`, `dim_product`, `dim_product_complete`, `dim_store`, `dim_supplier` |
| Facts | `fact_sales`, `fact_inventory` |
| Source, staging and quality | `customers`, `products`, `product_updates`, `stores`, `suppliers`, `sales_processed`, `sales_rejected`, `sales_duplicates`, `inventory_accepted`, `inventory_movements`, `inventory_rejected` |

The repository's Athena DDL uses `retailx_analytics` for the Oracle sales
candidate. Verify any additional `retailx_db` tables in the AWS console.
The Oracle sales fact grain is one accepted transaction ID per row.
Inventory movement grain is one movement ID per row. Absolute stock on hand
requires an opening balance.

### Reported AWS reconciliation

| Dataset | Source | Accepted | Rejected | Duplicates |
|---|---:|---:|---:|---:|
| Sales | 300,350 | 299,207 | 650 | 493 |
| Inventory | 50,000 | 42,989 | 7,011 | Not reported |

The notes report 20,000 activity events, 20,000 unique event IDs and zero
missing required fields. They describe product `P99999` using unknown
product key 0. Confirm the applicable handling in each workstream.

The notes report 1,380 product versions across 1,200 products, including
180 historical versions. They report 299,207 fact sales and zero revenue
difference. These figures differ from the previously reported Oracle batch
above. Compare the exact source manifest and rule definitions before claiming
cross-platform reconciliation.

### Reported Athena tuning example

The notes describe a second-highest product revenue query using
`DENSE_RANK`. The reported result was `P00995`, revenue 3,869,927.35,
rank 2. Reported execution time changed from 939 ms to 802 ms with
1,889,968 bytes scanned in both runs. A single timing comparison does not
establish a repeatable performance improvement. Retain the actual plans
and query IDs with the evidence.

### Reported incident demonstration

The notes describe duplicate-batch and unexpected-column detection
(`unexpected_column`), manual copying of the schema variation to
quarantine, and a corrected sample reconciliation of
9,850 = 9,820 + 16 + 14. The repository's WP7 runbook also describes the
integrated checkpoint gate. Keep the manual demonstration and automated
gate results distinct.

### Evidence locations

The notes reference `reports/wp1/`, `reports/wp4/`, `reports/wp6/` and
`reports/wp7/` in S3. Verify the objects exist before submission. Local
evidence and run instructions are indexed in
[docs/evidence/README.md](docs/evidence/README.md).

The notes also report 38 inventoried files, 413 column profiles and 10
quality findings for WP1. Their WP5 sample balance is
9,850 = 9,820 accepted + 16 rejected + 14 duplicates. This sample is distinct
from the repository's `tests/sample` fixture.

### Python component locations

The repository uses these paths for the corresponding tasks:

| Task | File |
|---|---|
| Parameterized ingestion | [run_pipeline.py](python/runner/run_pipeline.py) |
| Quality validation | [03_quality.sql](oracle/plsql/03_quality.sql) |
| Local JSON flattening | [flatten_activity.py](aws/glue/pyspark/flatten_activity.py) |
| Glue activity transformation | [curate_activity.py](aws/glue/pyspark/curate_activity.py) |
| Batch identity and schema checkpoint | [batch_checkpoint.py](python/runner/batch_checkpoint.py) |
| Validation unit tests | [test_wp5_rules.py](tests/test_wp5_rules.py) |

Run the local tests with `python -m unittest discover -s tests -v`.
See [WP5](python/runner/WP5_RUNBOOK.md) for transformation commands and
[WP7](python/runner/WP7_RUNBOOK.md) for recovery instructions.

## Project Outcome

The project provides a retail data engineering pipeline with:

- Immutable raw landing
- Typed staging and validation
- Reject and duplicate quarantine
- Dimensional warehouse
- Product SCD Type 2 history
- Advanced SQL analytics
- Python unit tests
- PySpark transformations
- Curated S3 Parquet datasets
- Athena analytics
- Cloud workflow monitoring
- Batch reconciliation and recovery checks
