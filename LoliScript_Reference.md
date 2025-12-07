# LoliScript Complete Reference Guide for OpenBullet 1

## Table of Contents
1. [Introduction](#introduction)
2. [Basic Syntax Rules](#basic-syntax-rules)
3. [Variables](#variables)
4. [Data Types](#data-types)
5. [Comments](#comments)
6. [Block Overview](#block-overview)
7. [Request Blocks](#request-blocks)
8. [Parse Blocks](#parse-blocks)
9. [KeyCheck Block](#keycheck-block)
10. [Utility Blocks](#utility-blocks)
11. [Flow Control](#flow-control)
12. [Functions](#functions)
13. [Built-in Variables](#built-in-variables)
14. [Best Practices](#best-practices)

---

## Introduction

LoliScript is a domain-specific scripting language used in OpenBullet 1 for creating automated web request configurations. It allows you to:

- Send HTTP/HTTPS requests (GET, POST, PUT, DELETE, etc.)
- Parse responses using various methods (Regex, JSON, CSS selectors, etc.)
- Implement conditional logic for success/failure detection
- Manipulate strings and data
- Handle cookies, headers, and sessions

---

## Basic Syntax Rules

### General Structure
- Each command/block occupies its own line
- Commands are case-insensitive (but values are case-sensitive)
- Whitespace is used for readability but isn't strictly required
- Strings are enclosed in double quotes `"like this"`
- Variables are referenced using angle brackets `<VARIABLE>`

### Line Continuation
Long lines can be continued by ensuring proper block structure.

### Example Basic Script
```
REQUEST GET "https://example.com/login"
  HEADER "User-Agent: Mozilla/5.0"
  HEADER "Accept: text/html"

PARSE "<SOURCE>" LR "csrf_token\" value=\"" "\"" -> VAR "CSRF"

REQUEST POST "https://example.com/auth"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  CONTENT "username=<USER>&password=<PASS>&token=<CSRF>"

KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "Welcome"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "Invalid"
```

---

## Variables

### Variable Types
1. **Input Variables** (from wordlist):
   - `<USER>` - First field from wordlist (username)
   - `<PASS>` - Second field from wordlist (password)
   - `<DATA>` - Raw data line
   - Custom fields based on wordlist type

2. **System Variables**:
   - `<SOURCE>` - Response body from last request
   - `<COOKIES>` - Current cookies
   - `<HEADERS>` - Response headers
   - `<RESPONSECODE>` - HTTP status code
   - `<ADDRESS>` - Final URL after redirects

3. **Custom Variables**:
   - Created using `SET` or `PARSE` blocks
   - Referenced as `<VARNAME>`

### Variable Declaration
```
SET VAR "MyVariable" "SomeValue"
SET VAR "Counter" "0"
```

### Variable Operations
```
# String operations
SET VAR "Combined" "<USER>:<PASS>"

# Using functions
FUNCTION Constant "Hello World" -> VAR "Greeting"
```

---

## Data Types

LoliScript primarily works with strings but can handle:

| Type | Description | Example |
|------|-------------|---------|
| String | Text data | `"hello"` |
| Integer | Whole numbers | `123` |
| Float | Decimal numbers | `3.14` |
| Boolean | True/False | Used in conditions |
| List | Array of values | `["a","b","c"]` |
| Dictionary | Key-value pairs | For JSON parsing |

---

## Comments

```
# This is a single-line comment
// This is also a comment

/* 
   This would be a multi-line comment
   if supported - check your OB version
*/
```

---

## Block Overview

### Core Blocks

| Block | Purpose |
|-------|---------|
| REQUEST | Send HTTP requests |
| PARSE | Extract data from responses |
| KEYCHECK | Determine success/failure/custom status |
| SET | Set/modify variables |
| FUNCTION | Perform string/data operations |
| IF/ELSE/ENDIF | Conditional execution |
| WHILE/ENDWHILE | Loop execution |
| UTILITY | Various utility operations |
| CAPTCHA | Handle CAPTCHA solving |
| RECAPTCHA | Handle reCAPTCHA specifically |
| BYPASS | Cloudflare and other bypasses |
| TCP | Raw TCP connections |

---

## Request Blocks

### GET Request
```
REQUEST GET "https://example.com/page"
  HEADER "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
  HEADER "Accept: text/html,application/xhtml+xml"
  HEADER "Accept-Language: en-US,en;q=0.9"
  COOKIE "session=abc123"
```

### POST Request (Form Data)
```
REQUEST POST "https://example.com/login"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  HEADER "User-Agent: Mozilla/5.0"
  CONTENT "username=<USER>&password=<PASS>"
```

### POST Request (JSON)
```
REQUEST POST "https://api.example.com/auth"
  HEADER "Content-Type: application/json"
  HEADER "Accept: application/json"
  CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\"}"
```

### POST Request (Multipart)
```
REQUEST POST "https://example.com/upload" MULTIPART
  HEADER "User-Agent: Mozilla/5.0"
  CONTENT "field1=value1"
  CONTENT "field2=value2"
```

### Request Options
```
REQUEST GET "https://example.com" 
  HEADER "..."
  AUTOREDIRECT TRUE       # Follow redirects automatically
  READRESPONSECONTENT TRUE # Read response body
  ENCODECONTENTS FALSE    # Don't URL-encode content
  TIMEOUT 60000           # Timeout in milliseconds
```

### All HTTP Methods
- `GET` - Retrieve data
- `POST` - Submit data
- `PUT` - Update data
- `DELETE` - Remove data
- `PATCH` - Partial update
- `HEAD` - Get headers only
- `OPTIONS` - Get allowed methods

---

## Parse Blocks

### Left-Right (LR) Parsing
Extract text between two delimiters:
```
PARSE "<SOURCE>" LR "token\":\"" "\"" -> VAR "TOKEN"
# Extracts: abc123 from {"token":"abc123"}

# With prefix/suffix options
PARSE "<SOURCE>" LR "id=" "&" -> VAR "ID" Prefix "[" Suffix "]"
```

### Regular Expression (Regex) Parsing
```
PARSE "<SOURCE>" Regex "email\":\"([^\"]+)\"" -> VAR "EMAIL"

# Multiple captures
PARSE "<SOURCE>" Regex "name\":\"(\\w+)\",\"age\":\"(\\d+)\"" -> VAR "FULLMATCH"
```

### CSS Selector Parsing
```
PARSE "<SOURCE>" CSS "input[name='csrf']" "value" -> VAR "CSRF"
PARSE "<SOURCE>" CSS "div.user-info span.name" "innerText" -> VAR "NAME"
PARSE "<SOURCE>" CSS "#balance" "innerText" -> VAR "BALANCE"
```

### JSON Parsing
```
PARSE "<SOURCE>" Json "$.data.user.email" -> VAR "EMAIL"
PARSE "<SOURCE>" Json "$.token" -> VAR "TOKEN"
PARSE "<SOURCE>" Json "$.results[0].id" -> VAR "FIRST_ID"
PARSE "<SOURCE>" Json "$.items[*].name" -> LIST "ALL_NAMES"
```

### Parse Options
```
PARSE "<SOURCE>" LR "start" "end" -> VAR "RESULT"
  Recursive FALSE           # Parse all occurrences
  EncodeOutput FALSE        # URL-encode result
  CreateEmpty TRUE          # Create empty var if not found
  UseRegexLR FALSE          # Use regex for LR delimiters
```

---

## KeyCheck Block

The KEYCHECK block determines the final status of a configuration run.

### Basic Structure
```
KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "Welcome"
    KEY "<SOURCE>" Contains "Dashboard"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "Invalid"
    KEY "<SOURCE>" Contains "Wrong password"
  KEYCHAIN CUSTOM "2FA" OR
    KEY "<SOURCE>" Contains "verification code"
  KEYCHAIN BAN OR
    KEY "<RESPONSECODE>" EqualTo "403"
    KEY "<RESPONSECODE>" EqualTo "429"
  KEYCHAIN RETRY OR
    KEY "<RESPONSECODE>" EqualTo "503"
```

### Key Conditions

| Condition | Description | Example |
|-----------|-------------|---------|
| `Contains` | String contains value | `KEY "<SOURCE>" Contains "success"` |
| `DoesNotContain` | String doesn't contain | `KEY "<SOURCE>" DoesNotContain "error"` |
| `EqualTo` | Exact match | `KEY "<RESPONSECODE>" EqualTo "200"` |
| `NotEqualTo` | Not exact match | `KEY "<RESPONSECODE>" NotEqualTo "401"` |
| `GreaterThan` | Numeric greater | `KEY "<VAR>" GreaterThan "100"` |
| `LessThan` | Numeric less | `KEY "<VAR>" LessThan "0"` |
| `MatchesRegex` | Regex match | `KEY "<SOURCE>" MatchesRegex "token=[a-f0-9]+"` |
| `DoesNotMatchRegex` | No regex match | `KEY "<SOURCE>" DoesNotMatchRegex "error"` |

### Keychain Logic
- `OR` - Any key in chain matches = chain matches
- `AND` - All keys must match = chain matches

```
KEYCHAIN SUCCESS AND
  KEY "<RESPONSECODE>" EqualTo "200"
  KEY "<SOURCE>" Contains "authenticated"
```

---

## Utility Blocks

### SET Block
```
SET VAR "Username" "<USER>"
SET VAR "FullCreds" "<USER>:<PASS>"
SET CAP "CapturedData" "<EMAIL>|<BALANCE>"
```

### FUNCTION Block

#### String Functions
```
FUNCTION Constant "Hello" -> VAR "Greeting"
FUNCTION Base64Encode "<DATA>" -> VAR "Encoded"
FUNCTION Base64Decode "<ENCODED>" -> VAR "Decoded"
FUNCTION URLEncode "<STRING>" -> VAR "Encoded"
FUNCTION URLDecode "<STRING>" -> VAR "Decoded"
FUNCTION Hash "<DATA>" MD5 -> VAR "Hash"
FUNCTION Hash "<DATA>" SHA1 -> VAR "Hash"
FUNCTION Hash "<DATA>" SHA256 -> VAR "Hash"
FUNCTION Hash "<DATA>" SHA512 -> VAR "Hash"
FUNCTION Length "<STRING>" -> VAR "Len"
FUNCTION ToLower "<STRING>" -> VAR "Lower"
FUNCTION ToUpper "<STRING>" -> VAR "Upper"
FUNCTION Replace "<STRING>" "old" "new" -> VAR "Replaced"
FUNCTION Substring "<STRING>" 0 5 -> VAR "Sub"
FUNCTION RegexMatch "<STRING>" "pattern" -> VAR "Match"
FUNCTION Trim "<STRING>" -> VAR "Trimmed"
FUNCTION Split "<STRING>" "," -> LIST "Parts"
FUNCTION Join "<LIST>" "," -> VAR "Joined"
FUNCTION RandomString "?l?l?l?d?d?d" -> VAR "Random"
# ?l = lowercase, ?u = uppercase, ?d = digit, ?s = symbol
FUNCTION RandomNum 1 100 -> VAR "RandNum"
FUNCTION CurrentUnixTime -> VAR "Timestamp"
FUNCTION UnixToDate "<TIMESTAMP>" "yyyy-MM-dd" -> VAR "Date"
FUNCTION HMAC "<DATA>" "<KEY>" SHA256 -> VAR "Signature"
```

### UTILITY Block
```
UTILITY File "path/to/file.txt" READ -> VAR "Content"
UTILITY File "path/to/file.txt" WRITE "<DATA>"
UTILITY File "path/to/file.txt" APPEND "<DATA>"
UTILITY Delay 1000  # Milliseconds
UTILITY ClearCookies
UTILITY EXECUTE "cmd" "/c echo hello" -> VAR "Output"
```

---

## Flow Control

### IF/ELSE/ENDIF
```
IF "<RESPONSECODE>" EqualTo "200"
  PARSE "<SOURCE>" Json "$.token" -> VAR "TOKEN"
  REQUEST GET "https://api.example.com/user?token=<TOKEN>"
ELSE
  SET VAR "STATUS" "Failed"
ENDIF
```

### Nested Conditions
```
IF "<RESPONSECODE>" EqualTo "200"
  IF "<SOURCE>" Contains "2fa_required"
    SET VAR "STATUS" "2FA"
  ELSE
    SET VAR "STATUS" "Success"
  ENDIF
ENDIF
```

### WHILE Loop
```
SET VAR "Counter" "0"
WHILE "<Counter>" LessThan "5"
  REQUEST GET "https://api.example.com/check"
  FUNCTION Compute "<Counter>" + "1" -> VAR "Counter"
  UTILITY Delay 1000
ENDWHILE
```

---

## Functions

### Mathematical Operations
```
FUNCTION Compute "<VAR1>" + "<VAR2>" -> VAR "Sum"
FUNCTION Compute "<VAR1>" - "<VAR2>" -> VAR "Diff"
FUNCTION Compute "<VAR1>" * "<VAR2>" -> VAR "Product"
FUNCTION Compute "<VAR1>" / "<VAR2>" -> VAR "Quotient"
FUNCTION Compute "<VAR1>" % "<VAR2>" -> VAR "Remainder"
FUNCTION Compute "<VAR1>" ^ "2" -> VAR "Squared"
```

### List Operations
```
FUNCTION ListCount "<LIST>" -> VAR "Count"
FUNCTION ListGet "<LIST>" 0 -> VAR "FirstItem"
FUNCTION ListAdd "<LIST>" "newitem" -> LIST "UpdatedList"
FUNCTION ListRemove "<LIST>" 0 -> LIST "UpdatedList"
FUNCTION ListContains "<LIST>" "item" -> VAR "Exists"  # Returns True/False
```

---

## Built-in Variables

| Variable | Description |
|----------|-------------|
| `<USER>` | Username from wordlist |
| `<PASS>` | Password from wordlist |
| `<DATA>` | Full data line |
| `<SOURCE>` | Last response body |
| `<COOKIES>` | All cookies as string |
| `<HEADERS>` | Response headers |
| `<RESPONSECODE>` | HTTP status code |
| `<ADDRESS>` | Final URL (after redirects) |
| `<BOTNUM>` | Current bot number |
| `<PROXY>` | Current proxy |

---

## Best Practices

### 1. Always Use Realistic Headers
```
REQUEST GET "https://example.com"
  HEADER "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
  HEADER "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
  HEADER "Accept-Language: en-US,en;q=0.5"
  HEADER "Accept-Encoding: gzip, deflate, br"
  HEADER "Connection: keep-alive"
```

### 2. Handle CSRF Tokens
```
# Step 1: Get the login page and extract token
REQUEST GET "https://example.com/login"
PARSE "<SOURCE>" LR "csrf_token\" value=\"" "\"" -> VAR "CSRF"

# Step 2: Use token in login request
REQUEST POST "https://example.com/login"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  CONTENT "csrf=<CSRF>&username=<USER>&password=<PASS>"
```

### 3. Proper Error Handling
```
KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "Welcome"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "Invalid"
  KEYCHAIN RETRY OR
    KEY "<RESPONSECODE>" EqualTo "429"
    KEY "<RESPONSECODE>" EqualTo "503"
  KEYCHAIN BAN OR
    KEY "<SOURCE>" Contains "blocked"
    KEY "<RESPONSECODE>" EqualTo "403"
```

### 4. Capture Important Data
```
# Capture on success
IF "<SOURCE>" Contains "Welcome"
  PARSE "<SOURCE>" LR "Email: " "<" -> CAP "Email"
  PARSE "<SOURCE>" LR "Balance: $" "<" -> CAP "Balance"
ENDIF
```

### 5. Use Delays When Needed
```
REQUEST POST "https://example.com/login"
  ...
UTILITY Delay 2000  # Wait 2 seconds between requests
REQUEST GET "https://example.com/dashboard"
```

---

## Common Patterns

### Login Flow Template
```
# Get login page (for cookies/tokens)
REQUEST GET "https://example.com/login"
  HEADER "User-Agent: Mozilla/5.0..."

# Extract CSRF if present
PARSE "<SOURCE>" LR "csrf\" value=\"" "\"" -> VAR "CSRF"

# Submit login
REQUEST POST "https://example.com/login"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  CONTENT "username=<USER>&password=<PASS>&csrf=<CSRF>"

# Check result
KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "Dashboard"
    KEY "<ADDRESS>" Contains "/home"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "incorrect"
```

### API Authentication Template
```
REQUEST POST "https://api.example.com/v1/auth/login"
  HEADER "Content-Type: application/json"
  HEADER "Accept: application/json"
  CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\"}"

PARSE "<SOURCE>" Json "$.access_token" -> VAR "TOKEN"
PARSE "<SOURCE>" Json "$.user.id" -> VAR "USERID"

REQUEST GET "https://api.example.com/v1/user/<USERID>"
  HEADER "Authorization: Bearer <TOKEN>"

KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<RESPONSECODE>" EqualTo "200"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "unauthorized"
```

---

## Debugging Tips

1. **Check Response Codes**: Always verify `<RESPONSECODE>` is what you expect
2. **Log Variables**: Use SET CAP to capture intermediate values for debugging
3. **Test Parsing**: Verify parse blocks are extracting correct data
4. **Validate Headers**: Ensure required headers match browser behavior
5. **Cookie Management**: Make sure cookies are being set/sent correctly

---

*This reference covers the core LoliScript syntax for OpenBullet 1. For the most up-to-date information, consult the official OpenBullet documentation and community resources.*
