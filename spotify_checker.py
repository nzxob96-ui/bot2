import requests
import json
import re
from typing import Dict, List, Optional
import time

class SpotifyChecker:
    def __init__(self):
        self.proxy = None
        self.timeout = 15
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
    
    def set_proxy(self, proxy: Optional[str]):
        """Set proxy for requests"""
        self.proxy = proxy
        if proxy:
            # Format proxy properly
            if not proxy.startswith('http'):
                proxy = f'http://{proxy}'
            self.session.proxies = {
                'http': proxy,
                'https': proxy
            }
        else:
            self.session.proxies = {}
    
    def parse_cookie_file(self, content: str, filename: str) -> Optional[Dict[str, str]]:
        """Parse cookie file (Netscape or JSON format)"""
        try:
            # Auto-detect JSON format
            if filename.endswith('.json') or self._is_json_format(content):
                return self._parse_json_cookies(content)
            else:
                return self._parse_netscape_cookies(content)
        except Exception as e:
            print(f"Error parsing cookie file: {e}")
            return None
    
    def parse_multiple_cookies(self, content: str, filename: str) -> List[Dict[str, str]]:
        """Parse multiple cookies from a file (supports various formats)"""
        try:
            cookies_list = []
            
            # Handle JSON format
            if filename.endswith('.json') or self._is_json_format(content):
                # First check if content contains multiple JSON arrays (separated by empty lines)
                if '\n\n' in content or content.count('[') > 1:
                    # Handle multiple JSON arrays in one file
                    cookies_list.extend(self._parse_multiple_json_arrays(content))
                else:
                    # Handle single JSON structure
                    cookies_list.extend(self._parse_multiple_json_cookies(content))
            else:
                # Handle text format with multiple cookies
                cookies_list.extend(self._parse_multiple_text_cookies(content))
            
            # Filter out None/empty cookies
            return [cookies for cookies in cookies_list if cookies is not None and len(cookies) > 0]
            
        except Exception as e:
            print(f"Error parsing multiple cookies: {e}")
            return []
    
    def _is_json_format(self, content: str) -> bool:
        """Check if content is JSON format"""
        try:
            content = content.strip()
            # Check if it's a single JSON object/array
            if (content.startswith('[') and content.endswith(']')) or \
               (content.startswith('{') and content.endswith('}')):
                return True
            
            # Check if it contains multiple JSON objects (one per line)
            lines = content.split('\n')
            json_lines = 0
            for line in lines:
                line = line.strip()
                if line and ((line.startswith('{') and line.endswith('}')) or \
                           (line.startswith('[') and line.endswith(']'))):
                    json_lines += 1
            
            # If more than half the non-empty lines are JSON, consider it JSON format
            non_empty_lines = len([l for l in lines if l.strip()])
            return json_lines > 0 and json_lines >= (non_empty_lines / 2)
        except:
            return False
    
    def _parse_json_cookies(self, content: str) -> Optional[Dict[str, str]]:
        """Parse JSON format cookies"""
        try:
            cookies_data = json.loads(content)
            cookies = {}
            
            for cookie in cookies_data:
                if isinstance(cookie, dict):
                    name = cookie.get('name')
                    value = cookie.get('value')
                    
                    # Also check for alternative field names
                    if not name:
                        name = cookie.get('Name', cookie.get('cookieName'))
                    if not value:
                        value = cookie.get('Value', cookie.get('cookieValue'))
                    
                    if name and value:
                        cookies[name] = value
            
            # Debug output removed for production
            return cookies if cookies else None
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            return None
    
    def _parse_netscape_cookies(self, content: str) -> Optional[Dict[str, str]]:
        """Parse Netscape format cookies"""
        cookies = {}
        
        for line in content.split('\n'):
            line = line.strip()
            
            # Skip empty lines
            if not line:
                continue
            
            # Handle #HttpOnly_ prefix (it's NOT a comment!)
            if line.startswith('#HttpOnly_'):
                line = line.replace('#HttpOnly_', '', 1)
            # Skip actual comment lines (but not HttpOnly lines)
            elif line.startswith('#'):
                continue
            
            # Parse Netscape format: domain flag path secure expiration name value
            parts = line.split('\t')
            
            if len(parts) >= 7:
                name = parts[5]
                value = parts[6]
                cookies[name] = value
            elif len(parts) >= 2:
                # Try simple name=value format
                if '=' in line:
                    name, value = line.split('=', 1)
                    cookies[name.strip()] = value.strip()
        
        return cookies if cookies else None
    
    def _parse_multiple_json_cookies(self, content: str) -> List[Dict[str, str]]:
        """Parse multiple JSON format cookies from content"""
        cookies_list = []
        
        try:
            content = content.strip()
            
            # First try to parse as a single JSON array or object
            try:
                if content.startswith('[') and content.endswith(']'):
                    # Single JSON array
                    cookies_data = json.loads(content)
                    
                    # Check if this is a complex JSON array with full cookie objects
                    if cookies_data and isinstance(cookies_data[0], dict) and 'name' in cookies_data[0] and 'value' in cookies_data[0]:
                        # Complex JSON format - extract sp_dc and sp_key from all objects
                        parsed_cookies = self._extract_cookies_from_complex_json(cookies_data)
                        if parsed_cookies:
                            cookies_list.append(parsed_cookies)
                    else:
                        # Simple JSON array format
                        for cookie_obj in cookies_data:
                            if isinstance(cookie_obj, dict):
                                parsed_cookies = self._extract_cookies_from_dict(cookie_obj)
                                if parsed_cookies:
                                    cookies_list.append(parsed_cookies)
                    return cookies_list
                
                elif content.startswith('{') and content.endswith('}'):
                    # Single JSON object
                    cookie_obj = json.loads(content)
                    parsed_cookies = self._extract_cookies_from_dict(cookie_obj)
                    if parsed_cookies:
                        cookies_list.append(parsed_cookies)
                    return cookies_list
            except json.JSONDecodeError:
                # If single JSON parsing fails, continue to line-by-line parsing
                pass
            
            # If not a single JSON object/array, try parsing line by line
            lines = content.split('\n')
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                try:
                    # Try to parse each line as JSON
                    if line.startswith('{') and line.endswith('}'):
                        cookie_data = json.loads(line)
                        if isinstance(cookie_data, dict):
                            parsed_cookies = self._extract_cookies_from_dict(cookie_data)
                            if parsed_cookies:
                                cookies_list.append(parsed_cookies)
                    elif line.startswith('[') and line.endswith(']'):
                        cookie_data = json.loads(line)
                        if isinstance(cookie_data, list):
                            for cookie_obj in cookie_data:
                                if isinstance(cookie_obj, dict):
                                    parsed_cookies = self._extract_cookies_from_dict(cookie_obj)
                                    if parsed_cookies:
                                        cookies_list.append(parsed_cookies)
                
                except json.JSONDecodeError:
                    # Skip invalid JSON lines
                    continue
        
        except json.JSONDecodeError as e:
            print(f"JSON parsing error in multiple cookies: {e}")
        
        return cookies_list
    
    def _parse_multiple_text_cookies(self, content: str) -> List[Dict[str, str]]:
        """Parse multiple text format cookies from content"""
        cookies_list = []
        
        # Split content by double newlines or specific separators
        cookie_sections = []
        
        # Try different separators
        if '\n\n' in content:
            cookie_sections = content.split('\n\n')
        elif '---' in content:
            cookie_sections = content.split('---')
        elif '===' in content:
            cookie_sections = content.split('===')
        else:
            # Try to detect individual cookies by looking for sp_dc or key=value pairs
            lines = content.split('\n')
            current_cookie_lines = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    if current_cookie_lines:
                        cookie_sections.append('\n'.join(current_cookie_lines))
                        current_cookie_lines = []
                    continue
                
                # Check if this line contains a cookie (sp_dc, sp_key, or key=value format)
                if ('sp_dc' in line or 'sp_key' in line or '=' in line) and not line.startswith('#'):
                    current_cookie_lines.append(line)
                else:
                    # If we have accumulated lines and hit a non-cookie line, save current section
                    if current_cookie_lines:
                        cookie_sections.append('\n'.join(current_cookie_lines))
                        current_cookie_lines = []
            
            # Add the last section if it exists
            if current_cookie_lines:
                cookie_sections.append('\n'.join(current_cookie_lines))
        
        # Parse each section
        for section in cookie_sections:
            section = section.strip()
            if not section:
                continue
            
            # Try to parse as Netscape format first
            parsed_cookies = self._parse_netscape_cookies(section)
            if parsed_cookies:
                cookies_list.append(parsed_cookies)
            else:
                # If Netscape parsing fails, try simple key=value parsing
                simple_cookies = {}
                lines = section.split('\n')
                for line in lines:
                    line = line.strip()
                    if '=' in line and not line.startswith('#'):
                        try:
                            name, value = line.split('=', 1)
                            simple_cookies[name.strip()] = value.strip()
                        except:
                            continue
                
                if simple_cookies:
                    cookies_list.append(simple_cookies)
        
        return cookies_list
    
    def _extract_cookies_from_dict(self, cookie_dict: Dict) -> Optional[Dict[str, str]]:
        """Extract cookies from a dictionary structure"""
        cookies = {}
        
        # Handle different cookie dictionary formats
        if isinstance(cookie_dict, dict):
            # Direct cookie format: {"sp_dc": "value", "sp_key": "value"}
            if 'sp_dc' in cookie_dict or 'sp_key' in cookie_dict:
                cookies.update(cookie_dict)
            
            # Standard cookie format: {"name": "sp_dc", "value": "value"}
            elif 'name' in cookie_dict and 'value' in cookie_dict:
                name = cookie_dict.get('name')
                value = cookie_dict.get('value')
                if name and value:
                    cookies[name] = value
            
            # Alternative field names
            elif 'cookieName' in cookie_dict and 'cookieValue' in cookie_dict:
                name = cookie_dict.get('cookieName')
                value = cookie_dict.get('cookieValue')
                if name and value:
                    cookies[name] = value
            
            # Check for nested cookie arrays
            elif 'cookies' in cookie_dict:
                nested_cookies = cookie_dict.get('cookies', [])
                if isinstance(nested_cookies, list):
                    for nested_cookie in nested_cookies:
                        if isinstance(nested_cookie, dict):
                            nested_result = self._extract_cookies_from_dict(nested_cookie)
                            if nested_result:
                                cookies.update(nested_result)
        
        return cookies if cookies else None
    
    def _extract_cookies_from_complex_json(self, cookie_list: List[Dict]) -> Optional[Dict[str, str]]:
        """Extract sp_dc and sp_key from complex JSON cookie objects"""
        cookies = {}
        
        for cookie_obj in cookie_list:
            if isinstance(cookie_obj, dict):
                name = cookie_obj.get('name', '')
                value = cookie_obj.get('value', '')
                
                # Only extract sp_dc and sp_key cookies
                if name in ['sp_dc', 'sp_key'] and value:
                    cookies[name] = value
        
        return cookies if cookies else None
    
    def _parse_multiple_json_arrays(self, content: str) -> List[Dict[str, str]]:
        """Parse multiple JSON arrays from a single file"""
        cookies_list = []
        
        try:
            # Split content by double newlines or multiple JSON arrays
            sections = []
            
            # Try to split by double newlines first
            if '\n\n' in content:
                sections = content.split('\n\n')
            else:
                # If no double newlines, try to find JSON array boundaries
                lines = content.split('\n')
                current_section = []
                in_array = False
                
                for line in lines:
                    line = line.strip()
                    if not line:
                        if current_section and in_array:
                            sections.append('\n'.join(current_section))
                            current_section = []
                            in_array = False
                        continue
                    
                    current_section.append(line)
                    
                    if line.startswith('['):
                        in_array = True
                    elif line.endswith(']') and in_array:
                        sections.append('\n'.join(current_section))
                        current_section = []
                        in_array = False
            
            # Parse each section
            for section in sections:
                section = section.strip()
                if not section:
                    continue
                
                try:
                    if section.startswith('[') and section.endswith(']'):
                        # Parse as JSON array
                        cookies_data = json.loads(section)
                        if isinstance(cookies_data, list):
                            # Check if this is complex JSON with full cookie objects
                            if cookies_data and isinstance(cookies_data[0], dict) and 'name' in cookies_data[0]:
                                parsed_cookies = self._extract_cookies_from_complex_json(cookies_data)
                                if parsed_cookies:
                                    cookies_list.append(parsed_cookies)
                            else:
                                # Simple format
                                for cookie_obj in cookies_data:
                                    if isinstance(cookie_obj, dict):
                                        parsed_cookies = self._extract_cookies_from_dict(cookie_obj)
                                        if parsed_cookies:
                                            cookies_list.append(parsed_cookies)
                except json.JSONDecodeError:
                    continue
        
        except Exception as e:
            print(f"Error parsing multiple JSON arrays: {e}")
        
        return cookies_list
    
    def _get_profile_info(self, cookies: Dict[str, str]) -> Optional[Dict]:
        """Get additional profile information"""
        try:
            # Try multiple endpoints to get profile info
            endpoints = [
                'https://api.spotify.com/v1/me',
                'https://www.spotify.com/api/account-settings/v1/profile',
                'https://www.spotify.com/api/account/v1/profile'
            ]
            
            for endpoint in endpoints:
                try:
                    response = self.session.get(
                        endpoint,
                        cookies=cookies,
                        timeout=self.timeout,
                        headers={
                            'Accept': 'application/json',
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                        }
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Extract profile information with fallbacks
                        profile_data = {
                            'spotify_id': data.get('id') or data.get('spotify_id') or data.get('userId', 'Unknown'),
                            'display_name': data.get('display_name') or data.get('displayName') or data.get('username', 'Unknown'),
                            'email': data.get('email') or data.get('emailAddress', 'Unknown'),
                            'country': data.get('country') or data.get('countryCode', 'Unknown'),
                            'followers': data.get('followers', {}).get('total', 0) if isinstance(data.get('followers'), dict) else 0,
                            'profile_url': data.get('external_urls', {}).get('spotify', '') if isinstance(data.get('external_urls'), dict) else '',
                            'image_url': data.get('images', [{}])[0].get('url', '') if data.get('images') and len(data.get('images', [])) > 0 else '',
                            'product_type': data.get('product') or data.get('product_type', 'Unknown'),
                            'account_type': data.get('type') or data.get('account_type', 'Unknown'),
                            'uri': data.get('uri', '')
                        }
                        
                        # Only return if we got at least some useful data
                        if any(v != 'Unknown' and v != '' for v in profile_data.values()):
                            return profile_data
                            
                except Exception as e:
                    print(f"Error with endpoint {endpoint}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error getting profile info: {e}")
        
        return None
    
    def _get_subscription_info(self, cookies: Dict[str, str]) -> Optional[Dict]:
        """Get detailed subscription information"""
        try:
            # Try multiple subscription endpoints
            endpoints = [
                'https://www.spotify.com/api/account-settings/v1/subscription',
                'https://www.spotify.com/api/account/v1/subscription',
                'https://www.spotify.com/api/account/v1/datalayer/'
            ]
            
            for endpoint in endpoints:
                try:
                    response = self.session.get(
                        endpoint,
                        cookies=cookies,
                        timeout=self.timeout,
                        headers={
                            'Accept': 'application/json',
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                        }
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Extract subscription information with multiple field mappings
                        subscription_data = {
                            'subscription_status': data.get('status') or data.get('subscription_status', 'Unknown'),
                            'plan_name': data.get('planName') or data.get('plan_name') or data.get('currentPlan', 'Unknown'),
                            'product_name': data.get('productName') or data.get('product_name') or data.get('product', 'Unknown'),
                            'next_billing_date': data.get('nextBillingDate') or data.get('next_billing_date') or data.get('billing_date', ''),
                            'trial_end': data.get('trialEnd') or data.get('trial_end', ''),
                            'is_trial': data.get('isTrial') or data.get('is_trial') or data.get('isTrialUser', False),
                            'auto_renew': data.get('autoRenew') or data.get('auto_renew') or data.get('isRecurring', False),
                            'payment_method': data.get('paymentMethod') or data.get('payment_method', ''),
                            'subscription_id': data.get('subscriptionId') or data.get('subscription_id', '')
                        }
                        
                        # Only return if we got at least some useful data
                        if any(v != 'Unknown' and v != '' and v is not False for v in subscription_data.values()):
                            return subscription_data
                            
                except Exception as e:
                    print(f"Error with subscription endpoint {endpoint}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error getting subscription info: {e}")
        
        return None
    
    def _get_invite_links(self, cookies: Dict[str, str]) -> Optional[Dict]:
        """Get family plan invite links if available"""
        try:
            # Try multiple family plan endpoints
            endpoints = [
                'https://www.spotify.com/api/family/v1/family',
                'https://www.spotify.com/api/account-settings/v1/family',
                'https://www.spotify.com/api/account/v1/family'
            ]
            
            for endpoint in endpoints:
                try:
                    response = self.session.get(
                        endpoint,
                        cookies=cookies,
                        timeout=self.timeout,
                        headers={
                            'Accept': 'application/json',
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                        }
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Handle different response structures
                        family_info = data.get('family', data) if isinstance(data, dict) else {}
                        
                        if family_info and (family_info.get('members') or family_info.get('inviteLink')):
                            return {
                                'family_plan': True,
                                'family_members': family_info.get('members', []),
                                'invite_link': family_info.get('inviteLink') or family_info.get('invite_link', ''),
                                'family_admin': family_info.get('isAdmin') or family_info.get('family_admin', False),
                                'family_size': len(family_info.get('members', []))
                            }
                            
                except Exception as e:
                    print(f"Error with family endpoint {endpoint}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error getting family info: {e}")
        
        return None
    
    def check_cookie(self, cookies: Dict[str, str]) -> Dict:
        """Check if Spotify cookie is valid and get account info"""
        
        if not cookies:
            return {
                'status': 'invalid',
                'error': 'No cookies provided'
            }
        
        try:
            # Check if sp_dc cookie exists (main Spotify auth cookie)
            if 'sp_dc' not in cookies and 'sp_key' not in cookies:
                return {
                    'status': 'invalid',
                    'error': 'Missing sp_dc or sp_key cookie'
                }
            
            # Get account information with better headers
            response = self.session.get(
                'https://www.spotify.com/api/account/v1/datalayer/',
                cookies=cookies,
                timeout=self.timeout,
                headers={
                    'Accept': 'application/json',
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Referer': 'https://www.spotify.com/',
                    'Origin': 'https://www.spotify.com'
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Check if we have subscription data (indicates valid login)
                has_subscription_data = any(key in data for key in ['currentPlan', 'isTrialUser', 'isRecurring'])
                
                if not has_subscription_data:
                    # Try to get more info about why login failed
                    error_msg = 'Cookie is expired or invalid'
                    if 'error' in data:
                        error_msg = f"Login failed: {data['error']}"
                    elif 'message' in data:
                        error_msg = f"API error: {data['message']}"
                    
                    return {
                        'status': 'invalid',
                        'error': error_msg
                    }
                
                # Get subscription info from the new format
                plan_name = data.get('currentPlan', 'Free')
                is_trial = data.get('isTrialUser', False)
                is_recurring = data.get('isRecurring', False)
                
                # Get user details
                country = data.get('country', 'Unknown')
                
                # Check if it's a premium account
                is_premium = 'premium' in plan_name.lower() if plan_name else False
                
                # If no plan specified but we have subscription data, it might be free
                if not plan_name and has_subscription_data:
                    plan_name = 'Free'
                
                # Get comprehensive account information
                account_info = self._get_comprehensive_account_info(cookies)
                
                # Ensure we have the basic required fields
                if not account_info.get('plan'):
                    account_info['plan'] = plan_name
                if not account_info.get('country'):
                    account_info['country'] = country
                if 'trial' not in account_info:
                    account_info['trial'] = is_trial
                if 'autopay' not in account_info:
                    account_info['autopay'] = is_recurring
                if not account_info.get('owner'):
                    account_info['owner'] = True
                
                # Try to get additional profile and subscription details
                try:
                    # Get profile info with timeout
                    profile_info = self._get_profile_info(cookies)
                    if profile_info:
                        # Only update fields that aren't already set or are better than current values
                        for key, value in profile_info.items():
                            if key not in account_info or account_info[key] == 'Unknown' or account_info[key] == '':
                                if value != 'Unknown' and value != '':
                                    account_info[key] = value
                    
                    # Get subscription info
                    subscription_info = self._get_subscription_info(cookies)
                    if subscription_info:
                        # Update subscription fields
                        for key, value in subscription_info.items():
                            if key not in account_info or account_info[key] == 'Unknown' or account_info[key] == '':
                                if value != 'Unknown' and value != '':
                                    account_info[key] = value
                    
                    # Try to get invite links for family plans
                    invite_info = self._get_invite_links(cookies)
                    if invite_info:
                        account_info.update(invite_info)
                        
                except Exception as e:
                    print(f"Could not get additional info: {e}")
                
                if is_premium:
                    return {
                        'status': 'working',
                        'info': account_info
                    }
                else:
                    return {
                        'status': 'unsubscribed',
                        'info': account_info
                    }
            
            elif response.status_code == 401:
                return {
                    'status': 'invalid',
                    'error': 'Unauthorized - Cookie expired'
                }
            
            else:
                # Try alternative API endpoint
                return self._check_alternative_endpoint(cookies)
        
        except requests.exceptions.Timeout:
            return {
                'status': 'error',
                'error': 'Request timeout'
            }
        except requests.exceptions.ProxyError:
            return {
                'status': 'error',
                'error': 'Proxy error'
            }
        except requests.exceptions.RequestException as e:
            return {
                'status': 'error',
                'error': f'Request failed: {str(e)}'
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': f'Unknown error: {str(e)}'
            }
    
    def _check_alternative_endpoint(self, cookies: Dict[str, str]) -> Dict:
        """Try alternative Spotify API endpoint"""
        try:
            # Try getting user profile with better headers
            response = self.session.get(
                'https://www.spotify.com/api/account-settings/v1/profile',
                cookies=cookies,
                timeout=self.timeout,
                headers={
                    'Accept': 'application/json',
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Referer': 'https://www.spotify.com/',
                    'Origin': 'https://www.spotify.com'
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Get subscription info with better headers
                sub_response = self.session.get(
                    'https://www.spotify.com/api/account-settings/v1/subscription',
                    cookies=cookies,
                    timeout=self.timeout,
                    headers={
                        'Accept': 'application/json',
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                        'Referer': 'https://www.spotify.com/',
                        'Origin': 'https://www.spotify.com'
                    }
                )
                
                account_info = {
                    'plan': 'Unknown',
                    'country': data.get('country', 'Unknown'),
                    'trial': False,
                    'autopay': False,
                    'owner': True,
                    'product': 'Unknown'
                }
                
                if sub_response.status_code == 200:
                    sub_data = sub_response.json()
                    plan_name = sub_data.get('planName', 'Free')
                    account_info['plan'] = plan_name
                    account_info['product'] = sub_data.get('productName', plan_name)
                    
                    is_premium = 'premium' in plan_name.lower()
                    
                    if is_premium:
                        return {
                            'status': 'working',
                            'info': account_info
                        }
                    else:
                        return {
                            'status': 'unsubscribed',
                            'info': account_info
                        }
                
                # If we can access profile but not subscription, assume free
                return {
                    'status': 'unsubscribed',
                    'info': account_info
                }
            
            return {
                'status': 'invalid',
                'error': 'Could not verify account'
            }
        
        except Exception as e:
            return {
                'status': 'invalid',
                'error': f'Verification failed: {str(e)}'
            }
    
    def check_multiple_cookies(self, cookie_list: List[Dict[str, str]], callback=None) -> List[Dict]:
        """Check multiple cookies with optional progress callback"""
        results = []
        total = len(cookie_list)
        
        for idx, cookies in enumerate(cookie_list):
            result = self.check_cookie(cookies)
            results.append(result)
            
            if callback:
                callback(idx + 1, total, result)
            
            # Progressive delay to avoid rate limiting (longer delay for bulk operations)
            if total > 10:
                time.sleep(1.0)  # 1 second for bulk operations
            else:
                time.sleep(0.5)  # 0.5 seconds for smaller batches
        
        return results
    
    def get_account_details(self, cookies: Dict[str, str]) -> Optional[Dict]:
        """Get detailed account information"""
        try:
            response = self.session.get(
                'https://www.spotify.com/api/account/v1/datalayer/',
                cookies=cookies,
                timeout=self.timeout,
                headers={
                    'Accept': 'application/json',
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Referer': 'https://www.spotify.com/',
                    'Origin': 'https://www.spotify.com'
                }
            )
            
            if response.status_code == 200:
                return response.json()
            return None
        
        except Exception:
            return None
    
    def _get_comprehensive_account_info(self, cookies: Dict[str, str]) -> Dict:
        """Get comprehensive account information from multiple sources"""
        account_info = {}
        
        try:
            # Try the main datalayer endpoint first
            response = self.session.get(
                'https://www.spotify.com/api/account/v1/datalayer/',
                cookies=cookies,
                timeout=self.timeout,
                headers={
                    'Accept': 'application/json',
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Referer': 'https://www.spotify.com/',
                    'Origin': 'https://www.spotify.com'
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract all possible information
                account_info.update({
                    'plan': data.get('currentPlan') or data.get('plan_name', 'Unknown'),
                    'country': data.get('country') or data.get('countryCode', 'Unknown'),
                    'trial': data.get('isTrialUser') or data.get('is_trial', False),
                    'autopay': data.get('isRecurring') or data.get('auto_renew', False),
                    'owner': True,
                    'email': data.get('email') or data.get('emailAddress', 'Unknown'),
                    'display_name': data.get('displayName') or data.get('display_name') or data.get('username', 'Unknown'),
                    'spotify_id': data.get('id') or data.get('spotify_id') or data.get('userId', 'Unknown'),
                    'followers': data.get('followers', {}).get('total', 0) if isinstance(data.get('followers'), dict) else 0,
                    'profile_url': data.get('external_urls', {}).get('spotify', '') if isinstance(data.get('external_urls'), dict) else '',
                    'product_type': data.get('product') or data.get('product_type', 'Unknown'),
                    'account_type': data.get('type') or data.get('account_type', 'Unknown'),
                    'uri': data.get('uri', ''),
                    'image_url': data.get('images', [{}])[0].get('url', '') if data.get('images') and len(data.get('images', [])) > 0 else ''
                })
            
            # Try additional endpoints for more information
            additional_endpoints = [
                ('https://www.spotify.com/api/account-settings/v1/profile', 'profile'),
                ('https://www.spotify.com/api/account-settings/v1/subscription', 'subscription'),
                ('https://api.spotify.com/v1/me', 'api_me')
            ]
            
            for endpoint, endpoint_type in additional_endpoints:
                try:
                    response = self.session.get(
                        endpoint,
                        cookies=cookies,
                        timeout=self.timeout,
                        headers={
                            'Accept': 'application/json',
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                            'Referer': 'https://www.spotify.com/',
                            'Origin': 'https://www.spotify.com'
                        }
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        if endpoint_type == 'profile':
                            # Update with profile information
                            if data.get('email') and account_info.get('email') == 'Unknown':
                                account_info['email'] = data.get('email')
                            if data.get('displayName') and account_info.get('display_name') == 'Unknown':
                                account_info['display_name'] = data.get('displayName')
                            if data.get('id') and account_info.get('spotify_id') == 'Unknown':
                                account_info['spotify_id'] = data.get('id')
                                
                        elif endpoint_type == 'subscription':
                            # Update with subscription information
                            if data.get('planName') and account_info.get('plan') == 'Unknown':
                                account_info['plan'] = data.get('planName')
                            if data.get('nextBillingDate'):
                                account_info['next_billing_date'] = data.get('nextBillingDate')
                            if data.get('paymentMethod'):
                                account_info['payment_method'] = data.get('paymentMethod')
                                
                        elif endpoint_type == 'api_me':
                            # Update with API information
                            if data.get('email') and account_info.get('email') == 'Unknown':
                                account_info['email'] = data.get('email')
                            if data.get('display_name') and account_info.get('display_name') == 'Unknown':
                                account_info['display_name'] = data.get('display_name')
                            if data.get('id') and account_info.get('spotify_id') == 'Unknown':
                                account_info['spotify_id'] = data.get('id')
                            if data.get('followers', {}).get('total') and account_info.get('followers', 0) == 0:
                                account_info['followers'] = data.get('followers', {}).get('total', 0)
                            if data.get('external_urls', {}).get('spotify') and not account_info.get('profile_url'):
                                account_info['profile_url'] = data.get('external_urls', {}).get('spotify', '')
                                
                except Exception as e:
                    print(f"Error with {endpoint_type} endpoint: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error getting comprehensive account info: {e}")
        
        return account_info

