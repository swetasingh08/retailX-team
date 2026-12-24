# Amazon CloudWatch – WP6

## Overview
CloudWatch is used to monitor AWS Lambda executions and capture application logs.

## Log Group
`/aws/lambda/retailx-wp6-s3-trigger`

## Monitoring Evidence
- Successful Lambda execution.
- Controlled failure using force_failure.
- Recovery through successful invocation.
- S3 upload event received successfully.

## Purpose
CloudWatch helps identify execution errors, monitor Lambda activity and troubleshoot failures.

## Status
CloudWatch logging configured and tested successfully .
