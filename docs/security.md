# Security notes

## Implemented controls

- Passwords are hashed with Argon2 through `pwdlib`.
- JWT signing keys and database credentials come from environment variables.
- Protected endpoints derive the user ID from the validated bearer token.
- Import, event, alert, and dashboard queries include ownership conditions.
- Uploads accept only `.csv` and `.json`, enforce a 5 MB limit, require UTF-8, and
  validate every row with Pydantic.
- SQLAlchemy constructs parameterized statements.
- CORS origins are configurable.
- Demo records use synthetic identities and documentation-only IP ranges.
- Application errors return controlled messages rather than stack traces.

## Known limitations

- This is not a real-time SIEM and has no agent or streaming pipeline.
- Rule-based alerts can produce false positives.
- The application does not automatically block IP addresses.
- Imports are file based.
- Authentication is intentionally simplified and omits production hardening such as
  token revocation, refresh-token rotation, MFA, and password reset.
- The frontend stores its JWT in local storage for learning-project simplicity.
  A production application should prefer a carefully configured secure, HTTP-only,
  same-site cookie and add CSRF protection where required.
- Rate limiting is not implemented for authentication or upload endpoints.

Report security concerns privately before opening a public issue containing sensitive
details. Do not submit real logs or personal data to a demo deployment.
