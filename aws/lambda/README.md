# AWS Lambda – WP6

## Overview
This Lambda function handles S3 object-created events and logs uploaded file information.

## Configuration
- Runtime: Python 3.12
- Memory: 128 MB
- Timeout: 30 seconds
- Function: retailx-wp6-s3-trigger
- S3 Bucket: retailx-datawarehouse-2026
- Trigger: s3:ObjectCreated:*
- Prefix: raw/
- Suffix: .csv

## Implementation
1. Receives S3 event notifications.
2. Reads bucket and object key information.
3. Logs uploaded object details.
4. Supports controlled failure testing.
5. Records execution details in CloudWatch.

## Testing
- Successful invocation tested.
- Controlled failure tested.
- Recovery invocation tested.
- S3 upload trigger verified.

## Monitoring
CloudWatch Log Group: /aws/lambda/retailx-wp6-s3-trigger

## Limitation
This Lambda currently performs event logging and testing. It does not execute the complete ETL pipeline.