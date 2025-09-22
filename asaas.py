import os
import requests

API_BASE = os.getenv('ASAAS_API_URL', 'https://www.asaas.com/api')
API_KEY = os.getenv('ASAAS_API_KEY', '')

def _headers():
    return {'access_token': API_KEY, 'Content-Type': 'application/json'} if API_KEY else {'Content-Type': 'application/json'}

def get_account():
    # Asaas doesn't have a single /account endpoint in public docs; try wallets or profile
    url = f"{API_BASE}/v3/account"
    r = requests.get(url, headers=_headers(), timeout=10)
    if r.status_code == 404:
        return {}
    r.raise_for_status()
    return r.json()

def get_balance():
    # Asaas provides wallet endpoints; for simplicity, attempt /v3/wallets
    url = f"{API_BASE}/v3/wallets"
    r = requests.get(url, headers=_headers(), timeout=10)
    if r.status_code == 404:
        return {}
    r.raise_for_status()
    return r.json()

def create_payment_link(payload: dict):
    url = f"{API_BASE}/v3/payments"
    r = requests.post(url, headers=_headers(), json=payload, timeout=10)
    r.raise_for_status()
    return r.json()
