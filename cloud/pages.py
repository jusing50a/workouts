"""Only encrypted activity data leaves the temporary runner directory."""
from pathlib import Path
import json
import logging
import os
import sys
import tempfile
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import sync

file = Path('public/activities.enc')


def seal(key, raw):
    records = json.loads(raw)
    if not records or len({r['run_id'] for r in records}) != len(records):
        raise ValueError('Invalid activity history')
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, raw, None)


def unseal(key, blob):
    return AESGCM(key).decrypt(blob[:12], blob[12:], None)


def update():
    logging.disable(logging.CRITICAL)
    key = os.environ.pop('DASHBOARD_KEY').encode()
    if len(key) != 32:
        sys.exit('Missing dashboard key')
    original = unseal(key, file.read_bytes())
    with tempfile.TemporaryDirectory() as tmp:
        sync.HOME = Path(tmp)
        sync.DATA = sync.HOME / 'activities.json'
        sync.PAUSE = sync.HOME / 'resume_at'
        sync.DATA.write_bytes(original)
        result = sync.main('actions')
        if result:
            sys.exit('Garmin sync failed. Previous encrypted snapshot retained.')
        current = sync.DATA.read_bytes()
        if current != original:
            blob = seal(key, current)
            if unseal(key, blob) != current:
                sys.exit('Could not verify encrypted snapshot')
            file.write_bytes(blob)


if __name__ == '__main__':
    update()
