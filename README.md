# LoliScript Learning Workspace for OpenBullet 1

This workspace contains comprehensive resources for learning and working with LoliScript in OpenBullet 1, including documentation, tools, templates, and examples.

## 📁 Directory Structure

```
/workspace
├── docs/                    # Documentation
│   ├── LOLISCRIPT_SYNTAX.md    # Complete syntax reference
│   └── BEST_PRACTICES.md        # Best practices and patterns
├── tools/                   # Utility scripts
│   ├── har_parser.py           # HAR file parser
│   └── har_to_loli.py          # HAR to LoliScript converter
├── templates/               # Reusable templates
│   ├── basic_login_template.loli
│   ├── function_based_template.loli
│   └── json_api_template.loli
└── examples/               # Example configurations
    └── complete_example.loli
```

## 🚀 Quick Start

### 1. Understanding LoliScript

Start by reading the syntax documentation:
```bash
cat docs/LOLISCRIPT_SYNTAX.md
```

### 2. Working with HAR Files

Parse a HAR file to understand the target's request structure:
```bash
cd tools
python3 har_parser.py your_file.har --summary
```

Find login requests:
```bash
python3 har_parser.py your_file.har --login
```

### 3. Generate LoliScript from HAR

Convert HAR file to LoliScript configuration:
```bash
python3 har_to_loli.py your_file.har -o output.loli --login-only
```

For a specific domain:
```bash
python3 har_to_loli.py your_file.har -o output.loli -d example.com
```

### 4. Use Templates

Copy and customize templates for your needs:
```bash
cp templates/basic_login_template.loli my_config.loli
```

## 📚 Documentation

### LoliScript Syntax Reference
Complete reference for all LoliScript blocks, parameters, and syntax rules. See `docs/LOLISCRIPT_SYNTAX.md`.

### Best Practices Guide
Guidelines for writing maintainable, error-free LoliScript configurations. See `docs/BEST_PRACTICES.md`.

## 🛠️ Tools

### HAR Parser (`har_parser.py`)
Extracts and analyzes HTTP request/response data from HAR files.

**Features:**
- Extract request URLs, headers, cookies, POST data
- Identify login requests automatically
- Filter by domain
- Generate summaries

**Usage:**
```bash
python3 har_parser.py file.har --summary
python3 har_parser.py file.har --login
python3 har_parser.py file.har --domain example.com
```

### HAR to LoliScript Converter (`har_to_loli.py`)
Converts HAR file data into ready-to-use LoliScript blocks.

**Features:**
- Generate GET/POST blocks from HAR entries
- Extract and handle tokens automatically
- Create complete login flows
- Support for JSON and form-encoded data

**Usage:**
```bash
python3 har_to_loli.py file.har -o config.loli --login-only
python3 har_to_loli.py file.har -o config.loli -d example.com
```

## 📋 Templates

### Basic Login Template
A foundational template for creating login flows. Includes:
- Login page loading
- CSRF token extraction
- Login POST request
- Success/failure handling

### Function-Based Template
Demonstrates using functions for reusable code blocks.

### JSON API Template
Template for working with REST APIs that return JSON responses.

## 💡 Examples

### Complete Example
A full-featured example showing:
- Multi-step authentication
- Error handling
- Session management
- Data extraction
- Flow control

## 🔄 Workflow

### Typical Workflow for Creating a Configuration

1. **Capture HAR File**
   - Use browser DevTools to record network traffic
   - Save as HAR file

2. **Analyze HAR File**
   ```bash
   python3 tools/har_parser.py capture.har --summary
   python3 tools/har_parser.py capture.har --login
   ```

3. **Generate Base Configuration**
   ```bash
   python3 tools/har_to_loli.py capture.har -o config.loli --login-only
   ```

4. **Customize Configuration**
   - Review generated blocks
   - Adjust regex patterns
   - Add error handling
   - Test individual blocks

5. **Test and Refine**
   - Test in OpenBullet
   - Check logs for errors
   - Refine regex patterns
   - Optimize flow

## 🎯 Key Concepts

### Blocks
LoliScript uses blocks to perform actions:
- `GET` - HTTP GET requests
- `POST` - HTTP POST requests
- `PARSE` - Extract data using regex/JSONPath
- `SET` - Set variables
- `IF` - Conditional logic
- `FUNCTION` - Define reusable functions
- And more...

### Variables
Variables store data and can be referenced with `{{VARIABLE_NAME}}`:
- Built-in: `{{USERNAME}}`, `{{PASSWORD}}`, `{{RESPONSESOURCE}}`
- Custom: Set with `SET` block, use anywhere

### Flow Control
Use labels and jumps to control execution flow:
```
BLOCK:LABEL
NAME:SUCCESS
# ... code ...
BLOCK:JUMP
LABEL:SUCCESS
```

## ⚠️ Important Notes

1. **Legal and Ethical Use**
   - Only use on systems you own or have explicit permission to test
   - Respect terms of service
   - Follow rate limits
   - Use responsibly

2. **Testing**
   - Always test configurations in a safe environment first
   - Start with simple requests before complex flows
   - Verify each block works before combining

3. **Error Handling**
   - Always check response codes
   - Validate extracted data
   - Handle edge cases
   - Provide meaningful error messages

## 📖 Learning Path

1. **Start Here**: Read `docs/LOLISCRIPT_SYNTAX.md`
2. **Practice**: Use templates to create simple configurations
3. **Analyze**: Use HAR parser to understand real requests
4. **Convert**: Generate configurations from HAR files
5. **Customize**: Modify generated code for your needs
6. **Master**: Study best practices and advanced patterns

## 🔍 Troubleshooting

### Common Issues

**Problem**: Regex not matching
- **Solution**: Test regex patterns separately, check for special characters

**Problem**: Variables not working
- **Solution**: Ensure variables use `{{VARIABLE}}` format, check case sensitivity

**Problem**: Cookies not persisting
- **Solution**: Extract cookies from response and include in subsequent requests

**Problem**: Login failing
- **Solution**: Verify CSRF tokens are extracted, check all required headers

## 📝 Contributing

When adding new templates or examples:
1. Follow the existing structure
2. Add comments explaining the flow
3. Include error handling
4. Test thoroughly
5. Update documentation

## 🔗 Resources

- OpenBullet 1 Documentation
- LoliScript Syntax Reference (included)
- Best Practices Guide (included)
- HAR File Format Specification

## 📄 License

This workspace is for educational purposes. Use responsibly and ethically.

---

**Remember**: Always respect the target's terms of service and use these tools only for legitimate purposes such as:
- Testing your own applications
- Authorized penetration testing
- Educational learning
- Automation of your own workflows
