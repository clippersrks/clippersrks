# LoliScript Learning Roadmap

This roadmap guides you through learning LoliScript step-by-step, from basics to advanced techniques.

## Phase 1: Foundation (Days 1-3)

### Day 1: Understanding LoliScript
- [ ] Read `docs/LOLISCRIPT_SYNTAX.md` completely
- [ ] Review `docs/QUICK_REFERENCE.md` for quick lookups
- [ ] Understand the concept of blocks
- [ ] Learn about variables and how to use them

**Key Concepts:**
- Blocks are the building blocks of LoliScript
- Variables use `{{VARIABLE}}` syntax
- Blocks execute sequentially

**Practice:**
- Review `templates/basic_login_template.loli`
- Identify each block type
- Understand the flow

### Day 2: Basic Blocks
- [ ] Master GET blocks
- [ ] Master POST blocks
- [ ] Learn PARSE blocks
- [ ] Understand SET blocks

**Practice:**
- Create a simple GET request block
- Create a POST request block
- Extract data using PARSE block
- Set and use variables

### Day 3: Flow Control
- [ ] Learn IF blocks
- [ ] Understand LABEL and JUMP blocks
- [ ] Practice conditional logic
- [ ] Learn error handling basics

**Practice:**
- Create IF blocks with different operators
- Use labels to control flow
- Implement basic error handling

## Phase 2: Practical Application (Days 4-7)

### Day 4: Working with HAR Files
- [ ] Learn how to capture HAR files
- [ ] Use `har_parser.py` to analyze HAR files
- [ ] Understand request/response structure
- [ ] Identify login requests

**Practice:**
- Capture a HAR file from a test site
- Run `har_parser.py --summary`
- Run `har_parser.py --login`
- Analyze the output

### Day 5: Generating Configurations
- [ ] Use `har_to_loli.py` to generate configurations
- [ ] Understand generated code
- [ ] Customize generated configurations
- [ ] Test in OpenBullet

**Practice:**
- Generate a configuration from HAR file
- Review and understand each block
- Make small customizations
- Test the configuration

### Day 6: Templates and Patterns
- [ ] Study all templates
- [ ] Understand common patterns
- [ ] Learn function-based approach
- [ ] Practice with JSON APIs

**Practice:**
- Copy and customize `basic_login_template.loli`
- Try `function_based_template.loli`
- Experiment with `json_api_template.loli`

### Day 7: Validation and Testing
- [ ] Use `validate_loli.py` to check syntax
- [ ] Learn debugging techniques
- [ ] Understand OpenBullet logs
- [ ] Fix common errors

**Practice:**
- Validate your configurations
- Fix any errors found
- Test configurations thoroughly
- Review logs for issues

## Phase 3: Advanced Techniques (Days 8-14)

### Day 8: Session Management
- [ ] Learn cookie handling
- [ ] Understand session persistence
- [ ] Practice multi-request flows
- [ ] Handle authentication tokens

**Practice:**
- Create a flow that maintains session
- Extract and reuse cookies
- Handle CSRF tokens

### Day 9: Error Handling
- [ ] Study `docs/BEST_PRACTICES.md`
- [ ] Implement comprehensive error handling
- [ ] Learn to extract error messages
- [ ] Create robust configurations

**Practice:**
- Add error handling to existing configs
- Extract and log error messages
- Handle edge cases

### Day 10: Functions and Reusability
- [ ] Master FUNCTION blocks
- [ ] Learn to call functions
- [ ] Create reusable code
- [ ] Build function libraries

**Practice:**
- Convert repetitive code to functions
- Create a library of common functions
- Use functions in configurations

### Day 11: Advanced Parsing
- [ ] Master complex regex patterns
- [ ] Learn JSON parsing
- [ ] Handle nested data
- [ ] Extract multiple values

**Practice:**
- Create complex regex patterns
- Parse JSON responses
- Extract multiple related values

### Day 12: Multi-Step Workflows
- [ ] Design complex workflows
- [ ] Handle state between steps
- [ ] Implement retry logic
- [ ] Manage flow control

**Practice:**
- Create a multi-step configuration
- Implement retry logic
- Handle branching paths

### Day 13: Optimization
- [ ] Learn performance optimization
- [ ] Reduce unnecessary requests
- [ ] Optimize regex patterns
- [ ] Improve error handling

**Practice:**
- Optimize existing configurations
- Measure performance improvements
- Refine error handling

### Day 14: Real-World Projects
- [ ] Work on a complete project
- [ ] Apply all learned techniques
- [ ] Document your work
- [ ] Share and get feedback

**Practice:**
- Choose a real target (with permission)
- Create a complete configuration
- Document the process
- Test thoroughly

## Phase 4: Mastery (Ongoing)

### Continuous Learning
- [ ] Stay updated with OpenBullet changes
- [ ] Learn new patterns from community
- [ ] Contribute templates and examples
- [ ] Help others learn

### Advanced Topics
- [ ] CAPTCHA handling
- [ ] Proxy rotation
- [ ] Rate limiting strategies
- [ ] JavaScript-heavy sites
- [ ] API reverse engineering

### Best Practices
- [ ] Always validate configurations
- [ ] Test thoroughly before use
- [ ] Document your work
- [ ] Follow ethical guidelines
- [ ] Respect terms of service

## Learning Resources by Topic

### Syntax and Basics
- `docs/LOLISCRIPT_SYNTAX.md` - Complete reference
- `docs/QUICK_REFERENCE.md` - Quick lookup
- `templates/basic_login_template.loli` - Simple example

### Best Practices
- `docs/BEST_PRACTICES.md` - Comprehensive guide
- `examples/complete_example.loli` - Full example

### Tools and Automation
- `tools/har_parser.py` - Analyze HAR files
- `tools/har_to_loli.py` - Generate configurations
- `tools/validate_loli.py` - Validate syntax

### Workflows
- `docs/USAGE_GUIDE.md` - Step-by-step workflows
- `templates/` - Ready-to-use templates

## Practice Exercises

### Beginner Exercises

1. **Simple GET Request**
   - Create a GET block to fetch a webpage
   - Parse a simple value from the response
   - Display the extracted value

2. **Basic Login**
   - Load a login page
   - Extract a token
   - Perform login
   - Check success

3. **Error Handling**
   - Add response code checks
   - Handle failures gracefully
   - Extract error messages

### Intermediate Exercises

1. **Session Management**
   - Maintain session across multiple requests
   - Extract and reuse cookies
   - Handle token expiration

2. **Function Library**
   - Create reusable functions
   - Build a library of common operations
   - Use functions in configurations

3. **Multi-Step Process**
   - Create a workflow with multiple steps
   - Handle state between steps
   - Implement branching logic

### Advanced Exercises

1. **Complex Parsing**
   - Parse nested JSON structures
   - Extract multiple related values
   - Handle dynamic content

2. **Retry Logic**
   - Implement retry on failure
   - Handle rate limiting
   - Manage timeouts

3. **Complete Automation**
   - Automate a full workflow
   - Handle all edge cases
   - Optimize for performance

## Progress Tracking

### Week 1 Checklist
- [ ] Read all documentation
- [ ] Understand basic blocks
- [ ] Can create simple configurations
- [ ] Can parse HAR files
- [ ] Can generate basic configs

### Week 2 Checklist
- [ ] Can customize generated configs
- [ ] Understand flow control
- [ ] Can handle errors
- [ ] Can manage sessions
- [ ] Can use functions

### Month 1 Checklist
- [ ] Can create complex workflows
- [ ] Can optimize configurations
- [ ] Can debug effectively
- [ ] Can handle edge cases
- [ ] Ready for real projects

## Tips for Success

1. **Start Simple**: Begin with basic blocks before complex workflows
2. **Practice Regularly**: Work on configurations daily
3. **Read Examples**: Study templates and examples
4. **Test Thoroughly**: Always test before using
5. **Document**: Keep notes on what works
6. **Ask Questions**: Review documentation when stuck
7. **Iterate**: Improve configurations over time

## Common Learning Paths

### Path 1: Quick Start
1. Read Quick Reference
2. Use templates
3. Generate from HAR
4. Customize and test

### Path 2: Deep Understanding
1. Read full syntax documentation
2. Study examples
3. Practice each block type
4. Build from scratch

### Path 3: Tool-Focused
1. Master HAR parser
2. Master converter
3. Use validator
4. Automate workflow

## Next Steps After Mastery

1. **Create Templates**: Share reusable templates
2. **Write Documentation**: Help others learn
3. **Contribute Tools**: Improve the toolset
4. **Build Libraries**: Create function libraries
5. **Mentor Others**: Help beginners

## Remember

- **Ethics First**: Always use responsibly
- **Test Safely**: Test in safe environments
- **Respect Limits**: Follow rate limits
- **Learn Continuously**: Keep improving
- **Share Knowledge**: Help the community

Good luck on your LoliScript learning journey! 🚀
