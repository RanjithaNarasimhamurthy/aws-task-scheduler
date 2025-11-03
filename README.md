
# AWS Task Scheduler (Serverless)

A minimal, production-style scheduler using **API Gateway + Lambda + DynamoDB + EventBridge Scheduler + CloudWatch**.

## Features
- Create / update / cancel schedules via REST
- Fire exactly at a given time using EventBridge Scheduler
- Idempotent, conditional writes; status tracked in DynamoDB
- Structured logs; easy to add metrics/alarms

## Quick start
```bash
# Prereqs: AWS CLI, SAM CLI, Python 3.11
sam build
sam deploy --guided    # choose a region, set StageName (e.g., prod)

# After deploy, note the ApiEndpoint output:
API="https://<api-id>.execute-api.<region>.amazonaws.com/prod"

# Create a schedule
curl -X POST "$API/schedules" -H "Content-Type: application/json" -d '{
  "tenantId": "demo",
  "fireTime": "2030-01-01T00:00:00Z",
  "payload": {"type":"email","to":"user@example.com"},
  "idempotencyKey": "abc123"
}'
```

## Endpoints
- POST `/schedules` (create)
- PATCH `/schedules/{id}` (update time/payload)
- DELETE `/schedules/{id}?tenantId=demo` (cancel)
- GET `/schedules/{id}?tenantId=demo` (fetch)

## Notes
- EventBridge Scheduler is created/updated/deleted at runtime from the API Lambdas.
- The stack creates a role that Scheduler assumes to invoke the target Lambda.
- Add CloudWatch alarms and AWS Lambda Powertools for deeper observability.
