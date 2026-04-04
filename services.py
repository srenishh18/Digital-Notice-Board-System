"""
Oracle APEX REST API Client
"""

import requests
from datetime import datetime

class ApexRestClient:
    """REST API client for Oracle APEX"""
    
    def __init__(self):
        self.base_url = "https://oracleapex.com/ords/batman007"
        self.headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Windows NT; Windows NT 10.0; en-US) WindowsPowerShell/5.1.19041.2673'
        }
        self.timeout = 30
    
    def _get(self, endpoint, params=None):
        """Helper for GET requests"""
        try:
            url = f"{self.base_url}/{endpoint}"
            response = requests.get(url, headers=self.headers, params=params, timeout=self.timeout, verify=False)
            response.raise_for_status()
            data = response.json()
            return data.get('items', [])
        except requests.exceptions.RequestException as e:
            print(f"Error ({endpoint}): {e}")
            return []
    
    def _post(self, endpoint, data):
        """Helper for POST requests"""
        try:
            url = f"{self.base_url}/{endpoint}"
            print(f"POST to {url}")
            print(f"Data: {data}")
            response = requests.post(url, json=data, headers=self.headers, timeout=self.timeout, verify=False)
            response.raise_for_status()
            result = response.json()
            print(f"POST Success: {result}")
            return result
        except requests.exceptions.RequestException as e:
            print(f"POST Error ({endpoint}): {e}")
            try:
                print(f"   Response Status: {response.status_code}")
                print(f"   Response Body: {response.text}")
            except:
                pass
            return None
    
    def _put(self, endpoint, data):
        """Helper for PUT requests"""
        try:
            url = f"{self.base_url}/{endpoint}"
            response = requests.put(url, json=data, headers=self.headers, timeout=self.timeout, verify=False)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"PUT Error ({endpoint}): {e}")
            return None
    
    def _delete(self, endpoint):
        """Helper for DELETE requests"""
        try:
            url = f"{self.base_url}/{endpoint}"
            response = requests.delete(url, headers=self.headers, timeout=self.timeout, verify=False)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"DELETE Error ({endpoint}): {e}")
            return False
    
    # ============================================
    # ROLES
    # ============================================
    
    def get_all_roles(self):
        """Get all roles"""
        return self._get('roles/')
    
    # ============================================
    # DEPARTMENTS
    # ============================================
    
    def get_all_departments(self):
        """Get all departments"""
        return self._get('departments/')
    
    # ============================================
    # CATEGORIES
    # ============================================
    
    def get_all_categories(self):
        """Get all categories"""
        return self._get('categories/')
    
    # ============================================
    # USERS
    # ============================================
    
    def get_all_users(self):
        """Get all users"""
        return self._get('users/')
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        try:
            url = f"{self.base_url}/users/{user_id}"
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except:
            return None
    
    def get_user_by_email(self, email):
        """Get user by email"""
        try:
            users = self.get_all_users()
            for user in users:
                if user.get('email') == email:
                    return user
            return None
        except:
            return None
    
    def authenticate_user(self, email, password):
        """Find user by email and verify password"""
        try:
            users = self.get_all_users()
            for user in users:
                if user.get('email') == email and user.get('password_hash') == password:
                    return user
            return None
        except:
            return None
    
    def create_user(self, user_data):
        """Create new user"""
        # Ensure created_at is in ISO 8601 format (YYYY-MM-DDTHH:MM:SS.ffffffZ)
        if 'created_at' in user_data:
            if isinstance(user_data['created_at'], str):
                # If it's just YYYY-MM-DD, convert to ISO format
                try:
                    from datetime import datetime
                    dt = datetime.strptime(user_data['created_at'], '%Y-%m-%d')
                    user_data['created_at'] = dt.strftime('%Y-%m-%dT%H:%M:%S.000000Z')
                except:
                    pass  # Keep as is if parsing fails
        return self._post('users/', user_data)
    
    def update_user(self, user_id, user_data):
        """Update user by ID"""
        return self._put(f'users/{user_id}', user_data)
    
    def delete_user(self, user_id):
        """Delete user by ID"""
        return self._delete(f'users/{user_id}')
    
    # ============================================
    # NOTICES
    # ============================================
    
    def get_all_notices(self):
        """Get all notices - fetch with large limit to get all records"""
        # Use a large limit to get all notices (default API limit is 25)
        return self._get('notices/', params={'limit': 10000})
    
    def get_notice_by_id(self, notice_id):
        """Get notice by ID"""
        try:
            url = f"{self.base_url}/notices/{notice_id}"
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except:
            return None
    
    def get_notices_by_status(self, status):
        """Get notices filtered by status"""
        try:
            all_notices = self.get_all_notices()
            return [n for n in all_notices if n.get('status') == status]
        except:
            return []
    
    def create_notice(self, notice_data):
        """Create new notice"""
        if 'created_date' not in notice_data:
            notice_data['created_date'] = datetime.now().strftime('%Y-%m-%d')
        return self._post('notices/', notice_data)
    
    def update_notice(self, notice_id, notice_data):
        """Update notice by ID"""
        if 'updated_at' not in notice_data:
            notice_data['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        return self._put(f'notices/{notice_id}', notice_data)
    
    def delete_notice(self, notice_id):
        """Delete notice by ID"""
        return self._delete(f'notices/{notice_id}')


# Create global instance
apex_client = ApexRestClient()
