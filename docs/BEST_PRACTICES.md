# LoliScript Best Practices Guide

## Table of Contents
1. [Code Organization](#code-organization)
2. [Error Handling](#error-handling)
3. [Security Considerations](#security-considerations)
4. [Performance Optimization](#performance-optimization)
5. [Debugging Tips](#debugging-tips)
6. [Common Pitfalls](#common-pitfalls)

## Code Organization

### 1. Use Comments Liberally
Always add comments to explain what each section does:
```
# === STEP 1: Load Login Page ===
BLOCK:GET
URL:https://example.com/login
```

### 2. Group Related Blocks
Organize your script into logical sections:
- Initialization
- Authentication
- Data Extraction
- Error Handling

### 3. Use Functions for Reusability
Create functions for common operations:
```
BLOCK:FUNCTION
NAME:ExtractToken
PARAMETERS:SOURCE_URL,TOKEN_NAME
```

### 4. Consistent Variable Naming
Use clear, descriptive variable names:
- `CSRF_TOKEN` instead of `T1`
- `SESSION_COOKIES` instead of `COOKIES`
- `LOGIN_STATUS` instead of `STATUS`

## Error Handling

### 1. Always Check Response Codes
Never assume a request succeeded:
```
BLOCK:IF
VARIABLE:{{RESPONSECODE}}
OPERATOR:EQUALS
VALUE:200
THEN:SUCCESS
ELSE:ERROR_HANDLER
```

### 2. Validate Extracted Data
Check if parsing was successful:
```
BLOCK:IF
VARIABLE:{{CSRF_TOKEN}}
OPERATOR:NOT_EQUALS
VALUE:
THEN:TOKEN_FOUND
ELSE:TOKEN_MISSING
```

### 3. Use Labels for Flow Control
Create clear labels for error handling:
```
BLOCK:LABEL
NAME:ERROR_HANDLER
# Handle error here
```

### 4. Extract Error Messages
When requests fail, extract error details:
```
BLOCK:PARSE
SOURCE:{{RESPONSESOURCE}}
REGEX:<div class="error">([^<]+)</div>
DESTINATION:ERROR_MESSAGE
```

## Security Considerations

### 1. Handle Sensitive Data Carefully
- Never log passwords or tokens in plain text
- Use variables for credentials: `{{USERNAME}}`, `{{PASSWORD}}`
- Clear sensitive variables when done

### 2. Validate Inputs
Check that required variables are set before use:
```
BLOCK:IF
VARIABLE:{{USERNAME}}
OPERATOR:NOT_EQUALS
VALUE:
THEN:PROCEED
ELSE:EXIT
```

### 3. Respect Rate Limits
Add delays between requests:
```
BLOCK:SLEEP
TIME:2000
```

### 4. Use Proper Headers
Include realistic headers to avoid detection:
```
HEADERS:User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36|Accept: text/html,application/xhtml+xml
```

## Performance Optimization

### 1. Minimize Unnecessary Requests
Only make requests that are needed for your workflow.

### 2. Cache Repeated Values
Store frequently used values in variables:
```
BLOCK:SET
VARIABLE:BASE_URL
VALUE:https://example.com
```

### 3. Use Efficient Regex Patterns
- Use specific patterns instead of greedy matches
- Avoid overly complex regex that can cause timeouts

### 4. Batch Operations
Group related operations together to reduce overhead.

## Debugging Tips

### 1. Test Blocks Individually
Test each block separately before combining them.

### 2. Use SET Blocks for Logging
Store intermediate values for inspection:
```
BLOCK:SET
VARIABLE:DEBUG_TOKEN
VALUE:{{CSRF_TOKEN}}
```

### 3. Check Response Sources
Verify you're parsing from the correct source:
- `{{RESPONSESOURCE}}` - Full response
- `{{RESPONSEBODY}}` - Body only
- `{{RESPONSECOOKIES}}` - Cookies only

### 4. Validate Regex Patterns
Test regex patterns separately before using them in PARSE blocks.

### 5. Use Conditional Logic for Debugging
Add debug branches:
```
BLOCK:IF
VARIABLE:{{DEBUG_MODE}}
OPERATOR:EQUALS
VALUE:true
THEN:DEBUG_OUTPUT
ELSE:CONTINUE
```

## Common Pitfalls

### 1. Forgetting to Extract Tokens
Many sites require CSRF tokens or session tokens. Always extract them first.

### 2. Not Handling Cookie Sessions
Cookies from initial requests must be included in subsequent requests:
```
BLOCK:SET
VARIABLE:SESSION_COOKIES
VALUE:{{RESPONSECOOKIES}}
```

### 3. Incorrect Variable References
Variables must be wrapped in double braces:
- Correct: `{{USERNAME}}`
- Incorrect: `USERNAME` or `{USERNAME}`

### 4. Case Sensitivity
Variable names are case-sensitive:
- `{{USERNAME}}` ≠ `{{username}}`

### 5. Regex Capture Groups
Remember that regex capture groups are numbered:
- First group: `{{DESTINATION}}`
- Second group: `{{DESTINATION_1}}`

### 6. URL Encoding
Special characters in URLs or POST data may need encoding:
- Space → `%20` or `+`
- `&` → `%26`

### 7. Content-Type Mismatches
Ensure Content-Type header matches the actual content:
- JSON: `Content-Type: application/json`
- Form data: `Content-Type: application/x-www-form-urlencoded`

### 8. Missing Headers
Some sites require specific headers:
- `Referer` - Often required for POST requests
- `Origin` - Required for CORS requests
- `X-Requested-With` - Sometimes required

## Testing Checklist

Before deploying a configuration:

- [ ] All response codes are checked
- [ ] Error handling is implemented
- [ ] Tokens are extracted correctly
- [ ] Cookies are managed properly
- [ ] Variables are properly referenced
- [ ] Regex patterns are tested
- [ ] Headers are complete and correct
- [ ] Rate limiting is considered
- [ ] Comments explain the flow
- [ ] Success/failure paths are clear

## Workflow Template

Use this structure for new configurations:

1. **Initialization**
   - Set base variables
   - Load initial page

2. **Authentication** (if needed)
   - Load login page
   - Extract tokens
   - Perform login
   - Verify success

3. **Main Operations**
   - Extract data
   - Make API calls
   - Process responses

4. **Error Handling**
   - Check each step
   - Handle failures gracefully
   - Log errors

5. **Cleanup**
   - Final status check
   - Clear sensitive data

## Advanced Patterns

### Pattern 1: Retry Logic
```
BLOCK:SET
VARIABLE:RETRY_COUNT
VALUE:0

BLOCK:LABEL
NAME:RETRY_REQUEST
BLOCK:GET
URL:https://example.com/api
DESTINATION:RESPONSE

BLOCK:IF
VARIABLE:{{RESPONSECODE}}
OPERATOR:NOT_EQUALS
VALUE:200
THEN:CHECK_RETRY
ELSE:SUCCESS

BLOCK:LABEL
NAME:CHECK_RETRY
BLOCK:SET
VARIABLE:RETRY_COUNT
VALUE:{{RETRY_COUNT}}+1
BLOCK:IF
VARIABLE:{{RETRY_COUNT}}
OPERATOR:LESS_THAN
VALUE:3
THEN:RETRY_REQUEST
ELSE:FAILED
```

### Pattern 2: Dynamic URL Building
```
BLOCK:SET
VARIABLE:BASE_URL
VALUE:https://api.example.com
BLOCK:SET
VARIABLE:ENDPOINT
VALUE:/v1/users
BLOCK:GET
URL:{{BASE_URL}}{{ENDPOINT}}
```

### Pattern 3: Conditional Token Extraction
```
BLOCK:PARSE
SOURCE:{{RESPONSESOURCE}}
REGEX:name="token" value="([^"]+)"
DESTINATION:TOKEN

BLOCK:IF
VARIABLE:{{TOKEN}}
OPERATOR:EQUALS
VALUE:
THEN:TRY_ALTERNATIVE
ELSE:USE_TOKEN

BLOCK:LABEL
NAME:TRY_ALTERNATIVE
BLOCK:PARSE
SOURCE:{{RESPONSESOURCE}}
REGEX:<meta name="token" content="([^"]+)"
DESTINATION:TOKEN
```

## Resources

- Always refer to the LoliScript syntax documentation
- Test configurations in a safe environment first
- Keep backups of working configurations
- Document any site-specific quirks or requirements
