# LoliScript Quick Reference

## Block Syntax

### GET Request
```
BLOCK:GET
URL:https://example.com
HEADERS:Header1:Value1|Header2:Value2
COOKIES:cookie1=value1|cookie2=value2
DESTINATION:RESPONSE
```

### POST Request
```
BLOCK:POST
URL:https://example.com/login
HEADERS:Content-Type: application/x-www-form-urlencoded
CONTENT:field1=value1&field2={{VARIABLE}}
COOKIES:cookie1=value1
DESTINATION:RESPONSE
```

### Parse (Extract Data)
```
BLOCK:PARSE
SOURCE:{{RESPONSESOURCE}}
REGEX:pattern with (capture group)
DESTINATION:EXTRACTED_VALUE
```

### Set Variable
```
BLOCK:SET
VARIABLE:MY_VAR
VALUE:some value or {{OTHER_VAR}}
```

### Conditional (IF)
```
BLOCK:IF
VARIABLE:{{RESPONSECODE}}
OPERATOR:EQUALS
VALUE:200
THEN:SUCCESS_LABEL
ELSE:ERROR_LABEL
```

### Label (Jump Point)
```
BLOCK:LABEL
NAME:SUCCESS_LABEL
```

### Jump (Goto)
```
BLOCK:JUMP
LABEL:SUCCESS_LABEL
```

### Sleep (Delay)
```
BLOCK:SLEEP
TIME:2000
```

### Function Definition
```
BLOCK:FUNCTION
NAME:MyFunction
PARAMETERS:PARAM1,PARAM2
```

### Function Call
```
BLOCK:CALL
FUNCTION:MyFunction
PARAMETERS:{{VALUE1}},{{VALUE2}}
```

## Built-in Variables

| Variable | Description |
|----------|-------------|
| `{{USERNAME}}` | Current username from wordlist |
| `{{PASSWORD}}` | Current password from wordlist |
| `{{RESPONSESOURCE}}` | Full response text |
| `{{RESPONSEBODY}}` | Response body only |
| `{{RESPONSECODE}}` | HTTP status code |
| `{{RESPONSECOOKIES}}` | Response cookies |
| `{{RESPONSEHEADERS}}` | Response headers |

## Operators (for IF blocks)

- `EQUALS` - Exact match
- `NOT_EQUALS` - Not equal
- `CONTAINS` - Contains substring
- `GREATER_THAN` - Numeric greater than
- `LESS_THAN` - Numeric less than

## Common Patterns

### Extract CSRF Token
```
BLOCK:PARSE
SOURCE:{{RESPONSESOURCE}}
REGEX:name="csrf_token" value="([^"]+)"
DESTINATION:CSRF_TOKEN
```

### Extract from Meta Tag
```
BLOCK:PARSE
SOURCE:{{RESPONSESOURCE}}
REGEX:<meta name="csrf-token" content="([^"]+)"
DESTINATION:CSRF_TOKEN
```

### Extract JSON Value
```
BLOCK:PARSE
SOURCE:{{RESPONSEBODY}}
REGEX:"token":"([^"]+)"
DESTINATION:API_TOKEN
```

### Check Response Code
```
BLOCK:IF
VARIABLE:{{RESPONSECODE}}
OPERATOR:EQUALS
VALUE:200
THEN:SUCCESS
ELSE:ERROR
```

### Store Cookies
```
BLOCK:SET
VARIABLE:SESSION_COOKIES
VALUE:{{RESPONSECOOKIES}}
```

### Use Stored Cookies
```
BLOCK:GET
URL:https://example.com/dashboard
COOKIES:{{SESSION_COOKIES}}
```

## Formatting Rules

### Headers
Pipe-separated: `Header1:Value1|Header2:Value2`

### Cookies
Pipe-separated: `cookie1=value1|cookie2=value2`

### POST Data (Form)
Ampersand-separated: `field1=value1&field2=value2`

### POST Data (JSON)
```json
{"key":"value","key2":"{{VARIABLE}}"}
```

## Regex Tips

- Use `()` for capture groups
- First group → `{{DESTINATION}}`
- Second group → `{{DESTINATION_1}}`
- Escape special chars: `\.`, `\+`, `\*`
- Use `[^"]+` to match anything except quotes
- Use `.*?` for non-greedy matching

## Common Headers

```
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
Content-Type: application/x-www-form-urlencoded
Content-Type: application/json
Accept: text/html,application/xhtml+xml
Referer: https://example.com/login
Origin: https://example.com
```

## Error Handling Pattern

```
BLOCK:IF
VARIABLE:{{RESPONSECODE}}
OPERATOR:NOT_EQUALS
VALUE:200
THEN:ERROR_HANDLER
ELSE:SUCCESS

BLOCK:LABEL
NAME:SUCCESS
# Success code here

BLOCK:LABEL
NAME:ERROR_HANDLER
# Error handling here
BLOCK:PARSE
SOURCE:{{RESPONSESOURCE}}
REGEX:<div class="error">([^<]+)</div>
DESTINATION:ERROR_MESSAGE
```

## Quick Checklist

- [ ] All blocks end with empty line
- [ ] Variables use `{{VARIABLE}}` format
- [ ] Response codes are checked
- [ ] Tokens are extracted before use
- [ ] Cookies are stored and reused
- [ ] Headers match content type
- [ ] Error handling is implemented
- [ ] Comments explain the flow
