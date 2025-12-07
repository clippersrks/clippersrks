# LoliScript Blocks - Detailed Documentation

This document provides in-depth documentation for each LoliScript block type used in OpenBullet 1.

---

## Table of Contents
1. [REQUEST Block](#request-block)
2. [PARSE Block](#parse-block)
3. [KEYCHECK Block](#keycheck-block)
4. [SET Block](#set-block)
5. [FUNCTION Block](#function-block)
6. [IF/ELSE/ENDIF Block](#ifelse-endif-block)
7. [WHILE/ENDWHILE Block](#whileendwhile-block)
8. [UTILITY Block](#utility-block)
9. [CAPTCHA Block](#captcha-block)
10. [RECAPTCHA Block](#recaptcha-block)
11. [BYPASS Block](#bypass-block)
12. [TCP Block](#tcp-block)

---

## REQUEST Block

The REQUEST block is the most fundamental block in LoliScript. It sends HTTP requests to target servers.

### Syntax
```
REQUEST <METHOD> "<URL>"
  [HEADER "<HeaderName>: <HeaderValue>"]
  [COOKIE "<CookieName>=<CookieValue>"]
  [CONTENT "<RequestBody>"]
  [Options...]
```

### HTTP Methods
| Method | Usage |
|--------|-------|
| GET | Retrieve resources, no body |
| POST | Submit data (forms, JSON, etc.) |
| PUT | Update/create resource |
| DELETE | Remove resource |
| PATCH | Partial update |
| HEAD | Get headers only |
| OPTIONS | Get allowed methods |

### Headers
Headers are specified one per line after the REQUEST line:

```
REQUEST GET "https://example.com"
  HEADER "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
  HEADER "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
  HEADER "Accept-Language: en-US,en;q=0.9"
  HEADER "Accept-Encoding: gzip, deflate, br"
  HEADER "Cache-Control: no-cache"
  HEADER "Pragma: no-cache"
  HEADER "Sec-Fetch-Dest: document"
  HEADER "Sec-Fetch-Mode: navigate"
  HEADER "Sec-Fetch-Site: none"
  HEADER "Upgrade-Insecure-Requests: 1"
```

### Cookies
```
REQUEST GET "https://example.com"
  COOKIE "session=abc123; token=xyz789"
```

Or multiple COOKIE lines:
```
REQUEST GET "https://example.com"
  COOKIE "session=abc123"
  COOKIE "token=xyz789"
```

### Content Types

#### URL-Encoded Form Data
```
REQUEST POST "https://example.com/login"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  CONTENT "username=<USER>&password=<PASS>&remember=true"
```

#### JSON Data
```
REQUEST POST "https://api.example.com/auth"
  HEADER "Content-Type: application/json"
  HEADER "Accept: application/json"
  CONTENT "{\"username\":\"<USER>\",\"password\":\"<PASS>\",\"remember\":true}"
```

#### Multipart Form Data
```
REQUEST POST "https://example.com/upload" MULTIPART
  HEADER "User-Agent: Mozilla/5.0"
  CONTENT "field1=value1"
  CONTENT "field2=value2"
```

### Request Options

| Option | Values | Description |
|--------|--------|-------------|
| `AUTOREDIRECT` | TRUE/FALSE | Follow HTTP redirects automatically |
| `READRESPONSECONTENT` | TRUE/FALSE | Read and store response body |
| `ENCODECONTENTS` | TRUE/FALSE | URL-encode the content |
| `TIMEOUT` | milliseconds | Request timeout |

```
REQUEST GET "https://example.com"
  AUTOREDIRECT TRUE
  READRESPONSECONTENT TRUE
  TIMEOUT 30000
```

### Using Variables in Requests
```
REQUEST POST "https://api.example.com/user/<USERID>/update"
  HEADER "Authorization: Bearer <TOKEN>"
  HEADER "Content-Type: application/json"
  CONTENT "{\"name\":\"<NAME>\",\"email\":\"<EMAIL>\"}"
```

### Complete Example
```
REQUEST POST "https://example.com/api/login"
  HEADER "Host: example.com"
  HEADER "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
  HEADER "Accept: application/json, text/plain, */*"
  HEADER "Accept-Language: en-US,en;q=0.5"
  HEADER "Accept-Encoding: gzip, deflate, br"
  HEADER "Content-Type: application/json"
  HEADER "Origin: https://example.com"
  HEADER "Referer: https://example.com/login"
  HEADER "Connection: keep-alive"
  CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\"}"
  AUTOREDIRECT FALSE
  TIMEOUT 60000
```

---

## PARSE Block

The PARSE block extracts data from responses using various methods.

### Syntax
```
PARSE "<Source>" <Method> <Parameters> -> VAR|LIST|CAP "<VariableName>"
```

### Source Options
- `<SOURCE>` - Response body
- `<HEADERS>` - Response headers
- `<COOKIES>` - Cookies string
- `<VARNAME>` - Any variable

### Parsing Methods

#### 1. LR (Left-Right) Parsing
Extracts text between left and right delimiters.

```
# Basic usage
PARSE "<SOURCE>" LR "token\":\"" "\"" -> VAR "TOKEN"

# From HTML
PARSE "<SOURCE>" LR "<title>" "</title>" -> VAR "TITLE"

# From form
PARSE "<SOURCE>" LR "csrf\" value=\"" "\"" -> VAR "CSRF"

# With encoding
PARSE "<SOURCE>" LR "id=" "&" -> VAR "ID" EncodeOutput TRUE
```

**LR Options:**
| Option | Description |
|--------|-------------|
| `Recursive TRUE` | Parse all occurrences into a list |
| `EncodeOutput TRUE` | URL-encode the result |
| `CreateEmpty TRUE` | Create empty variable if not found |
| `UseRegexLR TRUE` | Treat delimiters as regex |

```
# Get all occurrences
PARSE "<SOURCE>" LR "href=\"" "\"" -> LIST "LINKS" Recursive TRUE
```

#### 2. Regex Parsing
Uses regular expressions for flexible extraction.

```
# Basic capture group
PARSE "<SOURCE>" Regex "token\":\"([a-zA-Z0-9]+)\"" -> VAR "TOKEN"

# Email extraction
PARSE "<SOURCE>" Regex "[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}" -> VAR "EMAIL"

# Multiple captures (returns first group)
PARSE "<SOURCE>" Regex "name\":\"(\\w+)\".*?age\":\"(\\d+)\"" -> VAR "NAME"

# Extract with lookahead/lookbehind
PARSE "<SOURCE>" Regex "(?<=balance\":)\\d+(?=,)" -> VAR "BALANCE"
```

**Common Regex Patterns:**
| Pattern | Matches |
|---------|---------|
| `\\d+` | One or more digits |
| `\\w+` | Word characters |
| `[^\"]+` | Any chars except quote |
| `.*?` | Non-greedy any |
| `[a-f0-9]{32}` | 32 hex chars (MD5) |

#### 3. JSON Parsing
Uses JSONPath for structured data extraction.

```
# Simple field
PARSE "<SOURCE>" Json "$.token" -> VAR "TOKEN"

# Nested field
PARSE "<SOURCE>" Json "$.data.user.email" -> VAR "EMAIL"

# Array element
PARSE "<SOURCE>" Json "$.results[0].id" -> VAR "FIRST_ID"

# All array elements
PARSE "<SOURCE>" Json "$.items[*].name" -> LIST "ALL_NAMES"

# Conditional (if supported)
PARSE "<SOURCE>" Json "$.users[?(@.active==true)].email" -> LIST "ACTIVE_EMAILS"
```

**JSONPath Syntax:**
| Expression | Description |
|------------|-------------|
| `$` | Root object |
| `.property` | Child property |
| `[n]` | Array index |
| `[*]` | All elements |
| `..property` | Recursive descent |

#### 4. CSS Selector Parsing
For HTML documents using CSS selectors.

```
# By ID
PARSE "<SOURCE>" CSS "#username" "value" -> VAR "USERNAME"

# By class
PARSE "<SOURCE>" CSS ".user-email" "innerText" -> VAR "EMAIL"

# By attribute
PARSE "<SOURCE>" CSS "input[name='csrf']" "value" -> VAR "CSRF"

# Complex selector
PARSE "<SOURCE>" CSS "div.container > form input.submit" "value" -> VAR "BUTTON"

# Get attribute
PARSE "<SOURCE>" CSS "a.profile-link" "href" -> VAR "PROFILE_URL"

# Get inner HTML
PARSE "<SOURCE>" CSS "div.content" "innerHTML" -> VAR "HTML"
```

**CSS Attribute Options:**
| Attribute | Description |
|-----------|-------------|
| `value` | Input/select value |
| `innerText` | Text content |
| `innerHTML` | HTML content |
| `href` | Link URL |
| `src` | Image/script source |
| `data-*` | Custom data attributes |

#### 5. Header Parsing
Extract specific headers from response.

```
PARSE "<HEADERS>" LR "Set-Cookie: " "\n" -> VAR "NEW_COOKIE"
PARSE "<HEADERS>" LR "Location: " "\n" -> VAR "REDIRECT_URL"
```

### Output Types
| Type | Usage |
|------|-------|
| `VAR` | Store as variable |
| `LIST` | Store as list |
| `CAP` | Capture for output |

```
PARSE "<SOURCE>" Json "$.token" -> VAR "TOKEN"
PARSE "<SOURCE>" Json "$.items[*]" -> LIST "ITEMS"
PARSE "<SOURCE>" LR "Email: " "<" -> CAP "Email"
```

---

## KEYCHECK Block

The KEYCHECK block determines the final status of a check.

### Structure
```
KEYCHECK
  KEYCHAIN <STATUS> <LOGIC>
    KEY "<Source>" <Condition> "<Value>"
    KEY "<Source>" <Condition> "<Value>"
  KEYCHAIN <STATUS> <LOGIC>
    KEY "<Source>" <Condition> "<Value>"
```

### Status Types
| Status | Description |
|--------|-------------|
| `SUCCESS` | Valid credentials/hit |
| `FAILURE` | Invalid credentials |
| `CUSTOM` | Custom status with name |
| `BAN` | Account/IP banned |
| `RETRY` | Retry the check |
| `NONE` | No status (continue) |

### Logic Operators
| Logic | Description |
|-------|-------------|
| `OR` | Any KEY matches = chain matches |
| `AND` | All KEYs must match |

### Conditions
| Condition | Description |
|-----------|-------------|
| `Contains` | Source contains value |
| `DoesNotContain` | Source doesn't contain value |
| `EqualTo` | Source equals value exactly |
| `NotEqualTo` | Source doesn't equal value |
| `GreaterThan` | Numeric comparison |
| `LessThan` | Numeric comparison |
| `GreaterOrEqual` | >= comparison |
| `LessOrEqual` | <= comparison |
| `MatchesRegex` | Regex pattern matches |
| `DoesNotMatchRegex` | Regex doesn't match |

### Complete Example
```
KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "Welcome back"
    KEY "<SOURCE>" Contains "Dashboard"
    KEY "<SOURCE>" Contains "Logout"
    KEY "<ADDRESS>" Contains "/home"
    KEY "<ADDRESS>" Contains "/dashboard"
  
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "Invalid password"
    KEY "<SOURCE>" Contains "incorrect credentials"
    KEY "<SOURCE>" Contains "User not found"
    KEY "<RESPONSECODE>" EqualTo "401"
  
  KEYCHAIN CUSTOM "2FA Required" OR
    KEY "<SOURCE>" Contains "verification code"
    KEY "<SOURCE>" Contains "two-factor"
    KEY "<ADDRESS>" Contains "/2fa"
  
  KEYCHAIN CUSTOM "Locked" OR
    KEY "<SOURCE>" Contains "account locked"
    KEY "<SOURCE>" Contains "too many attempts"
  
  KEYCHAIN BAN OR
    KEY "<RESPONSECODE>" EqualTo "403"
    KEY "<SOURCE>" Contains "Access denied"
    KEY "<SOURCE>" Contains "IP blocked"
  
  KEYCHAIN RETRY OR
    KEY "<RESPONSECODE>" EqualTo "429"
    KEY "<RESPONSECODE>" EqualTo "503"
    KEY "<RESPONSECODE>" EqualTo "502"
    KEY "<SOURCE>" Contains "rate limit"
```

### Advanced KeyCheck with AND Logic
```
KEYCHECK
  KEYCHAIN SUCCESS AND
    KEY "<RESPONSECODE>" EqualTo "200"
    KEY "<SOURCE>" Contains "authenticated"
    KEY "<SOURCE>" DoesNotContain "error"
```

---

## SET Block

The SET block creates or modifies variables.

### Syntax
```
SET VAR "<Name>" "<Value>"
SET CAP "<Name>" "<Value>"
SET LIST "<Name>" ["value1", "value2"]
```

### Variable Types
| Type | Usage |
|------|-------|
| `VAR` | Internal variable |
| `CAP` | Captured data (shown in results) |
| `LIST` | List/array variable |

### Examples
```
# Set simple variable
SET VAR "Username" "<USER>"

# Combine variables
SET VAR "Credentials" "<USER>:<PASS>"

# Set capture
SET CAP "Email" "<PARSED_EMAIL>"
SET CAP "Balance" "$<AMOUNT>"

# Set list
SET LIST "Items" ["item1", "item2", "item3"]
```

---

## FUNCTION Block

The FUNCTION block performs various operations on data.

### String Functions

```
# Constant value
FUNCTION Constant "Hello World" -> VAR "Greeting"

# Encoding/Decoding
FUNCTION Base64Encode "<DATA>" -> VAR "Encoded"
FUNCTION Base64Decode "<ENCODED>" -> VAR "Decoded"
FUNCTION URLEncode "<STRING>" -> VAR "Encoded"
FUNCTION URLDecode "<STRING>" -> VAR "Decoded"
FUNCTION HTMLEncode "<STRING>" -> VAR "Encoded"
FUNCTION HTMLDecode "<STRING>" -> VAR "Decoded"

# Hashing
FUNCTION Hash "<DATA>" MD5 -> VAR "Hash"
FUNCTION Hash "<DATA>" SHA1 -> VAR "Hash"
FUNCTION Hash "<DATA>" SHA256 -> VAR "Hash"
FUNCTION Hash "<DATA>" SHA384 -> VAR "Hash"
FUNCTION Hash "<DATA>" SHA512 -> VAR "Hash"

# HMAC
FUNCTION HMAC "<DATA>" "<KEY>" SHA256 -> VAR "Signature"
FUNCTION HMAC "<DATA>" "<KEY>" SHA1 -> VAR "Signature"

# String manipulation
FUNCTION Length "<STRING>" -> VAR "Len"
FUNCTION ToLower "<STRING>" -> VAR "Lower"
FUNCTION ToUpper "<STRING>" -> VAR "Upper"
FUNCTION Trim "<STRING>" -> VAR "Trimmed"
FUNCTION TrimStart "<STRING>" -> VAR "Trimmed"
FUNCTION TrimEnd "<STRING>" -> VAR "Trimmed"
FUNCTION Replace "<STRING>" "oldValue" "newValue" -> VAR "Replaced"
FUNCTION ReplaceRegex "<STRING>" "pattern" "replacement" -> VAR "Replaced"
FUNCTION Substring "<STRING>" 0 5 -> VAR "Sub"
FUNCTION Reverse "<STRING>" -> VAR "Reversed"
FUNCTION CharAt "<STRING>" 0 -> VAR "Char"

# String checks
FUNCTION Contains "<STRING>" "value" -> VAR "Result"
FUNCTION StartsWith "<STRING>" "value" -> VAR "Result"
FUNCTION EndsWith "<STRING>" "value" -> VAR "Result"

# Random generation
FUNCTION RandomString "?l?l?l?d?d?d" -> VAR "Random"
# ?l = lowercase, ?u = uppercase, ?d = digit, ?s = symbol, ?a = alphanumeric
FUNCTION RandomNum 1 100 -> VAR "RandNum"
FUNCTION RandomUA -> VAR "UserAgent"

# Date/Time
FUNCTION CurrentUnixTime -> VAR "Timestamp"
FUNCTION UnixToDate "<TIMESTAMP>" "yyyy-MM-dd" -> VAR "Date"
FUNCTION DateToUnix "<DATE>" "yyyy-MM-dd" -> VAR "Timestamp"
FUNCTION CurrentDate "yyyy-MM-dd HH:mm:ss" -> VAR "Now"
```

### Math Functions
```
FUNCTION Compute "<VAR1>" + "<VAR2>" -> VAR "Sum"
FUNCTION Compute "<VAR1>" - "<VAR2>" -> VAR "Difference"
FUNCTION Compute "<VAR1>" * "<VAR2>" -> VAR "Product"
FUNCTION Compute "<VAR1>" / "<VAR2>" -> VAR "Quotient"
FUNCTION Compute "<VAR1>" % "<VAR2>" -> VAR "Remainder"
FUNCTION Compute "<VAR1>" ^ "2" -> VAR "Squared"

# Rounding
FUNCTION Round "<NUMBER>" 2 -> VAR "Rounded"
FUNCTION Floor "<NUMBER>" -> VAR "Floored"
FUNCTION Ceiling "<NUMBER>" -> VAR "Ceiling"
```

### List Functions
```
FUNCTION ListCount "<LIST>" -> VAR "Count"
FUNCTION ListGet "<LIST>" 0 -> VAR "FirstItem"
FUNCTION ListAdd "<LIST>" "newitem" -> LIST "Updated"
FUNCTION ListRemove "<LIST>" 0 -> LIST "Updated"
FUNCTION ListRemoveValues "<LIST>" "value" -> LIST "Updated"
FUNCTION ListContains "<LIST>" "item" -> VAR "Exists"
FUNCTION ListJoin "<LIST>" "," -> VAR "Joined"
FUNCTION ListSort "<LIST>" -> LIST "Sorted"
FUNCTION ListShuffle "<LIST>" -> LIST "Shuffled"
FUNCTION ListUnique "<LIST>" -> LIST "Unique"
```

### Encryption Functions
```
FUNCTION AESEncrypt "<DATA>" "<KEY>" "<IV>" -> VAR "Encrypted"
FUNCTION AESDecrypt "<DATA>" "<KEY>" "<IV>" -> VAR "Decrypted"
FUNCTION RSAEncrypt "<DATA>" "<PUBLICKEY>" -> VAR "Encrypted"
```

---

## IF/ELSE/ENDIF Block

Conditional execution block.

### Syntax
```
IF "<Source>" <Condition> "<Value>"
  # Commands to execute if true
ELSE
  # Commands to execute if false
ENDIF
```

### Conditions
Same as KEYCHECK conditions: Contains, EqualTo, GreaterThan, etc.

### Examples
```
# Simple condition
IF "<RESPONSECODE>" EqualTo "200"
  PARSE "<SOURCE>" Json "$.token" -> VAR "TOKEN"
ENDIF

# With else
IF "<SOURCE>" Contains "success"
  SET VAR "Status" "OK"
ELSE
  SET VAR "Status" "Failed"
ENDIF

# Nested conditions
IF "<RESPONSECODE>" EqualTo "200"
  IF "<SOURCE>" Contains "2fa_required"
    SET VAR "Status" "2FA"
  ELSE
    IF "<SOURCE>" Contains "Welcome"
      SET VAR "Status" "Success"
    ELSE
      SET VAR "Status" "Unknown"
    ENDIF
  ENDIF
ELSE
  SET VAR "Status" "Error"
ENDIF
```

---

## WHILE/ENDWHILE Block

Loop execution block.

### Syntax
```
WHILE "<Source>" <Condition> "<Value>"
  # Commands to repeat
ENDWHILE
```

### Examples
```
# Counter-based loop
SET VAR "i" "0"
WHILE "<i>" LessThan "5"
  REQUEST GET "https://api.example.com/data/<i>"
  FUNCTION Compute "<i>" + "1" -> VAR "i"
  UTILITY Delay 1000
ENDWHILE

# Condition-based loop
SET VAR "Status" "pending"
WHILE "<Status>" EqualTo "pending"
  REQUEST GET "https://api.example.com/check"
  PARSE "<SOURCE>" Json "$.status" -> VAR "Status"
  UTILITY Delay 2000
ENDWHILE
```

---

## UTILITY Block

Provides various utility functions.

### Delay
```
UTILITY Delay 1000  # Pause for 1000ms (1 second)
UTILITY Delay 5000  # Pause for 5 seconds
```

### File Operations
```
UTILITY File "path/to/file.txt" READ -> VAR "Content"
UTILITY File "path/to/file.txt" WRITE "<DATA>"
UTILITY File "path/to/file.txt" APPEND "<DATA>"
UTILITY File "path/to/file.txt" WRITELINES "<LIST>"
UTILITY File "path/to/file.txt" READLINES -> LIST "Lines"
UTILITY File "path/to/file.txt" EXISTS -> VAR "Exists"
UTILITY File "path/to/file.txt" DELETE
```

### Cookie Management
```
UTILITY ClearCookies
```

### Execute Commands
```
UTILITY EXECUTE "cmd" "/c echo hello" -> VAR "Output"
UTILITY EXECUTE "powershell" "-Command Get-Date" -> VAR "Date"
```

---

## CAPTCHA Block

Handles CAPTCHA solving using external services.

### Syntax
```
CAPTCHA <Type> "<SiteKey>" "<PageUrl>" -> VAR "Solution"
```

### Types
```
# Image CAPTCHA
CAPTCHA Image "<Base64Image>" -> VAR "Solution"

# hCaptcha
CAPTCHA hCaptcha "<SiteKey>" "<PageUrl>" -> VAR "Solution"

# FunCaptcha
CAPTCHA FunCaptcha "<PublicKey>" "<PageUrl>" -> VAR "Solution"
```

---

## RECAPTCHA Block

Specifically for reCAPTCHA solving.

### Syntax
```
RECAPTCHA "<SiteKey>" "<PageUrl>" -> VAR "Token"
```

### With invisible reCAPTCHA
```
RECAPTCHA "<SiteKey>" "<PageUrl>" Invisible -> VAR "Token"
```

### With enterprise reCAPTCHA
```
RECAPTCHA "<SiteKey>" "<PageUrl>" Enterprise -> VAR "Token"
```

---

## BYPASS Block

Handles security bypass operations.

### Cloudflare Bypass
```
BYPASS CF "<URL>"
```

### Usage in script
```
# If Cloudflare detected, bypass first
IF "<SOURCE>" Contains "Checking your browser"
  BYPASS CF "https://example.com"
ENDIF

REQUEST GET "https://example.com/login"
```

---

## TCP Block

For raw TCP socket connections.

### Syntax
```
TCP CONNECT "<Host>" <Port>
TCP SEND "<Data>"
TCP RECEIVE -> VAR "Response"
TCP DISCONNECT
```

### Example
```
TCP CONNECT "example.com" 80
TCP SEND "GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
TCP RECEIVE -> VAR "Response"
TCP DISCONNECT
```

---

## Block Execution Order

1. Blocks execute sequentially from top to bottom
2. REQUEST blocks wait for response before continuing
3. IF/WHILE blocks control flow as expected
4. KEYCHECK typically comes at the end to determine status

---

*This detailed block documentation covers the most commonly used blocks in LoliScript for OpenBullet 1.*
