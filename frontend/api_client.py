import os
import streamlit as st
import requests

DEFAULT_API_ROOT = os.getenv("OPRPG_API_ROOT", "http://127.0.0.1:8000/api")

def get_api_root():
    return st.session_state.get("api_root_override") or DEFAULT_API_ROOT

def get_api_base():
    return f"{get_api_root().rstrip('/')}/personagens/"

def get_api_login():
    return f"{get_api_root().rstrip('/')}/auth/login/"

def get_api_registrar():
    return f"{get_api_root().rstrip('/')}/auth/registrar/"

def get_headers():
    token = st.session_state.get("auth_token", "")
    if token:
        return {"Authorization": f"Bearer {token}"}
    return {}

def api_get(url):
    return requests.get(url, headers=get_headers())

def api_post(url, json_data):
    return requests.post(url, json=json_data, headers=get_headers())

def api_patch(url, json_data):
    return requests.patch(url, json=json_data, headers=get_headers())

def api_delete(url):
    return requests.delete(url, headers=get_headers())