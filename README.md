# Raw Claude Desktop Cache Evidence: Sift Science (`s-cdn.anthropic.com`)

Unedited Chromium Simple Cache (`*_0`) files extracted from macOS Claude Desktop (`~/Library/Application Support/Claude/Cache/Cache_Data`) showing third-party fraud tracker **Sift Science** loaded via CNAME cloaking (`s-cdn.anthropic.com` → `b-0.hexagon-cdn.com`) and receiving plaintext private chat titles alongside account UUIDs and device fingerprints.

> **Context:** Anthropic lists Sift on its public Subprocessor List for *"Fraud and abuse detection."* What these raw files demonstrate is **(1)** first-party CNAME cloaking behind `s-cdn.anthropic.com`, and **(2)** that Sift’s default page-view beacon received **plaintext private conversation titles** (including a personal health query) tied directly to a Claude account UUID, chat URL, and ~75 hardware/browser fingerprint parameters. Message body text was **not** in this beacon.

I chose this particular beacon file among many for illustrative purposes. This beacon file does not represent the most sensitive information of mine that was sent to Sift.

---

## Files Included

| File | Size | SHA-256 | What It Contains |
| :--- | ---: | :--- | :--- |
| `198745b96454e578_0` | 6,437 B | `ccc793dd6ed197c16f9cdf82435b9e3a77eacec06779a955d269728b92145d0c` | Raw `HTTP/1.1 200` beacon response (`2026-09-11 20:46:34 GMT`) from `https://s-cdn.anthropic.com/images/497750.gif` carrying `t=B12%20and%20pins%20and%20needles%20relief%20-%20Claude`, `/chat/<uuid>`, account/session IDs (`ui`, `uu`, `S`), ~75 fingerprint params, 1×1 `GIF89a` body, and embedded `Sift Science, Inc.` DigiCert TLS certificate chain. |
| `2fc9766c30157916_0` | 25,301 B | `6c5d32245caddeb4190a95ea18685689c6baebcce3290d45fe22eb02c75ebd5f` | Raw cached `https://s-cdn.anthropic.com/s.js` (`2026-11-24`, gzip-compressed Sift script bundling `fingerprintjs2` + `hexagon-analytics.com`) with embedded `Sift Science, Inc.` TLS cert chain. |
| `SHA256SUMS.txt` | 170 B | — | Checksums for both raw files. |

---

## Verify These Files Locally

```bash
# 1. Verify hashes
shasum -a 256 -c SHA256SUMS.txt

# 2. Inspect outbound URL, HTTP 200 response, and Sift Science TLS cert in the raw beacon
strings 198745b96454e578_0 | grep -E 's-cdn\.anthropic\.com|HTTP/1\.1|Sift Science|hexagon-cdn'

# 3. Decompress and inspect the cached s-cdn.anthropic.com/s.js header (FingerprintJS2 + Sift)
python3 -c 'import zlib; d=open("2fc9766c30157916_0","rb").read(); print(zlib.decompressobj(16+zlib.MAX_WBITS).decompress(d[d.find(b"\x1f\x8b\x08"):]).decode()[:600])'
```

---

## Check Your Own Mac (Claude Desktop)

Anyone who has used Claude Desktop on macOS can independently check their own local cache:

```bash
grep -a -r -l 's-cdn.anthropic.com/images/' ~/Library/"Application Support"/Claude/Cache/Cache_Data | head -n 1 | xargs -I {} strings "{}" | grep -E 's-cdn\.anthropic\.com/images/|HTTP/1\.1|Sift Science|hexagon-cdn'
```

*Note: If you share your own terminal output publicly, scrub `S=`, `ui=`, and `uu=` first (append `| sed -E 's/([?&](S|ui|uu)=)[^&]*/\1<REDACTED>/g'`).*

---

## Check Your Own Machine (Cross-Platform)

To scan **all** cached Claude Desktop beacon files on **macOS, Linux, or Windows** (not just the first match), run the included read-only Python 3 script:

```bash
# Privacy-safe summary (redacts account/session IDs, chat UUIDs, and titles)
python3 check_cache.py

# Inspect plaintext titles locally (do NOT post this output publicly)
python3 check_cache.py --show-titles

# Specify a custom cache directory (e.g. this repo directory to test)
python3 check_cache.py --cache-dir .
```

Default cache locations checked automatically:
- **macOS:** `~/Library/Application Support/Claude/Cache/Cache_Data`
- **Linux:** `$XDG_CONFIG_HOME/Claude/Cache/Cache_Data` (defaults to `~/.config/Claude/Cache/Cache_Data`)
- **Windows:** `%APPDATA%\Claude\Cache\Cache_Data`

What it reports:
- Cached `s-cdn.anthropic.com/s.js` and `s-cdn.anthropic.com/images/*.gif` beacon file counts
- Number of unique `(title, url)` pairs and whether `/chat/<uuid>` pages were sent
- Query parameter count per beacon (fingerprinting telemetry)
- Timezone reported in `ft=` (if sharing output publicly, consider removing this line too)
