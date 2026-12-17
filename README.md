# Insecure Flask Demo

A deliberately vulnerable Flask app for learning SQL injection and XSS.
Run locally only — never deploy this anywhere public.

## Vulnerabilities included
- SQL injection in /login (string-concatenated query)
- SQL injection in the search box on /
- Reflected XSS in the login error message
- Reflected XSS in search results
- Stored XSS in comments

## Setup
pip install -r requirements.txt





