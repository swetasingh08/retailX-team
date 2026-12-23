import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    logger.info("RetailX WP6 Lambda started")
    logger.info("Received event: %s", json.dumps(event))

    # Controlled failure test
    if event.get("force_failure") is True:
        logger.error("Controlled failure test triggered")
        raise ValueError("Controlled failure for WP6 testing")

    # Read S3 event details
    records = event.get("Records", [])
    processed_count = 0

    for record in records:
        if record.get("eventSource") == "aws:s3":
            bucket = record["s3"]["bucket"]["name"]
            key = record["s3"]["object"]["key"]

            logger.info(
                "S3 object received: bucket=%s key=%s",
                bucket,
                key
            )

            processed_count += 1

    result = {
        "status": "SUCCESS",
        "records_processed": processed_count
    }

    logger.info("Lambda completed: %s", json.dumps(result))

    return result