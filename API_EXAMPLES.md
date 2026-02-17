# Compliance Checker - API Documentation

## Overview

The Compliance Checker API provides endpoints for submitting content for compliance evaluation and retrieving results from the multi-agent AI system.

## Base URLs

- **Node Service**: `http://localhost:3000`
- **Python Service**: `http://localhost:8000`

## Authentication

Currently uses simple request validation. Production deployment should implement API key authentication.

## Endpoints

### Submit Compliance Check

**POST** `/api/compliance/check`

Submit content for compliance evaluation.

#### Request Body
```json
{
  "content": "Your content to check here...",
  "checkType": "email",
  "metadata": {
    "source": "user_submission",
    "timestamp": "2026-02-14T10:30:00Z"
  }
}
```

#### Response (200 OK)
```json
{
  "checkId": "check_12345",
  "status": "processing",
  "submittedAt": "2026-02-14T10:30:00Z"
}
```

### Get Check Result

**GET** `/api/compliance/check/:checkId`

Retrieve the results of a compliance check.

#### Response (200 OK)
```json
{
  "checkId": "check_12345",
  "status": "completed",
  "results": {
    "textAnalysis": {
      "containsEmail": true,
      "containsPhone": false,
      "sensitive_data": ["user@example.com"]
    },
    "policyEvaluation": {
      "compliant": false,
      "violations": ["Unverified email address in content"]
    },
    "finalDecision": {
      "approved": false,
      "confidence": 0.95,
      "reason": "Contains unverified contact information"
    }
  },
  "completedAt": "2026-02-14T10:30:15Z"
}
```

### Check Status

**GET** `/api/compliance/status/:checkId`

Get the current status of a compliance check.

#### Response (200 OK)
```json
{
  "checkId": "check_12345",
  "status": "completed",
  "progress": 100
}
```

## Error Responses

### 400 Bad Request
```json
{
  "error": "Invalid request",
  "message": "Content field is required"
}
```

### 404 Not Found
```json
{
  "error": "Not found",
  "message": "Check with ID check_12345 not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error",
  "message": "An unexpected error occurred"
}
```

## Audit Logging

All requests are logged to `logs/audit.json` with the following structure:

```json
{
  "timestamp": "2026-02-14T10:30:00Z",
  "requestId": "req_abc123",
  "endpoint": "/api/compliance/check",
  "method": "POST",
  "status": 200,
  "duration_ms": 1500,
  "userId": "user123"
}
```

## Rate Limiting

- No rate limits in development
- Production deployment should implement rate limiting (e.g., 100 requests/minute per IP)

## Examples

### cURL

```bash
# Submit a check
curl -X POST http://localhost:3000/api/compliance/check \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Contact me at john@example.com",
    "checkType": "email"
  }'

# Get result
curl http://localhost:3000/api/compliance/check/check_12345

# Check status
curl http://localhost:3000/api/compliance/status/check_12345
```

### JavaScript/Node.js

```javascript
// Submit a check
const response = await fetch('http://localhost:3000/api/compliance/check', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    content: 'Contact me at john@example.com',
    checkType: 'email'
  })
});

const result = await response.json();
console.log(result.checkId);
```

### Python

```python
import requests

# Submit a check
response = requests.post(
    'http://localhost:3000/api/compliance/check',
    json={
        'content': 'Contact me at john@example.com',
        'checkType': 'email'
    }
)

check_result = response.json()
print(check_result['checkId'])
```

## Webhook Support (Future)

Planned feature for asynchronous result notifications when compliance checks complete.
