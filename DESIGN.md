# voseb design notes

These design notes explain why voseb keeps its vary watch report sorted, small and free of runtime dependencies.

Scope: vary watch for HTTP exchanges, nothing else.

- Deterministic output: findings are sorted before printing.
- No network access and no dependencies.
- Redirects drop or keep the method depending on the status code, so the parser treats that case explicitly.
