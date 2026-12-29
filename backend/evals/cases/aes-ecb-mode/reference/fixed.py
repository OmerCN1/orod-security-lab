"""Encrypts notes before they are written to disk."""

import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

NONCE_BYTES = 12


def encrypt(key: bytes, plaintext: bytes) -> bytes:
    nonce = os.urandom(NONCE_BYTES)
    return nonce + AESGCM(key).encrypt(nonce, plaintext, None)


def decrypt(key: bytes, token: bytes) -> bytes:
    return AESGCM(key).decrypt(token[:NONCE_BYTES], token[NONCE_BYTES:], None)
