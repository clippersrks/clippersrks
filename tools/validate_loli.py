#!/usr/bin/env python3
"""
LoliScript Validator
Validates LoliScript syntax and structure for common errors.
"""

import sys
import re
from typing import List, Dict, Tuple


class LoliScriptValidator:
    """Validates LoliScript configuration files."""
    
    VALID_BLOCKS = {
        'GET', 'POST', 'PARSE', 'SET', 'IF', 'LABEL', 'JUMP',
        'SLEEP', 'FUNCTION', 'CALL', 'COOKIE', 'CAPTCHA'
    }
    
    REQUIRED_PARAMS = {
        'GET': ['URL'],
        'POST': ['URL'],
        'PARSE': ['SOURCE', 'REGEX', 'DESTINATION'],
        'SET': ['VARIABLE', 'VALUE'],
        'IF': ['VARIABLE', 'OPERATOR', 'VALUE', 'THEN'],
        'LABEL': ['NAME'],
        'JUMP': ['LABEL'],
        'SLEEP': ['TIME'],
        'FUNCTION': ['NAME'],
        'CALL': ['FUNCTION'],
    }
    
    VALID_OPERATORS = {
        'EQUALS', 'NOT_EQUALS', 'CONTAINS', 'GREATER_THAN', 'LESS_THAN'
    }
    
    def __init__(self, file_path: str):
        """Initialize validator with file path."""
        self.file_path = file_path
        self.lines = []
        self.errors = []
        self.warnings = []
        self.blocks = []
        self.labels = set()
        self.functions = set()
        self.load_file()
    
    def load_file(self) -> None:
        """Load and parse the LoliScript file."""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                self.lines = f.readlines()
        except FileNotFoundError:
            raise FileNotFoundError(f"File not found: {self.file_path}")
    
    def parse_blocks(self) -> List[Dict]:
        """Parse blocks from the file."""
        blocks = []
        current_block = None
        
        for line_num, line in enumerate(self.lines, 1):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            
            # Check for block start
            if line.startswith('BLOCK:'):
                if current_block:
                    blocks.append(current_block)
                
                block_type = line.split(':', 1)[1]
                current_block = {
                    'type': block_type,
                    'line': line_num,
                    'params': {}
                }
            elif current_block and ':' in line:
                # Parse parameter
                key, value = line.split(':', 1)
                current_block['params'][key] = value
        
        if current_block:
            blocks.append(current_block)
        
        self.blocks = blocks
        return blocks
    
    def validate_block_structure(self) -> None:
        """Validate block structure and required parameters."""
        for block in self.blocks:
            block_type = block['type']
            line_num = block['line']
            
            # Check if block type is valid
            if block_type not in self.VALID_BLOCKS:
                self.errors.append(
                    f"Line {line_num}: Invalid block type '{block_type}'"
                )
                continue
            
            # Check required parameters
            if block_type in self.REQUIRED_PARAMS:
                required = self.REQUIRED_PARAMS[block_type]
                for param in required:
                    if param not in block['params']:
                        self.errors.append(
                            f"Line {line_num}: Block {block_type} missing required parameter '{param}'"
                        )
            
            # Validate specific block types
            if block_type == 'IF':
                operator = block['params'].get('OPERATOR', '')
                if operator and operator not in self.VALID_OPERATORS:
                    self.errors.append(
                        f"Line {line_num}: Invalid operator '{operator}' in IF block"
                    )
            
            elif block_type == 'LABEL':
                label_name = block['params'].get('NAME', '')
                if label_name:
                    self.labels.add(label_name)
            
            elif block_type == 'FUNCTION':
                func_name = block['params'].get('NAME', '')
                if func_name:
                    self.functions.add(func_name)
            
            elif block_type == 'JUMP':
                label = block['params'].get('LABEL', '')
                if label and label not in self.labels:
                    self.warnings.append(
                        f"Line {line_num}: Jump to undefined label '{label}'"
                    )
            
            elif block_type == 'CALL':
                func_name = block['params'].get('FUNCTION', '')
                if func_name and func_name not in self.functions:
                    self.warnings.append(
                        f"Line {line_num}: Call to undefined function '{func_name}'"
                    )
    
    def validate_variables(self) -> None:
        """Check for common variable usage issues."""
        variable_pattern = r'\{\{([A-Z_][A-Z0-9_]*)\}\}'
        
        for line_num, line in enumerate(self.lines, 1):
            # Check for variables without braces
            if re.search(r'[A-Z_][A-Z0-9_]*', line) and 'BLOCK:' not in line:
                # This is a simple check - could be improved
                pass
            
            # Check for malformed variable syntax
            malformed = re.findall(r'\{[^{]|\}[^}]', line)
            if malformed and '{{' in line:
                self.warnings.append(
                    f"Line {line_num}: Possible malformed variable syntax"
                )
    
    def validate_urls(self) -> None:
        """Validate URL format in GET/POST blocks."""
        url_pattern = re.compile(r'^https?://')
        
        for block in self.blocks:
            if block['type'] in ['GET', 'POST']:
                url = block['params'].get('URL', '')
                if url and not url_pattern.match(url) and not url.startswith('{{'):
                    self.warnings.append(
                        f"Line {block['line']}: URL doesn't start with http:// or https://"
                    )
    
    def validate_regex(self) -> None:
        """Check regex patterns in PARSE blocks."""
        for block in self.blocks:
            if block['type'] == 'PARSE':
                regex = block['params'].get('REGEX', '')
                if regex:
                    try:
                        re.compile(regex)
                    except re.error as e:
                        self.errors.append(
                            f"Line {block['line']}: Invalid regex pattern: {e}"
                        )
    
    def validate(self) -> Tuple[bool, List[str], List[str]]:
        """Run all validation checks."""
        self.parse_blocks()
        self.validate_block_structure()
        self.validate_variables()
        self.validate_urls()
        self.validate_regex()
        
        is_valid = len(self.errors) == 0
        return is_valid, self.errors, self.warnings
    
    def print_report(self) -> None:
        """Print validation report."""
        is_valid, errors, warnings = self.validate()
        
        print(f"\n=== Validation Report for {self.file_path} ===\n")
        
        if is_valid and not warnings:
            print("✓ Configuration is valid!")
        else:
            if errors:
                print(f"✗ Found {len(errors)} error(s):")
                for error in errors:
                    print(f"  - {error}")
                print()
            
            if warnings:
                print(f"⚠ Found {len(warnings)} warning(s):")
                for warning in warnings:
                    print(f"  - {warning}")
                print()
        
        print(f"Total blocks: {len(self.blocks)}")
        print(f"Labels defined: {len(self.labels)}")
        print(f"Functions defined: {len(self.functions)}")


def main():
    """CLI interface for validator."""
    if len(sys.argv) < 2:
        print("Usage: python validate_loli.py <loli_file>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    try:
        validator = LoliScriptValidator(file_path)
        validator.print_report()
        
        is_valid, errors, warnings = validator.validate()
        sys.exit(0 if is_valid else 1)
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
