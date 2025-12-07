#!/usr/bin/env python3
"""
HAR File Analyzer

Analyzes HAR files to extract useful information for creating
LoliScript configurations. Identifies authentication flows,
tokens, and key patterns.

Usage:
    python har_analyzer.py input.har
    python har_analyzer.py input.har --detailed
    python har_analyzer.py input.har --export analysis.json
"""

import json
import re
import sys
import argparse
from urllib.parse import urlparse, parse_qs
from collections import defaultdict
from typing import Dict, List, Set, Tuple


class HARAnalyzer:
    """Comprehensive HAR file analyzer."""
    
    def __init__(self, har_data: dict):
        self.har_data = har_data
        self.entries = har_data.get('log', {}).get('entries', [])
        self.analysis = {}
    
    def analyze(self) -> dict:
        """Perform complete analysis."""
        self.analysis = {
            'summary': self._analyze_summary(),
            'domains': self._analyze_domains(),
            'authentication': self._analyze_authentication(),
            'tokens': self._analyze_tokens(),
            'cookies': self._analyze_cookies(),
            'forms': self._analyze_forms(),
            'api_endpoints': self._analyze_api_endpoints(),
            'security': self._analyze_security(),
            'recommendations': self._generate_recommendations(),
        }
        return self.analysis
    
    def _analyze_summary(self) -> dict:
        """Generate summary statistics."""
        methods = defaultdict(int)
        status_codes = defaultdict(int)
        content_types = defaultdict(int)
        
        for entry in self.entries:
            methods[entry['request']['method']] += 1
            status_codes[entry['response']['status']] += 1
            
            content_type = entry['response'].get('content', {}).get('mimeType', 'unknown')
            content_types[content_type.split(';')[0]] += 1
        
        return {
            'total_requests': len(self.entries),
            'methods': dict(methods),
            'status_codes': dict(status_codes),
            'content_types': dict(content_types),
        }
    
    def _analyze_domains(self) -> List[dict]:
        """Analyze domains and endpoints."""
        domains = defaultdict(lambda: {'count': 0, 'endpoints': set()})
        
        for entry in self.entries:
            url = entry['request']['url']
            parsed = urlparse(url)
            domain = parsed.netloc
            path = parsed.path
            
            domains[domain]['count'] += 1
            domains[domain]['endpoints'].add(path)
        
        return [
            {
                'domain': domain,
                'request_count': data['count'],
                'unique_endpoints': len(data['endpoints']),
                'endpoints': list(data['endpoints'])[:10],  # Top 10
            }
            for domain, data in sorted(domains.items(), key=lambda x: -x[1]['count'])
        ]
    
    def _analyze_authentication(self) -> dict:
        """Identify authentication-related requests."""
        auth_patterns = {
            'login': r'login|signin|sign-in|authenticate|auth/token',
            'logout': r'logout|signout|sign-out',
            'register': r'register|signup|sign-up|create.?account',
            'password': r'password|reset|forgot|recover',
            'oauth': r'oauth|authorize|callback|token',
            'session': r'session|refresh',
        }
        
        auth_requests = defaultdict(list)
        
        for entry in self.entries:
            url = entry['request']['url'].lower()
            method = entry['request']['method']
            
            for auth_type, pattern in auth_patterns.items():
                if re.search(pattern, url, re.IGNORECASE):
                    auth_requests[auth_type].append({
                        'method': method,
                        'url': entry['request']['url'],
                        'status': entry['response']['status'],
                    })
        
        # Identify the main login flow
        login_flow = []
        if auth_requests.get('login'):
            # Find POST to login as main request
            for req in auth_requests['login']:
                if req['method'] == 'POST':
                    login_flow.append(req)
        
        return {
            'auth_requests': dict(auth_requests),
            'probable_login_flow': login_flow,
            'has_oauth': bool(auth_requests.get('oauth')),
            'has_2fa': self._detect_2fa(),
        }
    
    def _detect_2fa(self) -> bool:
        """Detect if 2FA is present in the flow."""
        tfa_patterns = [
            r'2fa', r'two.?factor', r'mfa', r'multi.?factor',
            r'otp', r'one.?time', r'verification.?code', r'sms.?code',
            r'authenticator', r'totp'
        ]
        
        for entry in self.entries:
            url = entry['request']['url'].lower()
            response = entry['response'].get('content', {}).get('text', '').lower()
            
            for pattern in tfa_patterns:
                if re.search(pattern, url) or re.search(pattern, response):
                    return True
        
        return False
    
    def _analyze_tokens(self) -> dict:
        """Find tokens in requests and responses."""
        token_patterns = {
            'csrf': r'csrf[_-]?token|_token|csrfmiddlewaretoken',
            'jwt': r'eyJ[A-Za-z0-9-_]+\.eyJ[A-Za-z0-9-_]+\.[A-Za-z0-9-_.+/=]+',
            'bearer': r'[Bb]earer\s+([A-Za-z0-9-_.]+)',
            'session': r'session[_-]?id|PHPSESSID|JSESSIONID|ASP\.NET_SessionId',
            'api_key': r'api[_-]?key|apikey|x-api-key',
        }
        
        found_tokens = defaultdict(list)
        
        for entry in self.entries:
            # Check request headers
            for header in entry['request'].get('headers', []):
                name = header['name'].lower()
                value = header['value']
                
                for token_type, pattern in token_patterns.items():
                    if re.search(pattern, name, re.IGNORECASE) or \
                       re.search(pattern, value, re.IGNORECASE):
                        found_tokens[token_type].append({
                            'location': 'request_header',
                            'name': header['name'],
                            'sample': value[:50] + '...' if len(value) > 50 else value,
                        })
            
            # Check response content
            response_text = entry['response'].get('content', {}).get('text', '')
            if response_text:
                for token_type, pattern in token_patterns.items():
                    matches = re.findall(pattern, response_text[:5000])  # Limit search
                    for match in matches[:3]:  # Limit matches
                        sample = match if isinstance(match, str) else match[0] if match else ''
                        if sample and len(sample) > 10:
                            found_tokens[token_type].append({
                                'location': 'response_body',
                                'url': entry['request']['url'],
                                'sample': sample[:50] + '...' if len(sample) > 50 else sample,
                            })
        
        return dict(found_tokens)
    
    def _analyze_cookies(self) -> dict:
        """Analyze cookie patterns."""
        cookies_set = {}
        cookies_sent = {}
        
        for entry in self.entries:
            url = entry['request']['url']
            
            # Cookies sent in request
            for cookie in entry['request'].get('cookies', []):
                if cookie['name'] not in cookies_sent:
                    cookies_sent[cookie['name']] = {
                        'first_seen': url,
                        'sample_value': cookie['value'][:30],
                    }
            
            # Cookies set in response
            for header in entry['response'].get('headers', []):
                if header['name'].lower() == 'set-cookie':
                    cookie_str = header['value']
                    cookie_name = cookie_str.split('=')[0] if '=' in cookie_str else cookie_str
                    
                    cookies_set[cookie_name] = {
                        'set_by': url,
                        'full_header': cookie_str[:100],
                    }
        
        return {
            'cookies_set': cookies_set,
            'cookies_sent': cookies_sent,
            'session_cookies': [
                name for name in cookies_set
                if any(kw in name.lower() for kw in ['session', 'sid', 'token', 'auth'])
            ],
        }
    
    def _analyze_forms(self) -> List[dict]:
        """Analyze form submissions."""
        forms = []
        
        for entry in self.entries:
            if entry['request']['method'] == 'POST':
                post_data = entry['request'].get('postData', {})
                
                if post_data:
                    mime_type = post_data.get('mimeType', '')
                    text = post_data.get('text', '')
                    
                    fields = []
                    if 'urlencoded' in mime_type.lower() or 'form' in mime_type.lower():
                        # Parse URL-encoded form
                        pairs = text.split('&')
                        for pair in pairs:
                            if '=' in pair:
                                name = pair.split('=')[0]
                                fields.append(name)
                    elif 'json' in mime_type.lower():
                        # Parse JSON
                        try:
                            data = json.loads(text)
                            if isinstance(data, dict):
                                fields = list(data.keys())
                        except:
                            pass
                    
                    # Identify credential fields
                    username_fields = [f for f in fields if any(
                        kw in f.lower() for kw in ['user', 'email', 'login', 'account']
                    )]
                    password_fields = [f for f in fields if any(
                        kw in f.lower() for kw in ['pass', 'pwd', 'secret']
                    )]
                    
                    forms.append({
                        'url': entry['request']['url'],
                        'content_type': mime_type,
                        'fields': fields,
                        'username_fields': username_fields,
                        'password_fields': password_fields,
                        'is_login_form': bool(username_fields and password_fields),
                    })
        
        return forms
    
    def _analyze_api_endpoints(self) -> List[dict]:
        """Identify API endpoints."""
        api_patterns = ['/api/', '/v1/', '/v2/', '/v3/', '/rest/', '/graphql']
        
        api_endpoints = []
        for entry in self.entries:
            url = entry['request']['url']
            
            if any(pattern in url.lower() for pattern in api_patterns):
                api_endpoints.append({
                    'method': entry['request']['method'],
                    'url': url,
                    'status': entry['response']['status'],
                    'response_type': entry['response'].get('content', {}).get('mimeType', ''),
                })
        
        return api_endpoints
    
    def _analyze_security(self) -> dict:
        """Analyze security-related aspects."""
        security_headers = {}
        
        for entry in self.entries:
            for header in entry['response'].get('headers', []):
                name = header['name'].lower()
                
                if name in ['x-frame-options', 'x-xss-protection', 
                           'x-content-type-options', 'strict-transport-security',
                           'content-security-policy']:
                    security_headers[name] = header['value']
        
        # Check for HTTPS
        urls = [e['request']['url'] for e in self.entries]
        https_count = sum(1 for u in urls if u.startswith('https://'))
        
        return {
            'security_headers': security_headers,
            'https_usage': f"{https_count}/{len(urls)} requests use HTTPS",
            'uses_csrf': any('csrf' in str(e).lower() for e in self.entries),
        }
    
    def _generate_recommendations(self) -> List[str]:
        """Generate LoliScript recommendations based on analysis."""
        recommendations = []
        
        # Check for CSRF
        tokens = self._analyze_tokens()
        if 'csrf' in tokens:
            recommendations.append(
                "CSRF tokens detected. You'll need a GET request first to extract "
                "the token, then include it in the POST request."
            )
        
        # Check for JSON API
        forms = self._analyze_forms()
        json_forms = [f for f in forms if 'json' in f.get('content_type', '').lower()]
        if json_forms:
            recommendations.append(
                "JSON API detected. Use Content-Type: application/json and "
                "format credentials as JSON in CONTENT block."
            )
        
        # Check for cookies
        cookies = self._analyze_cookies()
        if cookies['session_cookies']:
            recommendations.append(
                f"Session cookies detected: {', '.join(cookies['session_cookies'])}. "
                "OpenBullet handles cookies automatically between requests."
            )
        
        # Check for 2FA
        auth = self._analyze_authentication()
        if auth['has_2fa']:
            recommendations.append(
                "2FA/MFA flow detected. Consider adding CUSTOM keychain for "
                "2FA-required responses."
            )
        
        # Check for OAuth
        if auth['has_oauth']:
            recommendations.append(
                "OAuth flow detected. May need to handle authorization code or "
                "token refresh flows."
            )
        
        return recommendations
    
    def print_report(self, detailed: bool = False):
        """Print analysis report."""
        if not self.analysis:
            self.analyze()
        
        print("\n" + "=" * 60)
        print("HAR FILE ANALYSIS REPORT")
        print("=" * 60)
        
        # Summary
        summary = self.analysis['summary']
        print(f"\n📊 SUMMARY")
        print(f"   Total Requests: {summary['total_requests']}")
        print(f"   Methods: {summary['methods']}")
        print(f"   Status Codes: {summary['status_codes']}")
        
        # Domains
        print(f"\n🌐 DOMAINS")
        for domain in self.analysis['domains'][:5]:
            print(f"   {domain['domain']}: {domain['request_count']} requests, "
                  f"{domain['unique_endpoints']} endpoints")
        
        # Authentication
        auth = self.analysis['authentication']
        print(f"\n🔐 AUTHENTICATION")
        if auth['probable_login_flow']:
            print("   Login requests found:")
            for req in auth['probable_login_flow'][:3]:
                print(f"   - {req['method']} {req['url'][:60]}...")
        else:
            print("   No login requests detected")
        print(f"   Has OAuth: {auth['has_oauth']}")
        print(f"   Has 2FA: {auth['has_2fa']}")
        
        # Tokens
        tokens = self.analysis['tokens']
        print(f"\n🔑 TOKENS FOUND")
        for token_type, instances in tokens.items():
            print(f"   {token_type}: {len(instances)} instance(s)")
            if detailed and instances:
                for inst in instances[:2]:
                    print(f"      - {inst['location']}: {inst.get('sample', '')[:40]}")
        
        # Forms
        forms = self.analysis['forms']
        login_forms = [f for f in forms if f['is_login_form']]
        print(f"\n📝 FORMS")
        print(f"   Total POST requests: {len(forms)}")
        print(f"   Login forms detected: {len(login_forms)}")
        if login_forms and detailed:
            for form in login_forms[:3]:
                print(f"   - {form['url'][:60]}")
                print(f"     Username field: {form['username_fields']}")
                print(f"     Password field: {form['password_fields']}")
        
        # Cookies
        cookies = self.analysis['cookies']
        print(f"\n🍪 COOKIES")
        print(f"   Cookies set: {len(cookies['cookies_set'])}")
        print(f"   Session cookies: {cookies['session_cookies']}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS")
        for i, rec in enumerate(self.analysis['recommendations'], 1):
            print(f"   {i}. {rec}")
        
        print("\n" + "=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description='Analyze HAR files for LoliScript creation'
    )
    parser.add_argument('input', help='Input HAR file path')
    parser.add_argument('--detailed', '-d', action='store_true',
                       help='Show detailed analysis')
    parser.add_argument('--export', '-e', help='Export analysis to JSON file')
    parser.add_argument('--json', '-j', action='store_true',
                       help='Output as JSON to stdout')
    
    args = parser.parse_args()
    
    # Load HAR file
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            har_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: File not found: {args.input}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON: {e}")
        sys.exit(1)
    
    analyzer = HARAnalyzer(har_data)
    analysis = analyzer.analyze()
    
    if args.json:
        # Convert sets to lists for JSON serialization
        def make_serializable(obj):
            if isinstance(obj, set):
                return list(obj)
            elif isinstance(obj, dict):
                return {k: make_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [make_serializable(i) for i in obj]
            return obj
        
        print(json.dumps(make_serializable(analysis), indent=2))
    elif args.export:
        with open(args.export, 'w') as f:
            def make_serializable(obj):
                if isinstance(obj, set):
                    return list(obj)
                elif isinstance(obj, dict):
                    return {k: make_serializable(v) for k, v in obj.items()}
                elif isinstance(obj, list):
                    return [make_serializable(i) for i in obj]
                return obj
            
            json.dump(make_serializable(analysis), f, indent=2)
        print(f"Analysis exported to: {args.export}")
    else:
        analyzer.print_report(detailed=args.detailed)


if __name__ == '__main__':
    main()
