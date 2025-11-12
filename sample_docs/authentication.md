# Authentication Guide

## Overview

The Invoice Management API uses API key authentication to secure all endpoints. You must include your API key in every request.

## Getting Your API Key

1. Sign up for an account at [https://dashboard.example.com](https://dashboard.example.com)
2. Navigate to the API Keys section
3. Click "Create New API Key"
4. Copy and store your API key securely

**Important**: Never share your API key or commit it to version control.

## Using Your API Key

Include your API key in the `X-API-Key` header with every request:

```
X-API-Key: your_api_key_here
```

## Example Request

```bash
curl -H "X-API-Key: sk_live_abc123xyz" \
     https://api.example.com/v1/invoices
```

## Rate Limits

API requests are rate-limited to prevent abuse:

- **Free tier**: 100 requests per hour
- **Pro tier**: 1,000 requests per hour
- **Enterprise tier**: 10,000 requests per hour

Rate limit information is included in response headers:

- `X-RateLimit-Limit`: Your rate limit ceiling
- `X-RateLimit-Remaining`: Number of requests remaining
- `X-RateLimit-Reset`: Unix timestamp when the limit resets

## Error Responses

### 401 Unauthorized

Returned when the API key is missing or invalid:

```json
{
  "error": "unauthorized",
  "message": "Invalid or missing API key"
}
```

### 429 Too Many Requests

Returned when you exceed your rate limit:

```json
{
  "error": "rate_limit_exceeded",
  "message": "You have exceeded your rate limit. Please try again later.",
  "retry_after": 3600
}
```

## Best Practices

1. **Rotate Keys Regularly**: Generate new API keys every 90 days
2. **Use Environment Variables**: Store API keys in environment variables, not in code
3. **Implement Retry Logic**: Handle rate limits gracefully with exponential backoff
4. **Monitor Usage**: Track your API usage in the dashboard

## Testing

For testing purposes, you can use the test API key:

```
X-API-Key: sk_test_1234567890
```

Test mode uses a separate environment and won't affect production data.
