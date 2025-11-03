
import os, json
from common import ddb, scheduler, resp, pk, TABLE, TARGET_LAMBDA_ARN, SCHEDULER_ROLE_ARN

def lambda_handler(event, context):
    sid = event["pathParameters"]["id"]
    body = json.loads(event.get("body", "{}"))
    tenant = body["tenantId"]
    fire_time = body.get("fireTime")
    payload = body.get("payload")

    # Update DDB first
    expr = []
    ean = {}
    eav = {}
    if fire_time:
        expr.append("fireTime = :t")
        eav[":t"] = {"S": fire_time}
    if payload is not None:
        expr.append("payload = :p")
        eav[":p"] = {"S": json.dumps(payload)}

    if not expr:
        return resp(400, {"error": "Nothing to update"})

    ddb.update_item(
        TableName=TABLE,
        Key={"pk": {"S": f"{tenant}#{sid}"}},
        UpdateExpression="SET " + ", ".join(expr),
        ExpressionAttributeValues=eav,
        ConditionExpression="attribute_exists(pk)"
    )

    # Upsert schedule in EventBridge
    name = f"{tenant}-{sid}"
    scheduler.update_schedule(
        Name=name,
        ScheduleExpression=f"at({fire_time})" if fire_time else "at(2099-01-01T00:00:00Z)",
        FlexibleTimeWindow={"Mode": "OFF"},
        Target={
            "Arn": TARGET_LAMBDA_ARN,
            "RoleArn": SCHEDULER_ROLE_ARN,
            "Input": json.dumps({"tenantId": tenant, "scheduleId": sid, "payload": payload})
        }
    )

    return resp(200, {"scheduleId": sid, "state": "ACTIVE"})
