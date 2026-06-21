# Security Policy

## Scope & Intent

The Incident Response Runbook Simulator is an **educational, defensive
security training tool**. It contains no exploit code, no malware samples,
and no offensive capabilities. Scenario content describes *defensive*
decision-making (triage, containment, eradication, recovery) and is mapped
to the MITRE ATT&CK framework purely for learning purposes.

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 1.0.x   | ✅        |

## Reporting a Vulnerability

If you discover a security issue in this project (for example, an
injection, denial-of-service, or dependency vulnerability), please report
it responsibly:

1. **Do not** open a public issue containing exploit details.
2. Email the maintainer at the address listed in the repository metadata
   with a description, reproduction steps, and impact.
3. You can expect an acknowledgement within **5 business days** and a
   remediation plan once the report is triaged.

## Security Considerations for Operators

This service is intended for trusted, internal, or training environments.
If you deploy it more broadly, note the following:

- **No authentication.** The API ships without auth. Place it behind an
  authenticating reverse proxy or API gateway before exposing it publicly.
- **In-memory sessions.** Session state lives in process memory only. It is
  not persisted, not encrypted at rest, and is lost on restart. Do not store
  sensitive data in session payloads.
- **Rate limiting.** Write endpoints are rate limited via `slowapi`
  (20 requests/minute per client IP) to reduce abuse. Tune these limits and
  add a global limit for your environment.
- **CORS.** The default configuration allows all origins (`*`) for ease of
  local development. **Restrict `allow_origins` to known hosts in
  production.**
- **Input validation.** All request bodies are validated with Pydantic, and
  scenario files are validated at load time. Invalid decisions return
  `400`, not stack traces.
- **Dependencies.** Keep dependencies patched. Run `pip list --outdated`
  and a vulnerability scanner (e.g. `pip-audit`) regularly.

## Hardening Checklist for Production

- [ ] Restrict CORS `allow_origins` to trusted domains.
- [ ] Set `allow_credentials=False` unless cookies/auth are required.
- [ ] Terminate TLS at a reverse proxy.
- [ ] Add authentication/authorization.
- [ ] Configure structured logging and monitoring.
- [ ] Pin dependency versions and scan them in CI.
