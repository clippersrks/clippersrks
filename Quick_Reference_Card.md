# LoliScript Quick Reference Card

## Request Blocks

```
# GET Request
REQUEST GET "https://example.com/page"
  HEADER "User-Agent: Mozilla/5.0..."

# POST Form
REQUEST POST "https://example.com/login"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  CONTENT "user=<USER>&pass=<PASS>"

# POST JSON
REQUEST POST "https://api.example.com/auth"
  HEADER "Content-Type: application/json"
  CONTENT "{\"email\":\"<USER>\",\"password\":\"<PASS>\"}"
```

## Parse Blocks

```
# Left-Right
PARSE "<SOURCE>" LR "token\":\"" "\"" -> VAR "TOKEN"

# JSON Path
PARSE "<SOURCE>" Json "$.data.token" -> VAR "TOKEN"

# Regex
PARSE "<SOURCE>" Regex "id=(\\d+)" -> VAR "ID"

# CSS Selector
PARSE "<SOURCE>" CSS "input[name='csrf']" "value" -> VAR "CSRF"
```

## KeyCheck Block

```
KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "Welcome"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "Invalid"
  KEYCHAIN RETRY OR
    KEY "<RESPONSECODE>" EqualTo "429"
```

## Key Conditions

| Condition | Example |
|-----------|---------|
| `Contains` | `KEY "<SOURCE>" Contains "success"` |
| `DoesNotContain` | `KEY "<SOURCE>" DoesNotContain "error"` |
| `EqualTo` | `KEY "<RESPONSECODE>" EqualTo "200"` |
| `MatchesRegex` | `KEY "<SOURCE>" MatchesRegex "token=[a-f0-9]+"` |

## Variables

| Variable | Description |
|----------|-------------|
| `<USER>` | Username from wordlist |
| `<PASS>` | Password from wordlist |
| `<SOURCE>` | Response body |
| `<RESPONSECODE>` | HTTP status code |
| `<ADDRESS>` | Final URL |
| `<COOKIES>` | All cookies |
| `<HEADERS>` | Response headers |

## Functions

```
# Encoding
FUNCTION Base64Encode "<DATA>" -> VAR "B64"
FUNCTION URLEncode "<DATA>" -> VAR "URL"

# Hashing
FUNCTION Hash "<DATA>" SHA256 -> VAR "HASH"

# String
FUNCTION Replace "<STR>" "old" "new" -> VAR "NEW"
FUNCTION ToLower "<STR>" -> VAR "LOWER"

# Random
FUNCTION RandomString "?l?l?l?d?d?d" -> VAR "RAND"
# ?l=lower ?u=upper ?d=digit ?s=symbol
```

## Flow Control

```
IF "<RESPONSECODE>" EqualTo "200"
  # code
ELSE
  # code
ENDIF

WHILE "<VAR>" LessThan "5"
  # code
ENDWHILE
```

## Utility

```
UTILITY Delay 1000          # Wait 1 second
UTILITY ClearCookies        # Clear all cookies
SET VAR "Name" "Value"      # Set variable
SET CAP "Data" "<VALUE>"    # Capture for output
```

## Common Headers Template

```
HEADER "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
HEADER "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
HEADER "Accept-Language: en-US,en;q=0.5"
HEADER "Accept-Encoding: gzip, deflate, br"
HEADER "Connection: keep-alive"
```

## Login Template (Quick)

```
REQUEST GET "https://TARGET.com/login"
  HEADER "User-Agent: Mozilla/5.0..."

PARSE "<SOURCE>" LR "csrf\" value=\"" "\"" -> VAR "CSRF"

REQUEST POST "https://TARGET.com/login"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  CONTENT "user=<USER>&pass=<PASS>&csrf=<CSRF>"

KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "Welcome"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "Invalid"
```

---
*Print this card for quick reference while creating LoliScript configs!*
