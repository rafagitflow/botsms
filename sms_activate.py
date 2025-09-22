import os
import requests

API_BASE = os.getenv('SMS_ACTIVATE_API_URL', 'https://sms-activate.io/api/v2')
API_KEY = os.getenv('SMS_ACTIVATE_API_KEY', '')

def _headers():
    return {'Authorization': f'Bearer {API_KEY}'} if API_KEY else {}

def list_countries():
    url = f"{API_BASE}/countries"
    r = requests.get(url, headers=_headers(), timeout=10)
    r.raise_for_status()
    return r.json().get('data', [])

def list_services():
    url = f"{API_BASE}/services"
    r = requests.get(url, headers=_headers(), timeout=10)
    r.raise_for_status()
    return r.json().get('data', [])

def get_prices(service_id=None, country_id=None):
    # The real API may have a specific endpoint; attempt to use /services or /prices
    url = f"{API_BASE}/services"
    params = {}
    if service_id:
        params['serviceId'] = service_id
    if country_id:
        params['countryId'] = country_id
    r = requests.get(url, headers=_headers(), params=params, timeout=10)
    r.raise_for_status()
    return r.json().get('data', [])
