import streamlit as st
import requests

API_ROOT = "http://127.0.0.1:8000/api"
API_BASE = f"{API_ROOT}/personagens/"
API_LOGIN = f"{API_ROOT}/auth/login/"
API_REGISTRAR = f"{API_ROOT}/auth/registrar/"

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