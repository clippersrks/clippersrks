# LoliScript Learning Resources for OpenBullet 1

A comprehensive collection of documentation, templates, and tools for learning and mastering LoliScript - the scripting language used in OpenBullet 1.

## 📚 Contents

### Documentation

| File | Description |
|------|-------------|
| [LoliScript_Reference.md](./LoliScript_Reference.md) | Complete syntax reference guide |
| [LoliScript_Blocks_Detailed.md](./LoliScript_Blocks_Detailed.md) | In-depth documentation for all blocks |
| [HAR_to_LoliScript_Guide.md](./HAR_to_LoliScript_Guide.md) | Guide for converting HAR files to configs |
| [Quick_Reference_Card.md](./Quick_Reference_Card.md) | Printable quick reference |

### Templates

Located in the `templates/` directory:

| Template | Use Case |
|----------|----------|
| `basic_login.loli` | Standard form-based login |
| `json_api_login.loli` | REST API with JSON |
| `oauth_token_login.loli` | OAuth 2.0 password grant |
| `csrf_protected_login.loli` | Sites with CSRF tokens |
| `multi_step_login.loli` | Username-first flow |
| `mobile_app_api.loli` | Mobile app API authentication |

### Tools

Located in the `tools/` directory:

| Tool | Description |
|------|-------------|
| `har_to_loliscript.py` | Convert HAR files to LoliScript |
| `har_analyzer.py` | Analyze HAR files for patterns |

## 🚀 Quick Start

### 1. Learn the Basics

Start with the [LoliScript_Reference.md](./LoliScript_Reference.md) to understand:
- Basic syntax rules
- Variable handling
- Request/Response flow

### 2. Understand Blocks

Read [LoliScript_Blocks_Detailed.md](./LoliScript_Blocks_Detailed.md) to learn about:
- REQUEST blocks for HTTP requests
- PARSE blocks for data extraction
- KEYCHECK blocks for result determination
- FUNCTION blocks for data manipulation

### 3. Work with HAR Files

Use the [HAR_to_LoliScript_Guide.md](./HAR_to_LoliScript_Guide.md) to:
- Capture browser traffic
- Analyze authentication flows
- Convert to LoliScript configs

### 4. Use the Tools

```bash
# Analyze a HAR file
python tools/har_analyzer.py capture.har --detailed

# Convert HAR to LoliScript
python tools/har_to_loliscript.py capture.har output.loli

# Interactive mode
python tools/har_to_loliscript.py capture.har --interactive
```

## 📝 Basic LoliScript Structure

```
# 1. Initial request (get cookies/tokens)
REQUEST GET "https://example.com/login"
  HEADER "User-Agent: Mozilla/5.0..."

# 2. Parse any required tokens
PARSE "<SOURCE>" LR "csrf\" value=\"" "\"" -> VAR "CSRF"

# 3. Submit credentials
REQUEST POST "https://example.com/login"
  HEADER "Content-Type: application/x-www-form-urlencoded"
  CONTENT "user=<USER>&pass=<PASS>&csrf=<CSRF>"

# 4. Determine result
KEYCHECK
  KEYCHAIN SUCCESS OR
    KEY "<SOURCE>" Contains "Welcome"
  KEYCHAIN FAILURE OR
    KEY "<SOURCE>" Contains "Invalid"
```

## 🔑 Key Concepts

### Variables
- `<USER>` - Username from wordlist
- `<PASS>` - Password from wordlist
- `<SOURCE>` - Last response body
- `<RESPONSECODE>` - HTTP status code

### Parse Methods
- **LR** - Left-Right delimiter parsing
- **Json** - JSONPath extraction
- **Regex** - Regular expression matching
- **CSS** - CSS selector for HTML

### KeyCheck Status
- **SUCCESS** - Valid hit
- **FAILURE** - Invalid credentials
- **CUSTOM** - Custom status (e.g., "2FA")
- **BAN** - Account/IP blocked
- **RETRY** - Retry the request

## 🛠️ Workflow

1. **Capture Traffic**
   - Open browser DevTools (F12)
   - Go to Network tab
   - Perform login on target site
   - Export as HAR

2. **Analyze HAR**
   ```bash
   python tools/har_analyzer.py capture.har
   ```

3. **Generate Base Config**
   ```bash
   python tools/har_to_loliscript.py capture.har --login
   ```

4. **Refine Config**
   - Adjust parse patterns
   - Add error handling
   - Configure keycheck

5. **Test in OpenBullet**
   - Load config
   - Test with sample data
   - Debug and refine

## 📋 Checklist for Config Creation

- [ ] Capture complete login flow in HAR
- [ ] Identify all required requests (GET for tokens, POST for login)
- [ ] Extract CSRF/session tokens if present
- [ ] Replace credentials with `<USER>` and `<PASS>`
- [ ] Add realistic headers (User-Agent, Accept, etc.)
- [ ] Parse success/failure indicators
- [ ] Configure KEYCHECK with all possible outcomes
- [ ] Handle rate limiting (RETRY keychain)
- [ ] Test with valid and invalid credentials
- [ ] Capture useful data on success

## ⚠️ Best Practices

1. **Always use realistic headers** - Copy from HAR file
2. **Handle CSRF tokens** - GET first, then POST
3. **Test incrementally** - One request at a time
4. **Log intermediate values** - Use SET CAP for debugging
5. **Handle all response types** - Success, failure, 2FA, ban, retry

## 📖 Additional Resources

- OpenBullet Official Documentation
- LoliScript Community Configs
- HAR Format Specification (W3C)

---

*This resource collection is designed to help you learn LoliScript systematically and create effective configurations for OpenBullet 1.*
