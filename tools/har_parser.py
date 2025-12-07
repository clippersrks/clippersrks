#!/usr/bin/env python3
"""
HAR (HTTP Archive) File Parser
Extracts key information from .HAR files for LoliScript configuration generation.
"""

import json
import sys
from typing import Dict, List, Optional, Any
from urllib.parse import urlparse, parse_qs, urlencode


class HARParser:
    """Parser for HAR files to extract HTTP request/response data."""
    
    def __init__(self, har_file_path: str):
        """Initialize parser with HAR file path."""
        self.har_file_path = har_file_path
        self.har_data = None
        self.entries = []
        self.load_har()
    
    def load_har(self) -> None:
        """Load and parse HAR file."""
        try:
            with open(self.har_file_path, 'r', encoding='utf-8') as f:
                self.har_data = json.load(f)
            
            if 'log' in self.har_data and 'entries' in self.har_data['log']:
                self.entries = self.har_data['log']['entries']
            else:
                raise ValueError("Invalid HAR file structure: missing log.entries")
        except FileNotFoundError:
            raise FileNotFoundError(f"HAR file not found: {self.har_file_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in HAR file: {e}")
    
    def get_entries(self) -> List[Dict]:
        """Get all entries from the HAR file."""
        return self.entries
    
    def extract_request_info(self, entry: Dict) -> Dict[str, Any]:
        """Extract request information from a HAR entry."""
        request = entry.get('request', {})
        response = entry.get('response', {})
        
        # Extract URL
        url = request.get('url', '')
        
        # Extract method
        method = request.get('method', 'GET').upper()
        
        # Extract headers
        headers = {}
        for header in request.get('headers', []):
            headers[header['name']] = header['value']
        
        # Extract cookies
        cookies = {}
        for cookie in request.get('cookies', []):
            cookies[cookie['name']] = cookie['value']
        
        # Extract query string parameters
        query_string = []
        for param in request.get('queryString', []):
            query_string.append(f"{param['name']}={param['value']}")
        
        # Extract POST data
        post_data = None
        post_text = None
        if method == 'POST':
            post_data_obj = request.get('postData', {})
            post_text = post_data_obj.get('text', '')
            post_mime_type = post_data_obj.get('mimeType', '')
            
            # Parse form data
            if 'application/x-www-form-urlencoded' in post_mime_type:
                post_data = {}
                for param in post_data_obj.get('params', []):
                    post_data[param['name']] = param['value']
            elif 'application/json' in post_mime_type:
                try:
                    post_data = json.loads(post_text)
                except:
                    post_data = post_text
        
        # Extract response info
        response_code = response.get('status', 0)
        response_headers = {}
        for header in response.get('headers', []):
            response_headers[header['name']] = header['value']
        
        response_cookies = {}
        for cookie in response.get('cookies', []):
            response_cookies[cookie['name']] = cookie['value']
        
        response_content = None
        content_obj = response.get('content', {})
        if content_obj:
            response_content = content_obj.get('text', '')
            if content_obj.get('encoding') == 'base64':
                import base64
                try:
                    response_content = base64.b64decode(response_content).decode('utf-8')
                except:
                    pass
        
        return {
            'url': url,
            'method': method,
            'headers': headers,
            'cookies': cookies,
            'query_string': query_string,
            'post_data': post_data,
            'post_text': post_text,
            'response_code': response_code,
            'response_headers': response_headers,
            'response_cookies': response_cookies,
            'response_content': response_content,
            'timestamp': entry.get('startedDateTime', ''),
        }
    
    def find_login_requests(self) -> List[Dict]:
        """Find potential login requests based on URL patterns and POST data."""
        login_keywords = ['login', 'signin', 'auth', 'authenticate', 'session']
        login_requests = []
        
        for entry in self.entries:
            request_info = self.extract_request_info(entry)
            url_lower = request_info['url'].lower()
            
            # Check if URL contains login keywords
            if any(keyword in url_lower for keyword in login_keywords):
                login_requests.append(request_info)
            # Check if POST data contains username/password fields
            elif request_info['method'] == 'POST':
                post_data = request_info['post_data']
                if isinstance(post_data, dict):
                    if any(key.lower() in ['username', 'user', 'email', 'password', 'pass'] 
                           for key in post_data.keys()):
                        login_requests.append(request_info)
                elif isinstance(post_data, str):
                    if any(keyword in post_data.lower() for keyword in ['username', 'password', 'email']):
                        login_requests.append(request_info)
        
        return login_requests
    
    def get_all_requests(self) -> List[Dict]:
        """Get all requests from the HAR file."""
        return [self.extract_request_info(entry) for entry in self.entries]
    
    def get_requests_by_domain(self, domain: str) -> List[Dict]:
        """Get all requests for a specific domain."""
        domain_requests = []
        for entry in self.entries:
            request_info = self.extract_request_info(entry)
            parsed_url = urlparse(request_info['url'])
            if domain in parsed_url.netloc:
                domain_requests.append(request_info)
        return domain_requests
    
    def format_headers_for_loli(self, headers: Dict) -> str:
        """Format headers for LoliScript format (pipe-separated)."""
        return '|'.join([f"{k}:{v}" for k, v in headers.items()])
    
    def format_cookies_for_loli(self, cookies: Dict) -> str:
        """Format cookies for LoliScript format (pipe-separated)."""
        return '|'.join([f"{k}={v}" for k, v in cookies.items()])
    
    def format_post_data_for_loli(self, post_data: Any) -> str:
        """Format POST data for LoliScript format."""
        if isinstance(post_data, dict):
            # Convert dict to URL-encoded string
            return '&'.join([f"{k}={v}" for k, v in post_data.items()])
        elif isinstance(post_data, str):
            return post_data
        else:
            return str(post_data)
    
    def generate_summary(self) -> Dict:
        """Generate a summary of the HAR file."""
        all_requests = self.get_all_requests()
        login_requests = self.find_login_requests()
        
        domains = set()
        methods = {}
        for req in all_requests:
            parsed_url = urlparse(req['url'])
            domains.add(parsed_url.netloc)
            methods[req['method']] = methods.get(req['method'], 0) + 1
        
        return {
            'total_requests': len(all_requests),
            'domains': sorted(list(domains)),
            'methods': methods,
            'login_requests': len(login_requests),
            'login_request_details': login_requests,
        }


def main():
    """CLI interface for HAR parser."""
    if len(sys.argv) < 2:
        print("Usage: python har_parser.py <har_file> [options]")
        print("\nOptions:")
        print("  --summary          Show summary of HAR file")
        print("  --login            Show login requests only")
        print("  --domain <domain>  Filter requests by domain")
        print("  --all              Show all requests")
        sys.exit(1)
    
    har_file = sys.argv[1]
    
    try:
        parser = HARParser(har_file)
        
        if '--summary' in sys.argv:
            summary = parser.generate_summary()
            print("\n=== HAR File Summary ===")
            print(f"Total Requests: {summary['total_requests']}")
            print(f"Domains: {', '.join(summary['domains'])}")
            print(f"Methods: {summary['methods']}")
            print(f"Login Requests Found: {summary['login_requests']}")
            
            if summary['login_request_details']:
                print("\n=== Login Requests ===")
                for i, req in enumerate(summary['login_request_details'], 1):
                    print(f"\n{i}. {req['method']} {req['url']}")
                    if req['post_data']:
                        print(f"   POST Data: {req['post_data']}")
        
        elif '--login' in sys.argv:
            login_requests = parser.find_login_requests()
            print(f"\n=== Found {len(login_requests)} Login Request(s) ===\n")
            for i, req in enumerate(login_requests, 1):
                print(f"{i}. {req['method']} {req['url']}")
                print(f"   Headers: {parser.format_headers_for_loli(req['headers'])}")
                if req['cookies']:
                    print(f"   Cookies: {parser.format_cookies_for_loli(req['cookies'])}")
                if req['post_data']:
                    print(f"   POST Data: {parser.format_post_data_for_loli(req['post_data'])}")
                print()
        
        elif '--domain' in sys.argv:
            domain_idx = sys.argv.index('--domain')
            if domain_idx + 1 < len(sys.argv):
                domain = sys.argv[domain_idx + 1]
                requests = parser.get_requests_by_domain(domain)
                print(f"\n=== Requests for {domain} ===\n")
                for i, req in enumerate(requests, 1):
                    print(f"{i}. {req['method']} {req['url']}")
        
        elif '--all' in sys.argv:
            all_requests = parser.get_all_requests()
            print(f"\n=== All Requests ({len(all_requests)}) ===\n")
            for i, req in enumerate(all_requests, 1):
                print(f"{i}. {req['method']} {req['url']}")
                if req['post_data']:
                    print(f"   POST: {req['post_data']}")
        
        else:
            # Default: show summary
            summary = parser.generate_summary()
            print("\n=== HAR File Summary ===")
            print(f"Total Requests: {summary['total_requests']}")
            print(f"Domains: {', '.join(summary['domains'])}")
            print(f"Login Requests: {summary['login_requests']}")
            print("\nUse --summary, --login, --domain, or --all for more details")
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
