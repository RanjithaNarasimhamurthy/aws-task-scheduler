
import json, os
from common import ddb, resp, TABLE

def lambda_handler(event, context):
    # EventBridge Scheduler sends whatever "Input" we configured
    tenant = event.get("tenantId")
    sid = event.get("scheduleId")
    payload = event.get("payload", {})

    # TODO: Perform actual work here (e.g., call webhook, publish to SQS, etc.)
    print(json.dumps({"event": "EXECUTE", "tenantId": tenant, "scheduleId": sid, "payload": payload}))

    # Mark executed only if currently ACTIVE (avoid flipping cancelled)
    try:
        ddb.update_item(
            TableName=TABLE,
            Key={"pk": {"S": f"{tenant}#{sid}"}},
            UpdateExpression="SET #s = :e, lastExecutionId = :ctx",
            ConditionExpression="#s = :a",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={
                ":e": {"S": "EXECUTED"},
                ":a": {"S": "ACTIVE"},
                ":ctx": {"S": context.aws_request_id}
            }
        )
    except Exception as e:
        # If condition fails, someone cancelled or updated after scheduling
        print(json.dumps({"event": "EXECUTE_SKIP", "reason": str(e)}))

    return {"ok": True}
