"""Tests for cli.flyai_transit.secrets — AES-GCM unlock of Aviationstack key."""

import json

import pytest

from cli.flyai_transit.secrets import (
    InvalidInviteCodeError,
    _FORMAT_VERSION,
    build_secrets_bundle,
    unlock_api_key,
)


# ── Happy path ───────────────────────────────────────────────────────────────

def test_single_code_roundtrip():
    bundle = build_secrets_bundle("supersecret-api-key-value", ["FLYAI1"])
    assert unlock_api_key("FLYAI1", bundle=bundle) == "supersecret-api-key-value"


def test_multi_code_roundtrip_each_unlocks():
    api_key = "35ac763b03003d58023360b2aaba9bda"
    codes = ["FLYAI1", "FLYAI2", "FLYAI3", "FLYAI4", "FLYAI5"]
    bundle = build_secrets_bundle(api_key, codes)
    for code in codes:
        assert unlock_api_key(code, bundle=bundle) == api_key


def test_bundle_is_well_formed_json():
    bundle = build_secrets_bundle("x" * 32, ["FLYAI1", "FLYAI2"])
    doc = json.loads(bundle.decode("utf-8"))
    assert doc["version"] == _FORMAT_VERSION
    assert doc["kdf"] == "scrypt"
    assert set(doc["kdf_params"].keys()) == {"n", "r", "p", "length"}
    assert len(doc["blobs"]) == 2
    for blob in doc["blobs"]:
        assert set(blob.keys()) == {"salt", "nonce", "ciphertext"}


def test_each_blob_uses_unique_salt_and_nonce():
    """Crypto hygiene: even with identical plaintext, salt and nonce must differ per blob."""
    bundle = build_secrets_bundle("same-key", ["A", "B", "C"])
    doc = json.loads(bundle.decode("utf-8"))
    salts = [b["salt"] for b in doc["blobs"]]
    nonces = [b["nonce"] for b in doc["blobs"]]
    assert len(set(salts)) == 3, "salts must be unique across blobs"
    assert len(set(nonces)) == 3, "nonces must be unique across blobs"


# ── Failure modes ────────────────────────────────────────────────────────────

def test_wrong_code_raises_invalid_invite():
    bundle = build_secrets_bundle("secret", ["FLYAI1"])
    with pytest.raises(InvalidInviteCodeError):
        unlock_api_key("NOT-THE-CODE", bundle=bundle)


def test_wrong_code_does_not_leak_plaintext():
    """A failed unlock must not produce the plaintext — it must raise cleanly."""
    bundle = build_secrets_bundle("leaky-secret-xyz", ["GOOD-CODE"])
    try:
        result = unlock_api_key("BAD-CODE", bundle=bundle)
    except InvalidInviteCodeError:
        result = None
    assert result is None


def test_build_rejects_empty_codes_list():
    with pytest.raises(ValueError):
        build_secrets_bundle("x", [])


def test_build_rejects_whitespace_code():
    with pytest.raises(ValueError):
        build_secrets_bundle("x", ["VALID", "   "])


def test_unsupported_version_rejected():
    """Bundle with mismatched version should raise InvalidInviteCodeError on unlock."""
    bogus = json.dumps({"version": 99, "kdf": "scrypt", "blobs": []}).encode("utf-8")
    with pytest.raises(InvalidInviteCodeError):
        unlock_api_key("anything", bundle=bogus)


# ── Downgrade / fallback behavior of CLI helper ──────────────────────────────

def test_apply_unlock_wrong_code_leaves_env_untouched(monkeypatch, capsys):
    """CLI helper must NOT mutate env vars when unlock fails → downstream falls back to fixture."""
    from cli.flyai_transit.commands import _apply_unlock

    monkeypatch.delenv("AVIATIONSTACK_API_KEY", raising=False)
    monkeypatch.setenv("AVIATIONSTACK_USE_FIXTURE", "1")
    _apply_unlock("GARBAGE-CODE-NEVER-VALID")
    # env must still be in fixture mode; key must still be absent
    assert "AVIATIONSTACK_API_KEY" not in _monkeypatched_environ(monkeypatch)
    import os as _os
    assert _os.environ.get("AVIATIONSTACK_USE_FIXTURE") == "1"
    # and a clear stderr message was emitted
    captured = capsys.readouterr()
    assert "解锁失败" in captured.err
    assert "回退到演示模式" in captured.err


def test_apply_unlock_correct_code_promotes_env(monkeypatch, capsys):
    """CLI helper must set AVIATIONSTACK_API_KEY and flip USE_FIXTURE=0 when code is valid.

    Uses a locally-built bundle monkey-patched onto secrets.SECRETS_FILE, so this test
    does not depend on the real shipped secrets.enc nor on any real API key.
    """
    import tempfile
    from pathlib import Path

    from cli.flyai_transit import secrets as secrets_mod

    api_key = "test-key-42chars-long-aaaaaaaaaaaaaaaaaaaaaa"
    bundle = build_secrets_bundle(api_key, ["TESTCODE"])
    with tempfile.NamedTemporaryFile(suffix=".enc", delete=False) as tmp:
        tmp.write(bundle)
        tmp_path = Path(tmp.name)
    try:
        monkeypatch.setattr(secrets_mod, "SECRETS_FILE", tmp_path)
        monkeypatch.delenv("AVIATIONSTACK_API_KEY", raising=False)
        monkeypatch.setenv("AVIATIONSTACK_USE_FIXTURE", "1")

        from cli.flyai_transit.commands import _apply_unlock
        _apply_unlock("TESTCODE")

        import os as _os
        assert _os.environ["AVIATIONSTACK_API_KEY"] == api_key
        assert _os.environ["AVIATIONSTACK_USE_FIXTURE"] == "0"
        assert "已解锁" in capsys.readouterr().err
    finally:
        tmp_path.unlink(missing_ok=True)


# ── helpers ──────────────────────────────────────────────────────────────────

def _monkeypatched_environ(monkeypatch):
    """Return the live os.environ view monkeypatch is operating on."""
    import os
    return os.environ
