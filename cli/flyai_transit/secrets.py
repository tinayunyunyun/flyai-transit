"""
Invite-code-based unlock for the live Aviationstack API key.

Security model (threat level: low)
----------------------------------
The real Aviationstack API key is encrypted with AES-256-GCM using a key derived
(via scrypt) from an invite code. The encrypted blob ships in the repo as
``cli/flyai_transit/secrets.enc`` so that ``pipx install`` users get zero-config
demo mode out of the box, and can pass ``--unlock <code>`` to promote to live data.

Multi-blob layout
-----------------
The .enc file holds N independently-encrypted blobs. Each blob uses its own
random salt + nonce, so the same plaintext API key is encrypted N times under
N different passphrases. At unlock time we iterate the blobs and accept the
first one whose AEAD tag verifies.

This lets the author hand out batch-tagged codes (``FLYAI1`` vs ``FLYAI2`` vs …)
to different distribution channels. Leakage of any one code still only reveals
the shared underlying key, but the code itself identifies the batch, giving a
coarse attribution signal.

Hard limits kept elsewhere
--------------------------
Even a leaked invite code cannot exceed ``AVIATIONSTACK_MAX_CALLS_PER_DAY``
(set in .env to 20). Anyone reverse-engineering the file format still needs
to brute-force the invite code (scrypt, 32768 iterations) before they get
the key. The whole model is friction, not a vault.

File format (JSON, UTF-8)
-------------------------
::

    {
      "version": 1,
      "kdf": "scrypt",
      "kdf_params": {"n": 32768, "r": 8, "p": 1, "length": 32},
      "blobs": [
        {"salt": "<b64>", "nonce": "<b64>", "ciphertext": "<b64>"},
        ...
      ]
    }
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
from pathlib import Path
from typing import Iterable

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

# ── Constants ────────────────────────────────────────────────────────────────

SECRETS_FILE: Path = Path(__file__).with_name("secrets.enc")

_SCRYPT_N = 2 ** 15  # 32768 — ~50ms on a modern laptop
_SCRYPT_R = 8
_SCRYPT_P = 1
_KEY_LEN = 32  # AES-256
_SALT_LEN = 16
_NONCE_LEN = 12  # AES-GCM standard
_FORMAT_VERSION = 1


class InvalidInviteCodeError(ValueError):
    """Raised when no blob in secrets.enc decrypts under the given invite code."""


# ── Internal helpers ─────────────────────────────────────────────────────────

def _derive_key(code: str, salt: bytes) -> bytes:
    """Derive a 32-byte AES key from an invite code via scrypt."""
    kdf = Scrypt(salt=salt, length=_KEY_LEN, n=_SCRYPT_N, r=_SCRYPT_R, p=_SCRYPT_P)
    return kdf.derive(code.encode("utf-8"))


def _b64e(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _b64d(data: str) -> bytes:
    return base64.b64decode(data.encode("ascii"))


def _encrypt_one(api_key: str, code: str) -> dict:
    """Encrypt ``api_key`` with a key derived from ``code``; return a JSON-safe dict."""
    salt = os.urandom(_SALT_LEN)
    nonce = os.urandom(_NONCE_LEN)
    derived = _derive_key(code, salt)
    ct = AESGCM(derived).encrypt(nonce, api_key.encode("utf-8"), associated_data=None)
    return {"salt": _b64e(salt), "nonce": _b64e(nonce), "ciphertext": _b64e(ct)}


def _try_decrypt_blob(blob: dict, code: str) -> str | None:
    """Attempt to decrypt one blob. Return the plaintext on success, None on AEAD failure."""
    salt = _b64d(blob["salt"])
    nonce = _b64d(blob["nonce"])
    ct = _b64d(blob["ciphertext"])
    derived = _derive_key(code, salt)
    try:
        pt = AESGCM(derived).decrypt(nonce, ct, associated_data=None)
    except InvalidTag:
        return None
    return pt.decode("utf-8")


# ── Public API ───────────────────────────────────────────────────────────────

def build_secrets_bundle(api_key: str, codes: Iterable[str]) -> bytes:
    """Encrypt ``api_key`` once per invite code; return the serialized JSON bytes.

    Writes nothing to disk. Intended for offline one-shot generation of secrets.enc.
    """
    codes_list = [c for c in codes]
    if not codes_list:
        raise ValueError("at least one invite code is required")
    if any(not c.strip() for c in codes_list):
        raise ValueError("invite codes must not be empty or whitespace-only")
    bundle = {
        "version": _FORMAT_VERSION,
        "kdf": "scrypt",
        "kdf_params": {"n": _SCRYPT_N, "r": _SCRYPT_R, "p": _SCRYPT_P, "length": _KEY_LEN},
        "blobs": [_encrypt_one(api_key, c) for c in codes_list],
    }
    return json.dumps(bundle, indent=2, ensure_ascii=False).encode("utf-8")


def unlock_api_key(code: str, *, bundle: bytes | None = None) -> str:
    """Return the plaintext API key after trying ``code`` against every blob in the bundle.

    Args:
        code: the invite code provided by the user (e.g. ``FLYAI1``).
        bundle: raw bytes of secrets.enc. If ``None``, reads from the packaged default path.

    Raises:
        InvalidInviteCodeError: no blob decrypted under ``code``.
        FileNotFoundError: default secrets.enc is missing and no ``bundle`` was passed.
    """
    if bundle is None:
        bundle = SECRETS_FILE.read_bytes()
    doc = json.loads(bundle.decode("utf-8"))
    if doc.get("version") != _FORMAT_VERSION:
        raise InvalidInviteCodeError(
            f"unsupported secrets.enc format version {doc.get('version')!r}"
        )
    for blob in doc.get("blobs", []):
        pt = _try_decrypt_blob(blob, code)
        if pt is not None:
            return pt
    raise InvalidInviteCodeError("邀请码无效或已过期（无法解锁任何密文块）")


# ── Offline CLI: generate secrets.enc ────────────────────────────────────────

def _main(argv: list[str] | None = None) -> int:
    """Offline helper: python -m cli.flyai_transit.secrets encrypt ..."""
    parser = argparse.ArgumentParser(
        prog="python -m cli.flyai_transit.secrets",
        description="Generate or inspect secrets.enc (offline tool).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    enc = sub.add_parser("encrypt", help="build a new secrets.enc from an API key + invite codes")
    enc.add_argument("--key", required=True, help="plaintext API key to encrypt")
    enc.add_argument("--codes", required=True, help="comma-separated invite codes, e.g. FLYAI1,FLYAI2")
    enc.add_argument(
        "--out",
        default=str(SECRETS_FILE),
        help=f"output path (default: {SECRETS_FILE})",
    )

    inspect = sub.add_parser("inspect", help="print metadata about an existing secrets.enc")
    inspect.add_argument(
        "--file",
        default=str(SECRETS_FILE),
        help=f"path to secrets.enc (default: {SECRETS_FILE})",
    )

    try_cmd = sub.add_parser("try", help="test-decrypt secrets.enc with an invite code (prints OK only)")
    try_cmd.add_argument("--code", required=True, help="invite code to try")
    try_cmd.add_argument("--file", default=str(SECRETS_FILE), help="path to secrets.enc")

    args = parser.parse_args(argv)

    if args.cmd == "encrypt":
        codes = [c.strip() for c in args.codes.split(",") if c.strip()]
        bundle = build_secrets_bundle(args.key, codes)
        Path(args.out).write_bytes(bundle)
        print(f"✓ wrote {len(codes)} encrypted blobs to {args.out} ({len(bundle)} bytes)")
        return 0

    if args.cmd == "inspect":
        doc = json.loads(Path(args.file).read_bytes().decode("utf-8"))
        print(f"version={doc.get('version')}  kdf={doc.get('kdf')}  blobs={len(doc.get('blobs', []))}")
        print(f"kdf_params={doc.get('kdf_params')}")
        return 0

    if args.cmd == "try":
        try:
            pt = unlock_api_key(args.code, bundle=Path(args.file).read_bytes())
        except InvalidInviteCodeError as exc:
            print(f"✗ {exc}", file=sys.stderr)
            return 2
        # Never print the key itself — just confirm length so we know it's non-empty.
        print(f"✓ unlocked ({len(pt)} chars)")
        return 0

    return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(_main())
