
import json
from common import ddb, resp, TABLE

def lambda_handler(event, context):
    tenant = event.get("queryStringParameters", {}).get("tenantId")
    sid = event["pathParameters"]["id"]
    if not tenant:
        return resp(400, {"error": "tenantId is required as query param"})

    res = ddb.get_item(
        TableName=TABLE,
        Key={"pk": {"S": f"{tenant}#{sid}"}}
    )
    if "Item" not in res:
        return resp(404, {"error": "Not found"})

    item = res["Item"]
    # Basic projection to JSON
    def v(x):
        # Convert DynamoDB JSON to plain
        if "S" in x: return x["S"]
        if "N" in x: return int(x["N"])
        if "M" in x: return x["M"]
        return x
    out = {k: v(vv) for k, vv in item.items()}
    return resp(200, out)
