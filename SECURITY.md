# SECURITY — FlyAI Transit

> **Status**: Skeleton (Phase 3c-B). Phase 4 (会话 7) will review and finalize.

---

## 1. Threat Model

### Invite code

The invite code (`FLYAI_UNLOCK_CODE` / `--unlock`) is a **social-layer rate limit**, not a
cryptographic vault.

- `cli/flyai_transit/secrets.enc` stores an AES-GCM ciphertext of the Aviationstack API key.
- The invite code is used locally to derive the decryption key (PBKDF2-HMAC-SHA256).
- The ciphertext format is public (anyone who reads `secrets.py` knows the scheme).
- The invite codes use a low-entropy scheme (`FLYAI{N}`), making them **trivially brute-forceable
  offline** — GPU crack cost is negligible once `secrets.enc` is downloaded from the repo.

**Consequence**: the invite code provides no meaningful confidentiality for the API key. Its only
real function is a speed bump that, combined with the `MAX_CALLS_PER_DAY=20` hard limit, prevents
accidental quota exhaustion from casual sharing. Do not rely on it to protect a high-value API key.

If the API key has meaningful cost exposure, upgrade to **Scheme C** (Cloudflare Worker gateway —
documented in the plan file, Phase 5).

---

## 2. Data Boundaries

### API key transmission

- `AVIATIONSTACK_API_KEY` is sent as a plain HTTP query parameter to `api.aviationstack.com`
  when `AVIATIONSTACK_HTTPS=0` (default, required by the free tier).
- The paid Aviationstack tier supports HTTPS. Set `AVIATIONSTACK_HTTPS=1` in `.env` to enable it.
  Free-tier accounts will receive a 403 error on HTTPS — this is an Aviationstack restriction,
  not a bug in this codebase.
- **Implication**: on the free tier, the API key is visible to any network observer on the path
  between the client machine and `api.aviationstack.com`. On a trusted home/office network this is
  acceptable; on public Wi-Fi, use a VPN or upgrade to the paid tier.

### Local data

- All plan computation runs locally (stdio MCP transport, no outbound calls beyond Aviationstack).
- Fixture data (`tests/fixtures/aviationstack/`) is static JSON; no PII.
- Disk cache (`~/.cache/flyai-transit/` or OS temp, managed by `diskcache`) contains raw
  Aviationstack API responses. These include flight numbers and times but no traveler identity.

---

## 3. Network Boundary

- Aviationstack is the **only** external network dependency for live data.
- When `api.aviationstack.com` is unreachable (proxy, firewall, quota), the system automatically
  degrades to the fixture / rule tier. Plans are still generated; `source_type` fields identify
  which data came from rules vs live API.
- The share page (`web/share/`) is a local Next.js server — no cloud calls.

---

## 4. Quota & Rate Limiting

| Limit | Value | Enforcement |
|---|---|---|
| `AVIATIONSTACK_MAX_CALLS_PER_DAY` | **20** (default) | Hard counter in `diskcache`; raises `QuotaExceededError` |
| Aviationstack free tier | 100 calls / month | Upstream; not enforced by this code |
| Cache TTL | 10 minutes | Repeat calls for same flight+date hit cache, not API |

When `QuotaExceededError` is raised, the system falls back to cached data if available, then to
fixture data. A plan is always returned — the `source_type` field indicates the data provenance.

---

## 5. Key Rotation

If the Aviationstack API key is compromised or expired:

1. Generate a new key from your Aviationstack dashboard.
2. Re-encrypt:
   ```bash
   python -m cli.flyai_transit.secrets encrypt
   # Prompts for the new key and an invite code (passphrase).
   # Writes a new secrets.enc.
   ```
3. Commit the updated `secrets.enc`.
4. Bump the patch version (e.g. `0.2.0rc1` → `0.2.1`).
5. Re-issue invite codes to all existing users (old codes decrypt the old key only).

---

## 6. Known Gaps (to be addressed in Phase 4)

- Low-entropy invite codes (`FLYAI{N}`) — consider switching to random 128-bit tokens for Phase 4
  public release.
- `AVIATIONSTACK_HTTPS` defaults to `0` (plain HTTP) for free-tier compatibility; consider making
  `1` the default and documenting the free-tier exception more prominently.
- Disk cache is world-readable by default on most UNIX systems — no flight data is sensitive, but
  if the API key leaks into a cached error response, it could be read by local users.
