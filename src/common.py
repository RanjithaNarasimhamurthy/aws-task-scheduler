
import os, json, uuid, time, logging
import boto3
from datetime import datetime

log = logging.getLogger()
log.setLevel(logging.INFO)

def resp(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }

def pk(tenant_id, schedule_id):
    return f"{tenant_id}#{schedule_id}"

def now_epoch():
    return int(time.time())

ddb = boto3.client('dynamodb')
scheduler = boto3.client('scheduler')
TABLE = os.environ['TABLE_NAME']
TARGET_LAMBDA_ARN = os.environ.get('TARGET_LAMBDA_ARN', '')
SCHEDULER_ROLE_ARN = os.environ.get('SCHEDULER_ROLE_ARN', '')
