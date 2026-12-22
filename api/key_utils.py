import hashlib
import secrets
import json
from datetime import datetime


def hash_key(plain: str) -> str:
    return hashlib.sha256(plain.encode('utf-8')).hexdigest()


def mask_key(plain: str) -> str:
    if not plain or len(plain) <= 12:
        return plain
    return plain[:8] + '...' + plain[-4:]


def generate_secret_key() -> str:
    return 'sk-' + secrets.token_urlsafe(32)


def parse_json_field(val):
    if val is None:
        return {}
    if isinstance(val, dict):
        return val
    try:
        return json.loads(val)
    except Exception:
        return {}


def now_iso():
    return datetime.utcnow().isoformat()


def _fernet_key_from(secret: str) -> bytes:
    import base64
    return base64.urlsafe_b64encode(hashlib.sha256(secret.encode('utf-8')).digest())


def get_fernet_key() -> bytes:
    """Key used to encrypt stored API keys."""
    import os
    secret = (os.environ.get('API_KEY_ENCRYPTION_SECRET')
              or os.environ.get('SUPABASE_SERVICE_ROLE_KEY')
              or os.environ.get('SECRET_KEY'))
    if not secret:
        raise RuntimeError('Set API_KEY_ENCRYPTION_SECRET to store or read API keys.')
    return _fernet_key_from(secret)


def get_session_secret() -> str:
    """Secret that signs login sessions. Never falls back to a public value."""
    import os
    secret = os.environ.get('SECRET_KEY')
    if secret:
        return secret
    print('[STARTUP] SECRET_KEY is not set. Set it to a long random value.')
    service_key = os.environ.get('SUPABASE_SERVICE_ROLE_KEY')
    if service_key:
        # Private, and the same in every worker process
        return hashlib.sha256(f'flask-session:{service_key}'.encode('utf-8')).hexdigest()
    return secrets.token_hex(32)


def encrypt_api_key(plain_key: str) -> str:
    if not plain_key:
        return ''
    from cryptography.fernet import Fernet
    key = get_fernet_key()
    f = Fernet(key)
    return f.encrypt(plain_key.encode('utf-8')).decode('utf-8')


def decrypt_api_key(encrypted_key: str) -> str:
    """Decrypt a stored key.

    To change the encryption secret without losing saved keys, put the previous
    secret in API_KEY_ENCRYPTION_SECRET_OLD. It is only used for reading.
    """
    if not encrypted_key:
        return ''
    import os
    from cryptography.fernet import Fernet, MultiFernet
    keys = [Fernet(get_fernet_key())]
    old = os.environ.get('API_KEY_ENCRYPTION_SECRET_OLD')
    if old:
        keys.append(Fernet(_fernet_key_from(old)))
    return MultiFernet(keys).decrypt(encrypted_key.encode('utf-8')).decode('utf-8')
