# Code standards

- Use descriptive snake_case names. Keep comparison logic independent of file I/O so tests can pass data directly.
- Preserve deterministic ordering. Never treat parse errors as a clean scan.
- When a policy changes, add a positive case, a negative case and a boundary case before implementation.
- Keep the default JSON stable for automation. Send errors to stderr and avoid printing raw reports in logs.
- Prefer synthetic fixtures. Document new dependencies and why the standard library no longer suffices.
