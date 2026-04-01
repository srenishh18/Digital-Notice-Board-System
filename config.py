"""
Oracle APEX REST API Configuration
"""

# Your APEX REST API Base URL
APEX_BASE_URL = "https://oracleapex.com/ords/batman007"

# REST Endpoints
ENDPOINTS = {
    'users': f"{APEX_BASE_URL}/users/",
    'roles': f"{APEX_BASE_URL}/roles/",
    'departments': f"{APEX_BASE_URL}/departments/",
    'categories': f"{APEX_BASE_URL}/categories/",
    'notices': f"{APEX_BASE_URL}/notices/"
}

# Your APEX credentials (if authentication required)
APEX_USERNAME = "24AD088@KPRIET.AC.IN"  # Replace if needed
APEX_PASSWORD = "batman18"

# Request headers
HEADERS = {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
}