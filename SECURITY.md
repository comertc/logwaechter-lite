# Security policy

## Supported version

Security fixes are applied to the current `main` branch. This learning project does
not publish long-term support releases.

## Reporting a problem

Please use GitHub's private security advisory feature instead of opening a public
issue when a report contains credentials, personal data, or a practical bypass of an
implemented security control.

Include:

- the affected endpoint or component;
- the conditions needed to reproduce the problem;
- the expected and observed behaviour;
- a minimal reproduction using synthetic data.

Do not test against systems or accounts you do not own. Do not attach real application
logs, access tokens, passwords, or personal information.

## Scope

Useful reports include authentication bypasses, ownership-isolation failures, unsafe
file handling, secret exposure, and dependency vulnerabilities. The limitations
listed in [docs/security.md](docs/security.md), such as the lack of MFA or real-time
monitoring, are known design boundaries rather than undisclosed vulnerabilities.
