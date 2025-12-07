# HAR to LoliScript Conversion Guide

This guide explains how to analyze HTTP Archive (HAR) files and convert them into LoliScript configurations for OpenBullet 1.

---

## Table of Contents
1. [Understanding HAR Files](#understanding-har-files)
2. [HAR File Structure](#har-file-structure)
3. [Extracting Key Information](#extracting-key-information)
4. [Step-by-Step Conversion Process](#step-by-step-conversion-process)
5. [Common Patterns](#common-patterns)
6. [Advanced Techniques](#advanced-techniques)
7. [Troubleshooting](#troubleshooting)

---

## Understanding HAR Files

### What is a HAR File?
A HAR (HTTP Archive) file is a JSON-formatted log of a web browser's interaction with a site. It captures:

- All HTTP requests and responses
- Headers (request and response)
- Cookies
- POST data and query parameters
- Timing information
- Response bodies

### How to Export a HAR File

1. **Chrome DevTools:**
   - Open DevTools (F12)
   - Go to Network tab
   - Perform the actions you want to capture
   - Right-click → "Save all as HAR with content"

2. **Firefox:**
   - Open Developer Tools (F12)
   - Go to Network tab
   - Perform the actions
   - Right-click → "Save All As HAR"

3. **Edge:**
   - Similar to Chrome

---

## HAR File Structure

### Top-Level Structure
```json
{
  "log": {
    "version": "1.2",
    "creator": {...},
    "entries": [
      {
        "request": {...},
        "response": {...},
        "startedDateTime": "...",
        "time": 123
      }
    ]
  }
}
```

### Request Object
```json
{
  "method": "POST",
  "url": "https://example.com/api/login",
  "httpVersion": "HTTP/1.1",
  "headers": [
    {"name": "User-Agent", "value": "Mozilla/5.0..."},
    {"name": "Content-Type", "value": "application/json"}
  ],
  "queryString": [
    {"name": "param1", "value": "value1"}
  ],
  "cookies": [
    {"name": "session", "value": "abc123"}
  ],
  "postData": {
    "mimeType": "application/json",
    "text": "{\"email\":\"user@example.com\",\"password\":\"pass123\"}"
  }
}
```

### Response Object
```json
{
  "status": 200,
  "statusText": "OK",
  "headers": [
    {"name": "Content-Type", "value": "application/json"},
    {"name": "Set-Cookie", "value": "token=xyz789"}
  ],
  "content": {
    "size": 1234,
    "mimeType": "application/json",
    "text": "{\"success\":true,\"token\":\"jwt_token_here\"}"
  }
}
```

---

## Extracting Key Information

### 1. Identify the Login Flow
Look for requests that:
- Go to `/login`, `/auth`, `/signin`, `/api/auth` endpoints
- Use POST method
- Contain username/email and password in the body
- Return tokens or set cookies on success

### 2. Key Elements to Extract

| Element | Where to Find | LoliScript Usage |
|---------|---------------|------------------|
| URL | `request.url` | REQUEST block URL |
| Method | `request.method` | REQUEST block method |
| Headers | `request.headers` | HEADER lines |
| Content-Type | `request.headers` | HEADER line |
| POST Body | `request.postData.text` | CONTENT line |
| Cookies | `request.cookies` | COOKIE line |
| Response Body | `response.content.text` | Source for PARSE |
| Set-Cookie | `response.headers` | Cookie handling |

### 3. Identify Dynamic Values
Look for values that change between requests:
- **CSRF Tokens:** Often in forms or cookies
- **Session IDs:** In cookies or headers
- **Nonces:** Random values for security
- **Timestamps:** Unix time or formatted dates
- **Signatures:** HMAC or hash values

---

## Step-by-Step Conversion Process

### Step 1: Analyze the HAR File
```
1. Open the HAR file in a JSON viewer or text editor
2. Find the login-related requests (usually POST to /login or /auth)
3. Note any preceding GET requests (for CSRF tokens)
4. Identify the success/failure response patterns
```

### Step 2: Map the Initial Request (if needed)
If there's a GET request before login (for CSRF/cookies):

**HAR Entry:**
```json
{
  "request": {
    "method": "GET",
    "url": "https://example.com/login",
    "headers": [
      {"name": "User-Agent", "value": "Mozilla/5.0..."}
    ]
  }
}
```

**LoliScript:**
```
REQUEST GET "https://example.com/login"
  HEADER "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
  HEADER "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
  HEADER "Accept-Language: en-US,en;q=0.5"
```

### Step 3: Extract CSRF/Dynamic Tokens
If the response contains a CSRF token:

**Response HTML:**
```html
<input type="hidden" name="csrf_token" value="abc123xyz">
```

**LoliScript:**
```
PARSE "<SOURCE>" LR "csrf_token\" value=\"" "\"" -> VAR "CSRF"
```

Or for JSON:
```json
{"csrf_token": "abc123xyz"}
```

**LoliScript:**
```
PARSE "<SOURCE>" Json "$.csrf_token" -> VAR "CSRF"
```

### Step 4: Convert the Login Request

**HAR Entry:**
```json
{
  "request": {
    "method": "POST",
    "url": "https://example.com/api/login",
    "headers": [
      {"name": "User-Agent", "value": "Mozilla/5.0..."},
      {"name": "Content-Type", "value": "application/json"},
      {"name": "Accept", "value": "application/json"},
      {"name": "Origin", "value": "https://example.com"},
      {"name": "Referer", "value": "https://example.com/login"}
    ],
    "postData": {
      "mimeType": "application/json",
      "text": "{\"email\":\"user@example.com\",\"password\":\"password123\"}"
    }
  }
}
```

**LoliScript:**
```
REQUEST POST "https://example.com/api/login"
  HEADER "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
  HEADER "Content-Type: application/json"
  HEADER "Accept: application/json"
  HEADER "Origin: https://example.com"
  HEADER "Referer: https://example.com/login"
  CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\"}"
```

### Step 5: Identify Success/Failure Patterns

**Success Response:**
```json
{"success": true, "token": "jwt_token", "user": {"email": "user@example.com"}}
```

**Failure Response:**
```json
{"success": false, "error": "Invalid credentials"}
```

**LoliScript KEYCHECK:**
```
KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "\"success\":true"
    KEY "<SOURCE>" Contains "\"token\":"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "\"success\":false"
    KEY "<SOURCE>" Contains "Invalid credentials"
    KEY "<SOURCE>" Contains "invalid_grant"
```

### Step 6: Add Data Capture
```
# Parse useful data on success
PARSE "<SOURCE>" Json "$.token" -> VAR "TOKEN"
PARSE "<SOURCE>" Json "$.user.email" -> CAP "Email"
```

---

## Common Patterns

### Pattern 1: Simple Form Login

**HAR Characteristics:**
- Single POST to login endpoint
- Content-Type: application/x-www-form-urlencoded
- Body: username=X&password=Y

**LoliScript:**
```
REQUEST POST "https://example.com/login"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  HEADER "User-Agent: Mozilla/5.0..."
  CONTENT "username=<USER>&password=<PASS>"

KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "Welcome"
    KEY "<ADDRESS>" Contains "/dashboard"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "Invalid"
```

### Pattern 2: JSON API Login

**HAR Characteristics:**
- POST to /api/auth or similar
- Content-Type: application/json
- JSON body with credentials

**LoliScript:**
```
REQUEST POST "https://api.example.com/auth/login"
  HEADER "Content-Type: application/json"
  HEADER "Accept: application/json"
  CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\"}"

PARSE "<SOURCE>" Json "$.access_token" -> VAR "TOKEN"
PARSE "<SOURCE>" Json "$.user.id" -> VAR "USERID"

KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<RESPONSECODE>" EqualTo "200"
    KEY "<SOURCE>" Contains "access_token"
  KEYCHAIN FAILURE OR
    KEY "<RESPONSECODE>" EqualTo "401"
    KEY "<SOURCE>" Contains "invalid"
```

### Pattern 3: Login with CSRF Token

**HAR Characteristics:**
- GET request first to retrieve form/token
- Token in HTML form or cookie
- POST includes the token

**LoliScript:**
```
# Step 1: Get login page and token
REQUEST GET "https://example.com/login"
  HEADER "User-Agent: Mozilla/5.0..."

PARSE "<SOURCE>" LR "csrf_token\" value=\"" "\"" -> VAR "CSRF"

# Step 2: Submit login with token
REQUEST POST "https://example.com/login"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  HEADER "User-Agent: Mozilla/5.0..."
  CONTENT "csrf_token=<CSRF>&username=<USER>&password=<PASS>"

KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "Welcome"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "Invalid"
```

### Pattern 4: OAuth / Bearer Token Flow

**HAR Characteristics:**
- POST to token endpoint
- Returns access_token
- Subsequent requests use Bearer header

**LoliScript:**
```
# Get access token
REQUEST POST "https://api.example.com/oauth/token"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  CONTENT "grant_type=password&username=<USER>&password=<PASS>&client_id=app123"

PARSE "<SOURCE>" Json "$.access_token" -> VAR "TOKEN"

# Use token for authenticated request
REQUEST GET "https://api.example.com/user/profile"
  HEADER "Authorization: Bearer <TOKEN>"

KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<RESPONSECODE>" EqualTo "200"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "invalid_grant"
```

### Pattern 5: Multi-Step Login (2FA)

**HAR Characteristics:**
- Initial login returns partial success
- Second request with OTP/code
- Final token after verification

**LoliScript:**
```
# Step 1: Initial login
REQUEST POST "https://example.com/api/login"
  HEADER "Content-Type: application/json"
  CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\"}"

PARSE "<SOURCE>" Json "$.session_id" -> VAR "SESSION"

# Check if 2FA required
IF "<SOURCE>" Contains "2fa_required"
  SET VAR "STATUS" "2FA_REQUIRED"
ELSE
  # Continue with profile fetch
  REQUEST GET "https://example.com/api/profile"
    HEADER "Authorization: Bearer <TOKEN>"
ENDIF

KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "profile"
  KEYCHAIN CUSTOM "2FA" OR
    KEY "<STATUS>" EqualTo "2FA_REQUIRED"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "invalid"
```

---

## Advanced Techniques

### Handling Dynamic Headers

**From HAR:**
```json
{"name": "X-Request-ID", "value": "uuid-here"}
```

**LoliScript (generate UUID):**
```
FUNCTION RandomString "?h?h?h?h?h?h?h?h-?h?h?h?h-?h?h?h?h-?h?h?h?h-?h?h?h?h?h?h?h?h?h?h?h?h" -> VAR "REQID"
REQUEST POST "https://example.com/api"
  HEADER "X-Request-ID: <REQID>"
```

### Handling Timestamps

**From HAR (Unix timestamp in body):**
```json
{"timestamp": 1699876543}
```

**LoliScript:**
```
FUNCTION CurrentUnixTime -> VAR "TIMESTAMP"
REQUEST POST "https://example.com/api"
  CONTENT "{\"timestamp\":<TIMESTAMP>}"
```

### Handling Signatures

**If HAR shows a signature header:**
```
FUNCTION Hash "<USER><PASS><SECRET>" SHA256 -> VAR "SIGNATURE"
REQUEST POST "https://example.com/api"
  HEADER "X-Signature: <SIGNATURE>"
```

### Handling Encoded Content

**Base64 encoded password:**
```
FUNCTION Base64Encode "<PASS>" -> VAR "PASSB64"
REQUEST POST "https://example.com/login"
  CONTENT "password=<PASSB64>"
```

### Cookie Chaining
When cookies from one request are needed in another:
```
# First request sets cookies automatically
REQUEST GET "https://example.com/init"

# Cookies are automatically included in subsequent requests
REQUEST POST "https://example.com/login"
  CONTENT "..."
```

---

## Troubleshooting

### Common Issues

#### 1. "Missing Headers" Errors
**Problem:** Server returns 403 or invalid response
**Solution:** Add more headers from the HAR file
```
HEADER "Accept: application/json, text/plain, */*"
HEADER "Accept-Language: en-US,en;q=0.9"
HEADER "Sec-Fetch-Dest: empty"
HEADER "Sec-Fetch-Mode: cors"
HEADER "Sec-Fetch-Site: same-origin"
```

#### 2. CSRF Token Not Found
**Problem:** Parse returns empty
**Solution:** Check the exact format in HAR
```
# Try different patterns
PARSE "<SOURCE>" LR "name=\"_token\" value=\"" "\""
PARSE "<SOURCE>" LR "csrf-token\" content=\"" "\""
PARSE "<SOURCE>" Regex "csrf[_-]?token[\"']?\\s*[:=]\\s*[\"']([^\"']+)"
```

#### 3. Redirect Issues
**Problem:** Ends up on wrong page
**Solution:** Control redirects
```
REQUEST POST "https://example.com/login"
  AUTOREDIRECT FALSE

# Check redirect location
PARSE "<HEADERS>" LR "Location: " "\n" -> VAR "REDIRECT"
```

#### 4. Encoding Issues
**Problem:** Special characters cause errors
**Solution:** Properly encode content
```
FUNCTION URLEncode "<PASS>" -> VAR "PASSENC"
CONTENT "password=<PASSENC>"
```

#### 5. Cookie Persistence
**Problem:** Cookies not being sent
**Solution:** Verify cookie handling
```
# Clear cookies first if needed
UTILITY ClearCookies

# Then perform login flow
REQUEST GET "https://example.com/login"
```

### Debugging Tips

1. **Check Response Codes:** Add `KEY "<RESPONSECODE>" EqualTo "200"` to verify
2. **Log Variables:** Use `SET CAP` to capture intermediate values
3. **Compare Headers:** Match HAR headers exactly
4. **Test Incrementally:** Build script one request at a time

---

## Quick Reference: HAR to LoliScript Mapping

| HAR Element | LoliScript |
|-------------|------------|
| `request.method` | `REQUEST <METHOD>` |
| `request.url` | `REQUEST ... "<URL>"` |
| `request.headers[].name/value` | `HEADER "<name>: <value>"` |
| `request.cookies` | `COOKIE "<name>=<value>"` |
| `request.postData.text` | `CONTENT "<body>"` |
| `response.status` | `<RESPONSECODE>` |
| `response.content.text` | `<SOURCE>` |
| `response.headers` | `<HEADERS>` |

---

## Example: Complete HAR to LoliScript Conversion

### Original HAR (simplified):
```json
{
  "log": {
    "entries": [
      {
        "request": {
          "method": "GET",
          "url": "https://mysite.com/login"
        },
        "response": {
          "content": {
            "text": "<input name='csrf' value='token123'>"
          }
        }
      },
      {
        "request": {
          "method": "POST",
          "url": "https://mysite.com/auth",
          "headers": [
            {"name": "Content-Type", "value": "application/x-www-form-urlencoded"}
          ],
          "postData": {
            "text": "email=test@test.com&password=pass123&csrf=token123"
          }
        },
        "response": {
          "content": {
            "text": "{\"success\": true, \"user\": {\"name\": \"John\"}}"
          }
        }
      }
    ]
  }
}
```

### Resulting LoliScript:
```
# Step 1: Get login page and CSRF token
REQUEST GET "https://mysite.com/login"
  HEADER "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
  HEADER "Accept: text/html,application/xhtml+xml"

PARSE "<SOURCE>" LR "name='csrf' value='" "'" -> VAR "CSRF"

# Step 2: Submit login
REQUEST POST "https://mysite.com/auth"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  HEADER "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
  HEADER "Origin: https://mysite.com"
  HEADER "Referer: https://mysite.com/login"
  CONTENT "email=<USER>&password=<PASS>&csrf=<CSRF>"

# Step 3: Parse response and capture data
PARSE "<SOURCE>" Json "$.user.name" -> CAP "Name"

# Step 4: Determine status
KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "\"success\": true"
    KEY "<SOURCE>" Contains "\"success\":true"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "\"success\": false"
    KEY "<SOURCE>" Contains "Invalid"
    KEY "<SOURCE>" Contains "error"
```

---

*This guide provides a systematic approach to converting HAR files into working LoliScript configurations for OpenBullet 1.*
