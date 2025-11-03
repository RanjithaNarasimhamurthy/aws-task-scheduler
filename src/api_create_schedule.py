
import os, json, uuid
from datetime import datetime, timezone
from common import ddb, scheduler, resp, pk, now_epoch, TARGET_LAMBDA_ARN, SCHEDULER_ROLE_ARN, TABLE

def lambda_handler(event, context):
    body = json.loads(event.get("body", "{}"))
    tenant = body["tenantId"]
    fire_time = body["fireTime"]      # ISO8601 e.g., 2025-12-31T23:59:00Z
    payload = body.get("payload", {})
    idem = body.get("idempotencyKey", str(uuid.uuid4()))
    schedule_id = str(uuid.uuid4())

    # 1) Persist schedule (idempotent via conditional put)
    ddb.put_item(
        TableName=TABLE,
        Item={
            "pk": {"S": pk(tenant, schedule_id)},
            "tenantId": {"S": tenant},
            "scheduleId": {"S": schedule_id},
            "status": {"S": "ACTIVE"},
            "fireTime": {"S": fire_time},
            "payload": {"S": json.dumps(payload)},
            "idempotencyKey": {"S": idem},
            "createdAt": {"N": str(now_epoch())}
        },
        ConditionExpression="attribute_not_exists(pk)"
    )

    # 2) Create EventBridge schedule to invoke target at fire_time
    name = f"{tenant}-{schedule_id}"
    scheduler.create_schedule(
        Name=name,
        ScheduleExpression=f"at({fire_time})",
        FlexibleTimeWindow={"Mode": "OFF"},
        Target={
            "Arn": TARGET_LAMBDA_ARN,
            "RoleArn": SCHEDULER_ROLE_ARN,
            "Input": json.dumps({"tenantId": tenant, "scheduleId": schedule_id, "payload": payload})
        }
    )

    return resp(201, {"scheduleId": schedule_id, "state": "ACTIVE"})
