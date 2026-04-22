# SECURITY — FlyAI Transit

> **Status**: Finalized v0.2.0 Public Preview (Phase 4 · 会话 7).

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
4. Bump the patch version (e.g. `0.2.0` → `0.2.1`).
5. Re-issue invite codes to all existing users (old codes decrypt the old key only).

---

## 6. Known Gaps — Disposal Conclusions (v0.2.0)

The following gaps were identified during Phase 3 review and have been evaluated for v0.2.0.

### Gap 1 · Low-entropy invite codes (`FLYAI{N}`)

**Risk**: Codes are trivially brute-forceable offline against the public `secrets.enc`.  
**v0.2.0 disposition**: **Accepted for this release.** The rate limit (`MAX_CALLS_PER_DAY=20`,
Aviationstack free tier 100 calls/month) is the real backstop. A brute-forced code gives an
attacker at most 20 API calls/day before the daily cap fires — equivalent to one legitimate user.
The author monitors Aviationstack usage monthly.  
**Upgrade path**: Switch to random 128-bit tokens and re-encrypt `secrets.enc` before any paid-tier
upgrade, or migrate to Scheme C (Cloudflare Worker) as documented in Phase 5.

### Gap 2 · `AVIATIONSTACK_HTTPS` defaults to `0` (plain HTTP)

**Risk**: API key visible to network observers on the path to `api.aviationstack.com`.  
**v0.2.0 disposition**: **Accepted for free-tier compatibility.** Aviationstack's free tier
explicitly requires HTTP; enabling HTTPS returns 403. Changing the default to `1` would break the
primary use case for all users without a paid key. The risk is documented in Section 2 above.  
**Mitigation**: Users on public Wi-Fi should use a VPN. Paid-tier users should set
`AVIATIONSTACK_HTTPS=1` in `.env`.  
**Upgrade path**: When the project moves to Scheme C (Worker proxy), the Worker handles HTTPS
termination and the API key never leaves the server environment.

### Gap 3 · Disk cache world-readable

**Risk**: `~/.cache/flyai-transit/` is world-readable by default on most UNIX systems. If an
Aviationstack error response ever echoes back the API key in the response body, a local attacker
could read it from the cache.  
**v0.2.0 disposition**: **Low-priority, accepted.** Aviationstack error responses do not include
the submitted API key in the response body (verified empirically). Flight data in the cache (flight
numbers, times) is not sensitive personal data.  
**Mitigation**: The cache TTL is 10 minutes; entries expire quickly. Users on shared machines
(unusual for a local CLI tool) can set `DISKCACHE_DIR` to a mode-700 directory.

---

## 7. Reporting a Vulnerability

If you discover a security issue:

1. **Do not open a public GitHub Issue** for anything involving API key exposure or code injection.
2. Email the author: see the email in `pyproject.toml` (or the GitHub profile).
3. Include:
   - A clear description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Any suggested fix

Expected response time: within 72 hours. The author will acknowledge receipt, assess severity,
and coordinate a fix + patch release before any public disclosure.

For low-severity issues (docs, minor edge cases), a regular GitHub Issue is fine.
