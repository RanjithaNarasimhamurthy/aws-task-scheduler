
import json
from common import ddb, scheduler, resp, TABLE

def lambda_handler(event, context):
    tenant = event.get("queryStringParameters", {}).get("tenantId")
    sid = event["pathParameters"]["id"]
    if not tenant:
        return resp(400, {"error": "tenantId is required as query param"})

    # Mark cancelled
    ddb.update_item(
        TableName=TABLE,
        Key={"pk": {"S": f"{tenant}#{sid}"}},
        UpdateExpression="SET #s = :c",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":c": {"S": "CANCELLED"}},
        ConditionExpression="attribute_exists(pk)"
    )

    # Delete schedule
    name = f"{tenant}-{sid}"
    try:
        scheduler.delete_schedule(Name=name)
    except Exception as e:
        # If not found, ignore
        pass

    return resp(200, {"scheduleId": sid, "state": "CANCELLED"})
