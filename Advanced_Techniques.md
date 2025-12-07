# Advanced LoliScript Techniques

This guide covers advanced techniques for creating sophisticated LoliScript configurations in OpenBullet 1.

---

## Table of Contents
1. [Dynamic Value Generation](#dynamic-value-generation)
2. [Signature and Hash Generation](#signature-and-hash-generation)
3. [Complex Parsing Patterns](#complex-parsing-patterns)
4. [Multi-Request Flows](#multi-request-flows)
5. [Error Recovery](#error-recovery)
6. [Session Management](#session-management)
7. [API Authentication Patterns](#api-authentication-patterns)
8. [Data Capture Strategies](#data-capture-strategies)
9. [Performance Optimization](#performance-optimization)
10. [Debugging Techniques](#debugging-techniques)

---

## Dynamic Value Generation

### Generating UUIDs
```
# Generate UUID v4 format
FUNCTION RandomString "?h?h?h?h?h?h?h?h-?h?h?h?h-4?h?h?h-?h?h?h?h-?h?h?h?h?h?h?h?h?h?h?h?h" -> VAR "UUID"

REQUEST POST "https://api.example.com/auth"
  HEADER "X-Request-ID: <UUID>"
  CONTENT "..."
```

### Timestamps
```
# Current Unix timestamp
FUNCTION CurrentUnixTime -> VAR "TIMESTAMP"

# Timestamp in milliseconds
FUNCTION CurrentUnixTime -> VAR "TS_SEC"
FUNCTION Compute "<TS_SEC>" * "1000" -> VAR "TIMESTAMP_MS"

# Formatted date
FUNCTION CurrentDate "yyyy-MM-dd'T'HH:mm:ss.SSS'Z'" -> VAR "ISO_DATE"
```

### Random Device IDs
```
# Android-style device ID
FUNCTION RandomString "?h?h?h?h?h?h?h?h?h?h?h?h?h?h?h?h" -> VAR "ANDROID_ID"

# iOS-style device ID  
FUNCTION RandomString "?u?u?u?u?u?u?u?u-?u?u?u?u-?u?u?u?u-?u?u?u?u-?u?u?u?u?u?u?u?u?u?u?u?u" -> VAR "IOS_ID"
```

---

## Signature and Hash Generation

### Basic Hash Signatures
```
# MD5 hash
FUNCTION Hash "<USER><PASS>" MD5 -> VAR "HASH"

# SHA256 hash
FUNCTION Hash "<DATA>" SHA256 -> VAR "SIGNATURE"
```

### HMAC Signatures
```
# HMAC-SHA256
SET VAR "SECRET_KEY" "your_api_secret"
SET VAR "MESSAGE" "<USER>:<TIMESTAMP>"
FUNCTION HMAC "<MESSAGE>" "<SECRET_KEY>" SHA256 -> VAR "SIGNATURE"

REQUEST POST "https://api.example.com/auth"
  HEADER "X-Signature: <SIGNATURE>"
  HEADER "X-Timestamp: <TIMESTAMP>"
  CONTENT "{\"username\":\"<USER>\"}"
```

### Signed Request Body
```
# Create payload
SET VAR "PAYLOAD" "{\"email\":\"<USER>\",\"password\":\"<PASS>\",\"timestamp\":<TIMESTAMP>}"

# Sign payload
FUNCTION Hash "<PAYLOAD><SECRET>" SHA256 -> VAR "SIG"

REQUEST POST "https://api.example.com/login"
  HEADER "Content-Type: application/json"
  HEADER "X-Signature: <SIG>"
  CONTENT "<PAYLOAD>"
```

### Password Hashing
```
# MD5 hashed password
FUNCTION Hash "<PASS>" MD5 -> VAR "PASS_MD5"

REQUEST POST "https://example.com/login"
  CONTENT "user=<USER>&pass=<PASS_MD5>"

# SHA256 hashed password
FUNCTION Hash "<PASS>" SHA256 -> VAR "PASS_SHA"

# Salted hash
SET VAR "SALT" "static_salt_value"
FUNCTION Hash "<PASS><SALT>" SHA256 -> VAR "PASS_SALTED"
```

---

## Complex Parsing Patterns

### Nested JSON Extraction
```
# Multi-level nesting
PARSE "<SOURCE>" Json "$.data.user.profile.email" -> VAR "EMAIL"
PARSE "<SOURCE>" Json "$.data.user.subscription.plan.name" -> VAR "PLAN"

# Array with index
PARSE "<SOURCE>" Json "$.items[0].attributes.value" -> VAR "FIRST_VALUE"

# All items in array
PARSE "<SOURCE>" Json "$.items[*].id" -> LIST "ALL_IDS"
```

### Regex Lookahead/Lookbehind
```
# Positive lookbehind
PARSE "<SOURCE>" Regex "(?<=token\":\")(.*?)(?=\")" -> VAR "TOKEN"

# Positive lookahead
PARSE "<SOURCE>" Regex "balance:([0-9.]+)(?=</span>)" -> VAR "BALANCE"

# Combined
PARSE "<SOURCE>" Regex "(?<=data-id=\")\\d+(?=\")" -> VAR "DATA_ID"
```

### Multi-Match Parsing
```
# Get all matches
PARSE "<SOURCE>" LR "href=\"/item/" "\"" -> LIST "ALL_ITEMS" Recursive TRUE

# Process first item
FUNCTION ListGet "<ALL_ITEMS>" 0 -> VAR "FIRST_ITEM"
```

### Complex HTML Extraction
```
# Extract from script tag
PARSE "<SOURCE>" LR "window.config = " ";" -> VAR "CONFIG_JSON"
PARSE "<CONFIG_JSON>" Json "$.apiKey" -> VAR "API_KEY"

# Extract from data attribute
PARSE "<SOURCE>" CSS "div[data-user-id]" "data-user-id" -> VAR "USER_ID"

# Multi-attribute extraction
PARSE "<SOURCE>" CSS "form#login" "action" -> VAR "LOGIN_URL"
PARSE "<SOURCE>" CSS "form#login input[name='token']" "value" -> VAR "TOKEN"
```

---

## Multi-Request Flows

### Username-First Login
```
# Step 1: Check if username exists
REQUEST POST "https://api.example.com/check-user"
  HEADER "Content-Type: application/json"
  CONTENT "{\"email\":\"<USER>\"}"

PARSE "<SOURCE>" Json "$.exists" -> VAR "USER_EXISTS"
PARSE "<SOURCE>" Json "$.flow_id" -> VAR "FLOW_ID"

IF "<USER_EXISTS>" EqualTo "true"
  # Step 2: Submit password
  REQUEST POST "https://api.example.com/authenticate"
    HEADER "Content-Type: application/json"
    CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\",\"flow_id\":\"<FLOW_ID>\"}"
ENDIF
```

### Token Refresh Flow
```
# Try main request
REQUEST GET "https://api.example.com/user"
  HEADER "Authorization: Bearer <ACCESS_TOKEN>"

IF "<RESPONSECODE>" EqualTo "401"
  # Refresh token
  REQUEST POST "https://api.example.com/refresh"
    HEADER "Content-Type: application/json"
    CONTENT "{\"refresh_token\":\"<REFRESH_TOKEN>\"}"
  
  PARSE "<SOURCE>" Json "$.access_token" -> VAR "ACCESS_TOKEN"
  
  # Retry original request
  REQUEST GET "https://api.example.com/user"
    HEADER "Authorization: Bearer <ACCESS_TOKEN>"
ENDIF
```

### Cookie-Based Session
```
# Get initial cookies
REQUEST GET "https://example.com/login"

# Login (cookies auto-included)
REQUEST POST "https://example.com/login"
  CONTENT "user=<USER>&pass=<PASS>"

# Access protected page (cookies maintained)
REQUEST GET "https://example.com/dashboard"
```

---

## Error Recovery

### Retry on Failure
```
SET VAR "ATTEMPTS" "0"
SET VAR "SUCCESS" "false"

WHILE "<SUCCESS>" EqualTo "false"
  IF "<ATTEMPTS>" GreaterThan "3"
    # Max retries exceeded
    SET VAR "SUCCESS" "error"
  ELSE
    REQUEST POST "https://api.example.com/login"
      CONTENT "{\"user\":\"<USER>\",\"pass\":\"<PASS>\"}"
    
    IF "<RESPONSECODE>" EqualTo "200"
      SET VAR "SUCCESS" "true"
    ELSE
      FUNCTION Compute "<ATTEMPTS>" + "1" -> VAR "ATTEMPTS"
      UTILITY Delay 2000
    ENDIF
  ENDIF
ENDWHILE
```

### Handle Different Error Types
```
IF "<RESPONSECODE>" EqualTo "429"
  # Rate limited - wait and retry
  UTILITY Delay 5000
  REQUEST POST "https://api.example.com/login"
    CONTENT "..."
ENDIF

IF "<RESPONSECODE>" EqualTo "503"
  # Service unavailable
  UTILITY Delay 3000
ENDIF
```

---

## Session Management

### Extract and Use Session Token
```
# Login request
REQUEST POST "https://example.com/login"
  CONTENT "user=<USER>&pass=<PASS>"

# Extract session from cookie header
PARSE "<HEADERS>" LR "Set-Cookie: session=" ";" -> VAR "SESSION"

# Use in subsequent requests
REQUEST GET "https://example.com/api/data"
  COOKIE "session=<SESSION>"
```

### Handle Session Expiry
```
REQUEST GET "https://api.example.com/data"
  HEADER "Authorization: Bearer <TOKEN>"

IF "<SOURCE>" Contains "token_expired"
  # Re-authenticate
  REQUEST POST "https://api.example.com/login"
    CONTENT "{\"user\":\"<USER>\",\"pass\":\"<PASS>\"}"
  
  PARSE "<SOURCE>" Json "$.token" -> VAR "TOKEN"
  
  # Retry
  REQUEST GET "https://api.example.com/data"
    HEADER "Authorization: Bearer <TOKEN>"
ENDIF
```

---

## API Authentication Patterns

### Basic Authentication
```
# Encode credentials
SET VAR "CREDS" "<USER>:<PASS>"
FUNCTION Base64Encode "<CREDS>" -> VAR "AUTH"

REQUEST GET "https://api.example.com/user"
  HEADER "Authorization: Basic <AUTH>"
```

### API Key Authentication
```
REQUEST GET "https://api.example.com/data"
  HEADER "X-API-Key: YOUR_API_KEY"
  HEADER "X-Client-ID: <USER>"
```

### JWT Token Flow
```
# Get JWT token
REQUEST POST "https://api.example.com/auth/token"
  HEADER "Content-Type: application/json"
  CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\"}"

PARSE "<SOURCE>" Json "$.access_token" -> VAR "JWT"

# Use JWT
REQUEST GET "https://api.example.com/protected"
  HEADER "Authorization: Bearer <JWT>"
```

### OAuth Client Credentials
```
SET VAR "CREDS" "client_id:client_secret"
FUNCTION Base64Encode "<CREDS>" -> VAR "CLIENT_AUTH"

REQUEST POST "https://auth.example.com/token"
  HEADER "Authorization: Basic <CLIENT_AUTH>"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  CONTENT "grant_type=password&username=<USER>&password=<PASS>"
```

---

## Data Capture Strategies

### Conditional Capture
```
# Only capture on success
IF "<SOURCE>" Contains "\"success\":true"
  PARSE "<SOURCE>" Json "$.user.email" -> CAP "Email"
  PARSE "<SOURCE>" Json "$.user.name" -> CAP "Name"
  PARSE "<SOURCE>" Json "$.subscription.plan" -> CAP "Plan"
  PARSE "<SOURCE>" Json "$.wallet.balance" -> CAP "Balance"
ENDIF
```

### Formatted Capture
```
# Capture with formatting
PARSE "<SOURCE>" Json "$.balance" -> VAR "BALANCE"
SET CAP "Balance" "$<BALANCE>"

# Combined capture
SET CAP "FullInfo" "<EMAIL> | <NAME> | $<BALANCE>"
```

### Capture from Multiple Requests
```
# Login
REQUEST POST "https://api.example.com/login"
  CONTENT "..."
PARSE "<SOURCE>" Json "$.token" -> VAR "TOKEN"

# Get profile
REQUEST GET "https://api.example.com/profile"
  HEADER "Authorization: Bearer <TOKEN>"
PARSE "<SOURCE>" Json "$.email" -> CAP "Email"

# Get balance
REQUEST GET "https://api.example.com/wallet"
  HEADER "Authorization: Bearer <TOKEN>"
PARSE "<SOURCE>" Json "$.balance" -> CAP "Balance"
```

---

## Performance Optimization

### Minimize Requests
```
# Combine data in single request when possible
REQUEST GET "https://api.example.com/user?include=profile,wallet,subscription"
  HEADER "Authorization: Bearer <TOKEN>"

PARSE "<SOURCE>" Json "$.profile.email" -> CAP "Email"
PARSE "<SOURCE>" Json "$.wallet.balance" -> CAP "Balance"
PARSE "<SOURCE>" Json "$.subscription.plan" -> CAP "Plan"
```

### Skip Unnecessary Steps
```
# Skip initial GET if no CSRF needed
REQUEST POST "https://api.example.com/login"
  HEADER "Content-Type: application/json"
  CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\"}"
```

### Early Exit on Failure
```
REQUEST POST "https://api.example.com/check-user"
  CONTENT "{\"email\":\"<USER>\"}"

# Exit early if user doesn't exist
IF "<SOURCE>" Contains "user_not_found"
  # This will trigger FAILURE keycheck
ELSE
  # Continue with password
  REQUEST POST "https://api.example.com/login"
    CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\"}"
ENDIF
```

---

## Debugging Techniques

### Capture Intermediate Values
```
# Capture response for debugging
SET CAP "DEBUG_RESPONSE" "<SOURCE>"
SET CAP "DEBUG_CODE" "<RESPONSECODE>"
SET CAP "DEBUG_HEADERS" "<HEADERS>"
```

### Log Token Values
```
PARSE "<SOURCE>" LR "token\":\"" "\"" -> VAR "TOKEN"
SET CAP "DEBUG_TOKEN" "Token: <TOKEN>"
```

### Verify Parse Success
```
PARSE "<SOURCE>" Json "$.csrf" -> VAR "CSRF"

IF "<CSRF>" EqualTo ""
  SET CAP "ERROR" "CSRF parse failed"
ELSE
  SET CAP "DEBUG" "CSRF: <CSRF>"
ENDIF
```

### Step-by-Step Verification
```
# Step 1
REQUEST GET "https://example.com/login"
SET CAP "STEP1_CODE" "<RESPONSECODE>"

IF "<RESPONSECODE>" EqualTo "200"
  PARSE "<SOURCE>" LR "csrf\" value=\"" "\"" -> VAR "CSRF"
  SET CAP "STEP1_CSRF" "<CSRF>"
  
  # Step 2
  REQUEST POST "https://example.com/login"
    CONTENT "csrf=<CSRF>&user=<USER>&pass=<PASS>"
  SET CAP "STEP2_CODE" "<RESPONSECODE>"
ENDIF
```

---

## Complex KeyCheck Patterns

### Weighted Priority
```
KEYCHECK
  # Check ban first (highest priority)
  KEYCHAIN BAN OR
    KEY "<RESPONSECODE>" EqualTo "403"
    KEY "<SOURCE>" Contains "account_suspended"
  
  # Check 2FA before success
  KEYCHAIN CUSTOM "2FA" OR
    KEY "<SOURCE>" Contains "mfa_required"
  
  # Check success
  KEYCHAIN SUCCESS AND
    KEY "<RESPONSECODE>" EqualTo "200"
    KEY "<SOURCE>" Contains "access_token"
  
  # Check failure
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "invalid"
    KEY "<RESPONSECODE>" EqualTo "401"
  
  # Retry as fallback
  KEYCHAIN RETRY OR
    KEY "<RESPONSECODE>" EqualTo "500"
    KEY "<RESPONSECODE>" EqualTo "502"
    KEY "<RESPONSECODE>" EqualTo "503"
```

### Combination Conditions
```
KEYCHECK
  # Must match ALL conditions
  KEYCHAIN SUCCESS AND
    KEY "<RESPONSECODE>" EqualTo "200"
    KEY "<SOURCE>" Contains "success"
    KEY "<SOURCE>" DoesNotContain "pending"
    KEY "<SOURCE>" DoesNotContain "verification"
```

---

*These advanced techniques will help you create robust and efficient LoliScript configurations for complex authentication scenarios.*
