# LoliScript Syntax Reference Guide

## Overview
LoliScript is the scripting language used in OpenBullet 1 for automating web requests, data extraction, and workflow automation. It uses a block-based structure where each block performs a specific function.

## Basic Structure

LoliScript configurations are composed of **BLOCKS**, each starting with a block type identifier and containing configuration parameters.

### Block Format
```
BLOCK:BlockType
PARAMETER1:value1
PARAMETER2:value2
...
```

## Core Blocks

### 1. GET Block
Sends an HTTP GET request to a specified URL.

```
BLOCK:GET
URL:https://example.com/api/endpoint
HEADERS:Content-Type: application/json|User-Agent: Mozilla/5.0
COOKIES:session=abc123|token=xyz789
```

**Parameters:**
- `URL`: Target URL for the GET request
- `HEADERS`: Pipe-separated (`|`) list of header key-value pairs
- `COOKIES`: Pipe-separated list of cookie key-value pairs
- `TIMEOUT`: Request timeout in milliseconds (optional)

### 2. POST Block
Sends an HTTP POST request with data.

```
BLOCK:POST
URL:https://example.com/login
HEADERS:Content-Type: application/x-www-form-urlencoded
CONTENT:username={{USERNAME}}&password={{PASSWORD}}
COOKIES:session=abc123
```

**Parameters:**
- `URL`: Target URL for the POST request
- `HEADERS`: Pipe-separated list of headers
- `CONTENT`: Request body (supports variables with `{{VARIABLE}}`)
- `CONTENTTYPE`: Content type (optional, defaults to header value)
- `COOKIES`: Pipe-separated list of cookies
- `TIMEOUT`: Request timeout in milliseconds (optional)

### 3. PARSE Block
Extracts data from HTML or JSON responses using regex or JSONPath.

```
BLOCK:PARSE
SOURCE:{{RESPONSESOURCE}}
REGEX:<input type="hidden" name="token" value="([^"]+)"
DESTINATION:TOKEN
```

**Parameters:**
- `SOURCE`: Source variable (usually `{{RESPONSESOURCE}}` or `{{RESPONSEBODY}}`)
- `REGEX`: Regular expression pattern with capture groups
- `JSONPATH`: JSONPath expression for JSON parsing (alternative to REGEX)
- `DESTINATION`: Variable name to store extracted value
- `INDEX`: Index of match to extract (default: 0, first match)

### 4. SET Block
Sets a variable to a specific value.

```
BLOCK:SET
VARIABLE:USERNAME
VALUE:testuser
```

**Parameters:**
- `VARIABLE`: Name of the variable to set
- `VALUE`: Value to assign (supports variables: `{{OTHER_VAR}}`)

### 5. IF Block
Conditional logic based on variable values or response status.

```
BLOCK:IF
VARIABLE:{{RESPONSECODE}}
OPERATOR:EQUALS
VALUE:200
THEN:SUCCESS
ELSE:FAILURE
```

**Parameters:**
- `VARIABLE`: Variable to check
- `OPERATOR`: Comparison operator (`EQUALS`, `CONTAINS`, `NOT_EQUALS`, `GREATER_THAN`, `LESS_THAN`)
- `VALUE`: Value to compare against
- `THEN`: Block label to jump to if condition is true
- `ELSE`: Block label to jump to if condition is false (optional)

### 6. FUNCTION Block
Defines a reusable function.

```
BLOCK:FUNCTION
NAME:Login
PARAMETERS:USERNAME,PASSWORD
```

**Parameters:**
- `NAME`: Function name
- `PARAMETERS`: Comma-separated list of parameter names

### 7. CALL Block
Calls a previously defined function.

```
BLOCK:CALL
FUNCTION:Login
PARAMETERS:{{USERNAME}},{{PASSWORD}}
```

### 8. LABEL Block
Creates a jump point for flow control.

```
BLOCK:LABEL
NAME:SUCCESS
```

### 9. JUMP Block
Jumps to a specific label.

```
BLOCK:JUMP
LABEL:SUCCESS
```

### 10. SLEEP Block
Pauses execution for a specified duration.

```
BLOCK:SLEEP
TIME:2000
```

**Parameters:**
- `TIME`: Sleep duration in milliseconds

### 11. CAPTCHA Block
Handles CAPTCHA solving (requires external service).

```
BLOCK:CAPTCHA
TYPE:IMAGE
SOURCE:{{CAPTCHA_IMAGE_URL}}
DESTINATION:CAPTCHA_SOLUTION
```

### 12. COOKIE Block
Manages cookies from responses.

```
BLOCK:COOKIE
SOURCE:{{RESPONSECOOKIES}}
DESTINATION:COOKIE_STRING
```

## Variables

### Built-in Variables
- `{{RESPONSESOURCE}}`: Full response text
- `{{RESPONSEBODY}}`: Response body content
- `{{RESPONSECODE}}`: HTTP status code
- `{{RESPONSECOOKIES}}`: Response cookies
- `{{RESPONSEHEADERS}}`: Response headers
- `{{USERNAME}}`: Current username (from wordlist)
- `{{PASSWORD}}`: Current password (from wordlist)

### Custom Variables
Variables can be set using the SET block and referenced with `{{VARIABLE_NAME}}`.

## Advanced Features

### Variable Interpolation
Variables can be used in URLs, headers, and content:
```
URL:https://example.com/user/{{USERNAME}}/profile
CONTENT:token={{TOKEN}}&action=login
```

### Regex Groups
When using PARSE with REGEX, capture groups are numbered:
- First group: `{{DESTINATION}}`
- Additional groups: `{{DESTINATION_1}}`, `{{DESTINATION_2}}`, etc.

### JSON Parsing
For JSON responses, use JSONPATH:
```
BLOCK:PARSE
SOURCE:{{RESPONSEBODY}}
JSONPATH:$.data.token
DESTINATION:TOKEN
```

### Error Handling
Use IF blocks to check response codes:
```
BLOCK:IF
VARIABLE:{{RESPONSECODE}}
OPERATOR:NOT_EQUALS
VALUE:200
THEN:ERROR_HANDLER
```

## Best Practices

1. **Always check response codes** before parsing data
2. **Extract tokens/cookies** from initial requests before making authenticated requests
3. **Use functions** for reusable logic (login, data extraction)
4. **Handle errors gracefully** with IF blocks and labels
5. **Use meaningful variable names** for better readability
6. **Test each block individually** before combining them
7. **Log important values** using SET blocks for debugging

## Common Patterns

### Login Flow
```
BLOCK:GET
URL:https://example.com/login
DESTINATION:LOGIN_PAGE

BLOCK:PARSE
SOURCE:{{RESPONSESOURCE}}
REGEX:name="csrf_token" value="([^"]+)"
DESTINATION:CSRF_TOKEN

BLOCK:POST
URL:https://example.com/login
CONTENT:username={{USERNAME}}&password={{PASSWORD}}&csrf_token={{CSRF_TOKEN}}
DESTINATION:LOGIN_RESPONSE

BLOCK:IF
VARIABLE:{{RESPONSECODE}}
OPERATOR:EQUALS
VALUE:200
THEN:CHECK_SUCCESS
ELSE:LOGIN_FAILED
```

### Session Management
```
BLOCK:COOKIE
SOURCE:{{RESPONSECOOKIES}}
DESTINATION:SESSION_COOKIES

BLOCK:GET
URL:https://example.com/dashboard
COOKIES:{{SESSION_COOKIES}}
```

## Notes

- Blocks are executed sequentially unless redirected by JUMP or IF blocks
- Variable names are case-sensitive
- Headers and cookies use pipe (`|`) separator
- URL encoding may be required for special characters in POST data
- Always respect rate limits and terms of service when automating requests
