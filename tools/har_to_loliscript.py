#!/usr/bin/env python3
"""
HAR to LoliScript Converter

This tool parses HAR (HTTP Archive) files and generates LoliScript
configurations for OpenBullet 1.

Usage:
    python har_to_loliscript.py input.har [output.loli]
    python har_to_loliscript.py input.har --filter login
    python har_to_loliscript.py input.har --interactive
"""

import json
import re
import sys
import argparse
from urllib.parse import urlparse, parse_qs, unquote
from typing import Dict, List, Optional, Tuple


class HARParser:
    """Parse HAR files and extract HTTP request/response data."""
    
    def __init__(self, har_data: dict):
        self.har_data = har_data
        self.entries = har_data.get('log', {}).get('entries', [])
    
    def get_all_entries(self) -> List[dict]:
        """Return all HAR entries."""
        return self.entries
    
    def filter_entries(self, url_filter: str = None, method_filter: str = None) -> List[dict]:
        """Filter entries by URL pattern or HTTP method."""
        filtered = self.entries
        
        if url_filter:
            filtered = [e for e in filtered if url_filter.lower() in e['request']['url'].lower()]
        
        if method_filter:
            filtered = [e for e in filtered if e['request']['method'].upper() == method_filter.upper()]
        
        return filtered
    
    def get_login_entries(self) -> List[dict]:
        """Attempt to identify login-related requests."""
        login_keywords = ['login', 'auth', 'signin', 'sign-in', 'authenticate', 
                         'session', 'token', 'oauth', 'password']
        
        login_entries = []
        for entry in self.entries:
            url = entry['request']['url'].lower()
            if any(kw in url for kw in login_keywords):
                login_entries.append(entry)
        
        return login_entries
    
    @staticmethod
    def extract_request_data(entry: dict) -> dict:
        """Extract structured data from a HAR entry."""
        request = entry['request']
        response = entry.get('response', {})
        
        return {
            'method': request.get('method', 'GET'),
            'url': request.get('url', ''),
            'headers': {h['name']: h['value'] for h in request.get('headers', [])},
            'cookies': {c['name']: c['value'] for c in request.get('cookies', [])},
            'query_params': {q['name']: q['value'] for q in request.get('queryString', [])},
            'post_data': request.get('postData', {}),
            'response_status': response.get('status', 0),
            'response_headers': {h['name']: h['value'] for h in response.get('headers', [])},
            'response_content': response.get('content', {}).get('text', ''),
            'response_mime_type': response.get('content', {}).get('mimeType', ''),
        }


class LoliScriptGenerator:
    """Generate LoliScript code from HAR data."""
    
    # Headers to skip (handled automatically or not needed)
    SKIP_HEADERS = {
        'host', 'content-length', 'connection', 'cookie', 
        'accept-encoding', 'transfer-encoding', 'upgrade-insecure-requests',
        ':method', ':path', ':scheme', ':authority'
    }
    
    # Important headers to always include
    IMPORTANT_HEADERS = [
        'user-agent', 'accept', 'accept-language', 'content-type',
        'origin', 'referer', 'authorization', 'x-csrf-token',
        'x-requested-with', 'sec-fetch-dest', 'sec-fetch-mode', 'sec-fetch-site'
    ]
    
    def __init__(self):
        self.script_lines = []
        self.variables = set()
    
    def add_comment(self, comment: str):
        """Add a comment line."""
        self.script_lines.append(f"# {comment}")
    
    def add_blank_line(self):
        """Add a blank line."""
        self.script_lines.append("")
    
    def generate_request_block(self, request_data: dict, 
                                replace_credentials: bool = True) -> List[str]:
        """Generate a REQUEST block from request data."""
        lines = []
        
        method = request_data['method']
        url = request_data['url']
        headers = request_data['headers']
        post_data = request_data.get('post_data', {})
        
        # Start REQUEST line
        lines.append(f'REQUEST {method} "{url}"')
        
        # Add headers
        for header_name in self.IMPORTANT_HEADERS:
            for name, value in headers.items():
                if name.lower() == header_name:
                    lines.append(f'  HEADER "{name}: {value}"')
                    break
        
        # Add other headers that might be important
        for name, value in headers.items():
            if name.lower() not in self.SKIP_HEADERS and \
               name.lower() not in self.IMPORTANT_HEADERS:
                # Skip some dynamic headers
                if not name.lower().startswith(':'):
                    lines.append(f'  HEADER "{name}: {value}"')
        
        # Add POST content
        if post_data:
            content = post_data.get('text', '')
            mime_type = post_data.get('mimeType', '')
            
            if replace_credentials:
                content = self._replace_credentials(content, mime_type)
            
            if content:
                # Escape quotes in content
                content = content.replace('\\', '\\\\')
                lines.append(f'  CONTENT "{content}"')
        
        return lines
    
    def _replace_credentials(self, content: str, mime_type: str) -> str:
        """Replace credential placeholders in content."""
        # Common field names for username/email
        username_fields = ['username', 'user', 'email', 'login', 'account', 
                          'user_id', 'userId', 'user_name', 'userName', 'mail']
        # Common field names for password
        password_fields = ['password', 'pass', 'pwd', 'passwd', 'secret', 
                          'credential', 'passw', 'user_password', 'userPassword']
        
        if 'json' in mime_type.lower():
            # Handle JSON content
            for field in username_fields:
                # Match "field":"value" or "field": "value"
                pattern = rf'("{field}"\s*:\s*)"([^"]*)"'
                content = re.sub(pattern, r'\1"<USER>"', content, flags=re.IGNORECASE)
            
            for field in password_fields:
                pattern = rf'("{field}"\s*:\s*)"([^"]*)"'
                content = re.sub(pattern, r'\1"<PASS>"', content, flags=re.IGNORECASE)
        else:
            # Handle form-urlencoded content
            for field in username_fields:
                pattern = rf'({field}=)[^&]*'
                content = re.sub(pattern, r'\1<USER>', content, flags=re.IGNORECASE)
            
            for field in password_fields:
                pattern = rf'({field}=)[^&]*'
                content = re.sub(pattern, r'\1<PASS>', content, flags=re.IGNORECASE)
        
        return content
    
    def generate_parse_block(self, response_content: str, 
                             response_mime: str) -> List[str]:
        """Generate PARSE blocks based on response content."""
        lines = []
        
        if not response_content:
            return lines
        
        if 'json' in response_mime.lower():
            # Try to parse JSON and find useful fields
            try:
                data = json.loads(response_content)
                json_paths = self._find_json_paths(data)
                
                for path, sample_value in json_paths[:5]:  # Limit to 5 suggestions
                    lines.append(f'# PARSE "<SOURCE>" Json "{path}" -> VAR "{self._path_to_var(path)}"')
            except json.JSONDecodeError:
                pass
        else:
            # Look for common patterns in HTML
            patterns = [
                ('csrf', r'csrf[_-]?token["\']?\s*[:=]\s*["\']([^"\']+)', 'CSRF'),
                ('token', r'token["\']?\s*[:=]\s*["\']([^"\']+)', 'TOKEN'),
                ('session', r'session[_-]?id["\']?\s*[:=]\s*["\']([^"\']+)', 'SESSION'),
            ]
            
            for name, pattern, var_name in patterns:
                if re.search(pattern, response_content, re.IGNORECASE):
                    lines.append(f'# PARSE "<SOURCE>" Regex "{pattern}" -> VAR "{var_name}"')
        
        return lines
    
    def _find_json_paths(self, data: any, prefix: str = "$") -> List[Tuple[str, any]]:
        """Recursively find JSON paths and their values."""
        paths = []
        
        if isinstance(data, dict):
            for key, value in data.items():
                current_path = f"{prefix}.{key}"
                
                # Check for interesting field names
                interesting = ['token', 'access', 'refresh', 'session', 'user', 
                             'email', 'name', 'id', 'balance', 'status']
                if any(i in key.lower() for i in interesting):
                    if isinstance(value, (str, int, float, bool)):
                        paths.append((current_path, value))
                
                # Recurse into nested objects
                if isinstance(value, dict):
                    paths.extend(self._find_json_paths(value, current_path))
                elif isinstance(value, list) and value:
                    paths.extend(self._find_json_paths(value[0], f"{current_path}[0]"))
        
        return paths
    
    def _path_to_var(self, json_path: str) -> str:
        """Convert JSON path to variable name."""
        # Extract last part of path
        parts = json_path.replace('$', '').replace('[0]', '').split('.')
        var_name = parts[-1] if parts else 'VALUE'
        return var_name.upper().replace('-', '_')
    
    def generate_keycheck_block(self, response_content: str,
                                 response_mime: str) -> List[str]:
        """Generate KEYCHECK block with common patterns."""
        lines = []
        lines.append("KEYCHECK")
        
        # Success patterns
        lines.append("  KEYCHAIN SUCCESS OR")
        if 'json' in response_mime.lower():
            lines.append('    KEY "<SOURCE>" Contains "\\"success\\":true"')
            lines.append('    KEY "<SOURCE>" Contains "\\"success\\": true"')
            lines.append('    KEY "<SOURCE>" Contains "access_token"')
            lines.append('    KEY "<RESPONSECODE>" EqualTo "200"')
        else:
            lines.append('    KEY "<SOURCE>" Contains "Welcome"')
            lines.append('    KEY "<SOURCE>" Contains "Dashboard"')
            lines.append('    KEY "<SOURCE>" Contains "Logout"')
            lines.append('    KEY "<ADDRESS>" Contains "/dashboard"')
        
        # Failure patterns
        lines.append("  KEYCHAIN FAILURE OR")
        if 'json' in response_mime.lower():
            lines.append('    KEY "<SOURCE>" Contains "\\"success\\":false"')
            lines.append('    KEY "<SOURCE>" Contains "\\"error\\":"')
            lines.append('    KEY "<SOURCE>" Contains "invalid"')
            lines.append('    KEY "<RESPONSECODE>" EqualTo "401"')
        else:
            lines.append('    KEY "<SOURCE>" Contains "Invalid"')
            lines.append('    KEY "<SOURCE>" Contains "incorrect"')
            lines.append('    KEY "<SOURCE>" Contains "wrong password"')
        
        # Rate limit / retry
        lines.append("  KEYCHAIN RETRY OR")
        lines.append('    KEY "<RESPONSECODE>" EqualTo "429"')
        lines.append('    KEY "<RESPONSECODE>" EqualTo "503"')
        
        # Ban patterns
        lines.append("  KEYCHAIN BAN OR")
        lines.append('    KEY "<RESPONSECODE>" EqualTo "403"')
        lines.append('    KEY "<SOURCE>" Contains "blocked"')
        
        return lines
    
    def generate_full_script(self, entries: List[dict], 
                            target_name: str = "TARGET") -> str:
        """Generate a complete LoliScript from HAR entries."""
        self.script_lines = []
        
        # Header
        self.add_comment("=" * 50)
        self.add_comment(f"Generated LoliScript Configuration")
        self.add_comment(f"Target: {target_name}")
        self.add_comment("=" * 50)
        self.add_blank_line()
        
        for i, entry in enumerate(entries, 1):
            request_data = HARParser.extract_request_data(entry)
            
            self.add_comment(f"Step {i}: {request_data['method']} {urlparse(request_data['url']).path}")
            
            # Add REQUEST block
            request_lines = self.generate_request_block(request_data)
            self.script_lines.extend(request_lines)
            self.add_blank_line()
            
            # Add PARSE suggestions
            parse_lines = self.generate_parse_block(
                request_data['response_content'],
                request_data['response_mime_type']
            )
            if parse_lines:
                self.add_comment("Suggested parse blocks (uncomment as needed):")
                self.script_lines.extend(parse_lines)
                self.add_blank_line()
        
        # Add KEYCHECK
        if entries:
            last_request = HARParser.extract_request_data(entries[-1])
            self.add_comment("Determine result")
            keycheck_lines = self.generate_keycheck_block(
                last_request['response_content'],
                last_request['response_mime_type']
            )
            self.script_lines.extend(keycheck_lines)
        
        return '\n'.join(self.script_lines)


def load_har_file(file_path: str) -> dict:
    """Load and parse a HAR file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
        # Handle potential BOM
        if content.startswith('\ufeff'):
            content = content[1:]
        
        return json.loads(content)


def interactive_mode(parser: HARParser, generator: LoliScriptGenerator):
    """Interactive mode for selecting requests to convert."""
    entries = parser.get_all_entries()
    
    print(f"\nFound {len(entries)} requests in HAR file.\n")
    print("=" * 60)
    
    for i, entry in enumerate(entries):
        request_data = HARParser.extract_request_data(entry)
        method = request_data['method']
        url = request_data['url']
        status = request_data['response_status']
        
        # Truncate URL for display
        parsed = urlparse(url)
        display_url = f"{parsed.netloc}{parsed.path}"
        if len(display_url) > 50:
            display_url = display_url[:47] + "..."
        
        print(f"[{i:3d}] {method:6s} {status:3d} {display_url}")
    
    print("=" * 60)
    print("\nEnter request numbers to include (comma-separated, e.g., '0,1,2')")
    print("Or 'login' to auto-detect login requests")
    print("Or 'all' for all requests")
    print("Or 'q' to quit\n")
    
    while True:
        selection = input("Selection: ").strip().lower()
        
        if selection == 'q':
            return None
        
        if selection == 'all':
            return entries
        
        if selection == 'login':
            login_entries = parser.get_login_entries()
            if login_entries:
                print(f"\nFound {len(login_entries)} login-related requests:")
                for entry in login_entries:
                    print(f"  - {entry['request']['method']} {entry['request']['url']}")
                return login_entries
            else:
                print("No login requests detected. Try manual selection.")
                continue
        
        try:
            indices = [int(x.strip()) for x in selection.split(',')]
            selected = [entries[i] for i in indices if 0 <= i < len(entries)]
            if selected:
                return selected
            print("No valid selections. Try again.")
        except ValueError:
            print("Invalid input. Enter numbers separated by commas.")


def main():
    parser = argparse.ArgumentParser(
        description='Convert HAR files to LoliScript configurations'
    )
    parser.add_argument('input', help='Input HAR file path')
    parser.add_argument('output', nargs='?', help='Output LoliScript file path')
    parser.add_argument('--filter', '-f', help='Filter requests by URL keyword')
    parser.add_argument('--method', '-m', help='Filter by HTTP method (GET, POST, etc.)')
    parser.add_argument('--interactive', '-i', action='store_true', 
                       help='Interactive mode for request selection')
    parser.add_argument('--login', '-l', action='store_true',
                       help='Auto-detect and convert login requests')
    
    args = parser.parse_args()
    
    # Load HAR file
    try:
        har_data = load_har_file(args.input)
        print(f"Loaded HAR file: {args.input}")
    except FileNotFoundError:
        print(f"Error: File not found: {args.input}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in HAR file: {e}")
        sys.exit(1)
    
    har_parser = HARParser(har_data)
    generator = LoliScriptGenerator()
    
    # Select entries to convert
    if args.interactive:
        entries = interactive_mode(har_parser, generator)
        if entries is None:
            print("Cancelled.")
            sys.exit(0)
    elif args.login:
        entries = har_parser.get_login_entries()
        if not entries:
            print("No login requests detected. Try --interactive mode.")
            sys.exit(1)
        print(f"Found {len(entries)} login-related requests")
    elif args.filter or args.method:
        entries = har_parser.filter_entries(args.filter, args.method)
        print(f"Found {len(entries)} matching requests")
    else:
        entries = har_parser.get_all_entries()
        print(f"Found {len(entries)} total requests")
    
    if not entries:
        print("No requests to convert.")
        sys.exit(1)
    
    # Determine target name from URL
    if entries:
        first_url = entries[0]['request']['url']
        target_name = urlparse(first_url).netloc
    else:
        target_name = "TARGET"
    
    # Generate script
    script = generator.generate_full_script(entries, target_name)
    
    # Output
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(script)
        print(f"\nLoliScript saved to: {args.output}")
    else:
        print("\n" + "=" * 60)
        print("GENERATED LOLISCRIPT")
        print("=" * 60 + "\n")
        print(script)
        print("\n" + "=" * 60)


if __name__ == '__main__':
    main()
