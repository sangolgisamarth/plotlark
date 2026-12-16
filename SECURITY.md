# Security policy

Plotlark processes data locally. See `docs/privacy-security.md` for the design rules.

Please report vulnerabilities privately to the maintainers (do not open a public issue with exploit
details). Include the version, a minimal example and the impact. Supported: the latest release.
Local execution does not remove every risk: treat unknown data files and third-party packages carefully.

Built-in safeguards: HTML escaping, CSV formula neutralisation, pinned and integrity-checked CDN script (opt-in),
`max_bytes` for untrusted files, schema-only `redact=True` reports, and automated dependency audits in CI
(`.github/workflows/ci.yml`, `.github/dependabot.yml`). See `docs/privacy-security.md`.
