#!/usr/bin/env python3
"""
HAR to LoliScript Converter
Converts HAR file data into LoliScript configuration blocks.
"""

import json
import sys
import argparse
from har_parser import HARParser
from typing import List, Dict, Optional


class HARToLoliConverter:
    """Converts HAR file entries to LoliScript blocks."""
    
    def __init__(self, har_parser: HARParser):
        """Initialize converter with HAR parser."""
        self.parser = har_parser
    
    def generate_get_block(self, request_info: Dict) -> str:
        """Generate a GET block from request info."""
        lines = ["BLOCK:GET"]
        lines.append(f"URL:{request_info['url']}")
        
        if request_info['headers']:
            headers_str = self.parser.format_headers_for_loli(request_info['headers'])
            lines.append(f"HEADERS:{headers_str}")
        
        if request_info['cookies']:
            cookies_str = self.parser.format_cookies_for_loli(request_info['cookies'])
            lines.append(f"COOKIES:{cookies_str}")
        
        lines.append("DESTINATION:RESPONSE")
        lines.append("")  # Empty line between blocks
        
        return "\n".join(lines)
    
    def generate_post_block(self, request_info: Dict) -> str:
        """Generate a POST block from request info."""
        lines = ["BLOCK:POST"]
        lines.append(f"URL:{request_info['url']}")
        
        # Determine content type
        content_type = request_info['headers'].get('Content-Type', 'application/x-www-form-urlencoded')
        if 'application/json' in content_type:
            content_type_header = 'application/json'
        elif 'application/x-www-form-urlencoded' in content_type:
            content_type_header = 'application/x-www-form-urlencoded'
        else:
            content_type_header = content_type
        
        # Format headers
        headers = request_info['headers'].copy()
        if 'Content-Type' not in headers:
            headers['Content-Type'] = content_type_header
        
        headers_str = self.parser.format_headers_for_loli(headers)
        lines.append(f"HEADERS:{headers_str}")
        
        # Format POST data
        if request_info['post_data']:
            if isinstance(request_info['post_data'], dict):
                # Convert to variable format for dynamic values
                post_content = []
                for key, value in request_info['post_data'].items():
                    # Check if this looks like a credential field
                    if key.lower() in ['username', 'user', 'email', 'password', 'pass']:
                        var_name = key.upper()
                        if var_name == 'USER':
                            var_name = 'USERNAME'
                        elif var_name == 'PASS':
                            var_name = 'PASSWORD'
                        post_content.append(f"{key}={{{{var_name}}}}")
                    else:
                        post_content.append(f"{key}={value}")
                content = '&'.join(post_content)
            else:
                content = str(request_info['post_data'])
            
            lines.append(f"CONTENT:{content}")
        
        if request_info['cookies']:
            cookies_str = self.parser.format_cookies_for_loli(request_info['cookies'])
            lines.append(f"COOKIES:{cookies_str}")
        
        lines.append("DESTINATION:RESPONSE")
        lines.append("")
        
        return "\n".join(lines)
    
    def generate_parse_block(self, regex_pattern: str, destination: str, source: str = "{{RESPONSESOURCE}}") -> str:
        """Generate a PARSE block."""
        lines = [
            "BLOCK:PARSE",
            f"SOURCE:{source}",
            f"REGEX:{regex_pattern}",
            f"DESTINATION:{destination}",
            ""
        ]
        return "\n".join(lines)
    
    def generate_set_block(self, variable: str, value: str) -> str:
        """Generate a SET block."""
        lines = [
            "BLOCK:SET",
            f"VARIABLE:{variable}",
            f"VALUE:{value}",
            ""
        ]
        return "\n".join(lines)
    
    def generate_if_block(self, variable: str, operator: str, value: str, 
                         then_label: str, else_label: Optional[str] = None) -> str:
        """Generate an IF block."""
        lines = [
            "BLOCK:IF",
            f"VARIABLE:{{{variable}}}",
            f"OPERATOR:{operator}",
            f"VALUE:{value}",
            f"THEN:{then_label}"
        ]
        if else_label:
            lines.append(f"ELSE:{else_label}")
        lines.append("")
        return "\n".join(lines)
    
    def generate_label_block(self, name: str) -> str:
        """Generate a LABEL block."""
        lines = [
            "BLOCK:LABEL",
            f"NAME:{name}",
            ""
        ]
        return "\n".join(lines)
    
    def generate_sleep_block(self, time_ms: int) -> str:
        """Generate a SLEEP block."""
        lines = [
            "BLOCK:SLEEP",
            f"TIME:{time_ms}",
            ""
        ]
        return "\n".join(lines)
    
    def convert_request(self, request_info: Dict, extract_tokens: bool = True) -> str:
        """Convert a single request to LoliScript blocks."""
        blocks = []
        
        method = request_info['method']
        
        if method == 'GET':
            blocks.append(self.generate_get_block(request_info))
        elif method == 'POST':
            blocks.append(self.generate_post_block(request_info))
        
        # Add response code check
        blocks.append(self.generate_if_block(
            "RESPONSECODE",
            "EQUALS",
            str(request_info.get('response_code', 200)),
            "SUCCESS",
            "ERROR"
        ))
        
        # Add label for success
        blocks.append(self.generate_label_block("SUCCESS"))
        
        # Extract cookies if present
        if request_info.get('response_cookies'):
            # Generate parse block for cookies (simplified)
            blocks.append("# Extract cookies from response")
            blocks.append(self.generate_set_block(
                "RESPONSE_COOKIES",
                "{{RESPONSECOOKIES}}"
            ))
        
        return "\n".join(blocks)
    
    def generate_login_flow(self, login_request: Dict) -> str:
        """Generate a complete login flow from a login request."""
        blocks = []
        
        # Step 1: Get login page (if needed, we might need to find it)
        blocks.append("# Step 1: Load login page")
        blocks.append("BLOCK:GET")
        # Extract base URL
        from urllib.parse import urlparse
        parsed_url = urlparse(login_request['url'])
        base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
        login_page_url = f"{base_url}/login"  # Default assumption
        blocks.append(f"URL:{login_page_url}")
        blocks.append("DESTINATION:LOGIN_PAGE")
        blocks.append("")
        
        # Step 2: Parse CSRF token or session token (if present)
        blocks.append("# Step 2: Extract CSRF token")
        blocks.append(self.generate_parse_block(
            r'name="csrf_token" value="([^"]+)"',
            "CSRF_TOKEN",
            "{{RESPONSESOURCE}}"
        ))
        
        # Alternative: Extract from meta tag
        blocks.append("# Alternative: Extract from meta tag")
        blocks.append("BLOCK:PARSE")
        blocks.append("SOURCE:{{RESPONSESOURCE}}")
        blocks.append('REGEX:<meta name="csrf-token" content="([^"]+)"')
        blocks.append("DESTINATION:CSRF_TOKEN")
        blocks.append("")
        
        # Step 3: Perform login POST
        blocks.append("# Step 3: Perform login")
        blocks.append(self.generate_post_block(login_request))
        
        # Step 4: Check login success
        blocks.append("# Step 4: Check login response")
        blocks.append(self.generate_if_block(
            "RESPONSECODE",
            "EQUALS",
            "200",
            "CHECK_SUCCESS",
            "LOGIN_FAILED"
        ))
        
        # Step 5: Extract session cookies
        blocks.append(self.generate_label_block("CHECK_SUCCESS"))
        blocks.append("# Extract session cookies")
        blocks.append(self.generate_set_block(
            "SESSION_COOKIES",
            "{{RESPONSECOOKIES}}"
        ))
        
        # Step 6: Verify login (check for success indicators)
        blocks.append("# Verify login success")
        blocks.append(self.generate_parse_block(
            r'(success|dashboard|welcome|logout)',
            "LOGIN_INDICATOR",
            "{{RESPONSESOURCE}}"
        ))
        
        blocks.append(self.generate_if_block(
            "LOGIN_INDICATOR",
            "CONTAINS",
            "success",
            "LOGIN_SUCCESS",
            "LOGIN_FAILED"
        ))
        
        blocks.append(self.generate_label_block("LOGIN_SUCCESS"))
        blocks.append("# Login successful - proceed with authenticated requests")
        blocks.append("")
        
        blocks.append(self.generate_label_block("LOGIN_FAILED"))
        blocks.append("# Login failed - handle error")
        blocks.append("")
        
        return "\n".join(blocks)
    
    def generate_complete_config(self, target_domain: Optional[str] = None, 
                                 focus_login: bool = True) -> str:
        """Generate a complete LoliScript configuration from HAR file."""
        config_blocks = []
        
        config_blocks.append("# LoliScript Configuration")
        config_blocks.append("# Generated from HAR file")
        config_blocks.append("")
        
        if focus_login:
            login_requests = self.parser.find_login_requests()
            if login_requests:
                config_blocks.append("# === LOGIN FLOW ===")
                config_blocks.append(self.generate_login_flow(login_requests[0]))
                config_blocks.append("")
            else:
                config_blocks.append("# No login requests found in HAR file")
                config_blocks.append("")
        
        # Get all requests (optionally filtered by domain)
        if target_domain:
            requests = self.parser.get_requests_by_domain(target_domain)
        else:
            requests = self.parser.get_all_requests()
        
        if not focus_login:
            config_blocks.append("# === ALL REQUESTS ===")
            for i, req in enumerate(requests, 1):
                config_blocks.append(f"# Request {i}: {req['method']} {req['url']}")
                config_blocks.append(self.convert_request(req))
                config_blocks.append("")
        
        return "\n".join(config_blocks)


def main():
    """CLI interface for HAR to LoliScript converter."""
    parser = argparse.ArgumentParser(
        description='Convert HAR file to LoliScript configuration'
    )
    parser.add_argument('har_file', help='Path to HAR file')
    parser.add_argument('-o', '--output', help='Output file path (default: stdout)')
    parser.add_argument('-d', '--domain', help='Filter requests by domain')
    parser.add_argument('--login-only', action='store_true', 
                       help='Generate login flow only')
    parser.add_argument('--all-requests', action='store_true',
                       help='Include all requests (not just login)')
    
    args = parser.parse_args()
    
    try:
        har_parser = HARParser(args.har_file)
        converter = HARToLoliConverter(har_parser)
        
        focus_login = args.login_only or not args.all_requests
        config = converter.generate_complete_config(
            target_domain=args.domain,
            focus_login=focus_login
        )
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(config)
            print(f"Configuration written to {args.output}")
        else:
            print(config)
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
