# Usage Guide: Learning LoliScript with HAR Files

This guide walks you through the complete process of learning LoliScript and creating configurations from HAR files.

## Step 1: Understanding the Basics

### Read the Documentation

1. **Start with Syntax Reference**
   ```bash
   cat docs/LOLISCRIPT_SYNTAX.md
   ```
   This gives you a complete overview of all LoliScript blocks and their parameters.

2. **Review Quick Reference**
   ```bash
   cat docs/QUICK_REFERENCE.md
   ```
   Keep this handy for quick lookups while writing configurations.

3. **Study Best Practices**
   ```bash
   cat docs/BEST_PRACTICES.md
   ```
   Learn common patterns and avoid pitfalls.

## Step 2: Capturing HAR Files

### Using Chrome DevTools

1. Open Chrome DevTools (F12)
2. Go to **Network** tab
3. Check "Preserve log"
4. Perform the actions you want to automate (e.g., login)
5. Right-click in the network list → **Save all as HAR with content**
6. Save the file (e.g., `login_capture.har`)

### Using Firefox DevTools

1. Open Firefox DevTools (F12)
2. Go to **Network** tab
3. Perform the actions
4. Right-click → **Save All As HAR**
5. Save the file

## Step 3: Analyzing HAR Files

### Get an Overview

```bash
cd tools
python3 har_parser.py ../your_file.har --summary
```

This shows:
- Total number of requests
- Domains involved
- HTTP methods used
- Number of login requests found

### Find Login Requests

```bash
python3 har_parser.py ../your_file.har --login
```

This identifies and displays:
- Login POST requests
- Headers used
- Cookies
- POST data structure

### Filter by Domain

```bash
python3 har_parser.py ../your_file.har --domain example.com
```

Shows only requests for a specific domain.

### View All Requests

```bash
python3 har_parser.py ../your_file.har --all
```

Lists all requests in the HAR file.

## Step 4: Generating LoliScript Configuration

### Generate Login Flow

```bash
python3 har_to_loli.py ../your_file.har -o ../output.loli --login-only
```

This creates a complete login flow including:
- Login page GET request
- CSRF token extraction
- Login POST request
- Response validation
- Session cookie handling

### Generate for Specific Domain

```bash
python3 har_to_loli.py ../your_file.har -o ../output.loli -d example.com
```

### Generate All Requests

```bash
python3 har_to_loli.py ../your_file.har -o ../output.loli --all-requests
```

## Step 5: Customizing the Configuration

### Review Generated Code

Open the generated `.loli` file and review:
- Are all required headers present?
- Are tokens being extracted correctly?
- Is error handling sufficient?

### Common Customizations

1. **Adjust Regex Patterns**
   - The generated regex might need refinement
   - Test patterns separately if needed

2. **Add Missing Headers**
   - Some sites require specific headers
   - Add `Referer`, `Origin`, etc. as needed

3. **Enhance Error Handling**
   - Add more IF blocks for edge cases
   - Extract and log error messages

4. **Add Additional Steps**
   - Extract more data
   - Make additional API calls
   - Handle multi-step processes

## Step 6: Validating Your Configuration

### Use the Validator

```bash
python3 tools/validate_loli.py your_config.loli
```

The validator checks for:
- Valid block types
- Required parameters
- Valid operators
- Regex syntax
- Undefined labels/functions
- Common syntax errors

### Manual Testing Checklist

- [ ] All blocks have required parameters
- [ ] Variables use `{{VARIABLE}}` format
- [ ] Response codes are checked
- [ ] Error handling is implemented
- [ ] Comments explain the flow

## Step 7: Using Templates

### Start from a Template

1. **Basic Login Template**
   ```bash
   cp templates/basic_login_template.loli my_config.loli
   ```
   Edit and customize for your target.

2. **Function-Based Template**
   ```bash
   cp templates/function_based_template.loli my_config.loli
   ```
   Use for complex workflows with reusable functions.

3. **JSON API Template**
   ```bash
   cp templates/json_api_template.loli my_config.loli
   ```
   Use for REST API interactions.

### Customize Template

1. Replace placeholder URLs
2. Adjust regex patterns
3. Add site-specific logic
4. Enhance error handling

## Step 8: Testing in OpenBullet

### Import Configuration

1. Open OpenBullet 1
2. Go to **Configs** tab
3. Click **Import**
4. Select your `.loli` file

### Test Configuration

1. Set up wordlist (username/password)
2. Configure proxies (if needed)
3. Run test with single credential
4. Check logs for errors

### Debugging Tips

1. **Check Response Codes**
   - Verify each request returns expected code
   - Handle non-200 responses

2. **Inspect Extracted Values**
   - Use SET blocks to store intermediate values
   - Check if tokens are extracted correctly

3. **Review Logs**
   - OpenBullet logs show execution flow
   - Identify where failures occur

4. **Test Blocks Individually**
   - Comment out blocks to isolate issues
   - Test one block at a time

## Step 9: Advanced Techniques

### Handling JavaScript-Heavy Sites

Some sites require JavaScript execution. Options:
- Use browser automation tools
- Find API endpoints that don't require JS
- Extract tokens from initial HTML

### Managing Sessions

```loli
# Extract cookies from login
BLOCK:SET
VARIABLE:SESSION_COOKIES
VALUE:{{RESPONSECOOKIES}}

# Use in subsequent requests
BLOCK:GET
URL:https://example.com/dashboard
COOKIES:{{SESSION_COOKIES}}
```

### Handling CAPTCHAs

```loli
BLOCK:CAPTCHA
TYPE:IMAGE
SOURCE:{{CAPTCHA_IMAGE_URL}}
DESTINATION:CAPTCHA_SOLUTION
```

### Rate Limiting

```loli
BLOCK:SLEEP
TIME:2000
```

Add delays between requests to avoid rate limits.

## Step 10: Iterative Improvement

### Refine Based on Results

1. **Analyze Success Rate**
   - Review which credentials work
   - Identify patterns in failures

2. **Optimize Performance**
   - Remove unnecessary requests
   - Optimize regex patterns
   - Reduce delays where possible

3. **Enhance Reliability**
   - Add retry logic
   - Improve error handling
   - Handle edge cases

### Version Control

Keep versions of your configurations:
- `config_v1.loli` - Initial version
- `config_v2.loli` - Improved version
- `config_final.loli` - Production version

## Common Workflows

### Workflow 1: Simple Login

1. Capture HAR during login
2. Analyze with `har_parser.py --login`
3. Generate with `har_to_loli.py --login-only`
4. Customize and test
5. Validate with `validate_loli.py`

### Workflow 2: Multi-Step Process

1. Capture HAR for entire process
2. Analyze all requests
3. Generate base configuration
4. Add flow control (IF/JUMP blocks)
5. Test each step individually
6. Combine and test full flow

### Workflow 3: API Interaction

1. Capture HAR for API calls
2. Identify authentication method
3. Generate configuration
4. Handle JSON responses
5. Implement pagination if needed

## Troubleshooting

### Problem: Generated regex doesn't match

**Solution:**
1. Check the actual HTML/JSON response
2. Test regex pattern separately
3. Adjust pattern to match actual format
4. Consider alternative extraction methods

### Problem: Login fails silently

**Solution:**
1. Add response code checks
2. Extract and log error messages
3. Verify all required fields are sent
4. Check if CSRF token is valid

### Problem: Cookies not persisting

**Solution:**
1. Extract cookies after login
2. Store in variable
3. Include in all subsequent requests
4. Verify cookie format

### Problem: Configuration too slow

**Solution:**
1. Remove unnecessary SLEEP blocks
2. Optimize regex patterns
3. Remove redundant requests
4. Use efficient parsing methods

## Next Steps

1. **Practice**: Create configurations for different sites
2. **Learn**: Study the example configurations
3. **Experiment**: Try advanced features
4. **Share**: Document site-specific quirks
5. **Improve**: Refine your configurations

## Resources

- **Syntax Reference**: `docs/LOLISCRIPT_SYNTAX.md`
- **Quick Reference**: `docs/QUICK_REFERENCE.md`
- **Best Practices**: `docs/BEST_PRACTICES.md`
- **Examples**: `examples/complete_example.loli`
- **Templates**: `templates/`

## Getting Help

1. Review the documentation
2. Check example configurations
3. Use the validator to find syntax errors
4. Test blocks individually
5. Review OpenBullet logs

Remember: Always test configurations in a safe environment and respect terms of service!
