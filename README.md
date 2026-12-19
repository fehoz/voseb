# voseb

voseb grew out of a script I kept copying between projects to handle vary watch in HTTP exchanges.

voseb: compact http utility for vary watch (python)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about vary watch
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/fehoz/voseb/releases) and [wiki](https://github.com/fehoz/voseb/wiki)

## Install

```sh
pip install git+https://github.com/fehoz/voseb
```

No runtime dependencies. Tested with Python 3.10+.

## Usage

```sh
python3 src/main.py input.http
```

Or from code:

```python
from main import run

status = run(["--fix", "data.http"])
print(status)
```

Exit status is 0 when every request passes, 1 when something needs attention, 2 on bad input.

## Options

| Flag | What it does |
|---|---|
| `--quiet` | print nothing, only set the exit code |
| `--stdin` | read from standard input instead of a file |
| `--max N` | stop after N requests |
| `--strict` | fail on the first problem instead of collecting all of them |
| `--fix` | write a corrected copy next to the input |

## Why

Most projects meet this problem only at the edges, which is why it is easy to get wrong: Access-Control-Allow-Origin cannot be '*' when credentials are included, and a 304 response carries no body, so validators matter.

## Edge cases it handles

- Vary: Origin is needed when the allowed origin depends on the request.
- A CORS preflight is only sent for non-simple methods or headers.
- Header names are case-insensitive but some proxies still mangle them.
- Redirects drop or keep the method depending on the status code.

## FAQ

**Can it run in CI?**
Yes. The exit codes are the contract; `--report json` gives machine-readable details.

**Why not use a bigger library?**
Use one if you already depend on it. This is for scripts and CI jobs where a single file is easier to audit.

**What about very large inputs?**
It streams requests where the format allows, so memory stays roughly flat.


## Contributing

Small pull requests with a test case are welcome.

## Background

Access-Control-Allow-Origin cannot be '*' when credentials are included. A 304 response carries no body, so validators matter. Vary: Origin is needed when the allowed origin depends on the request. A CORS preflight is only sent for non-simple methods or headers. Header names are case-insensitive but some proxies still mangle them. Redirects drop or keep the method depending on the status code.

## Example report

```
voseb: request 1: warn - Access-Control-Allow-Origin cannot be '*' when credentials a
voseb: request 2: ok - a 304 response carries no body, so validators matter
voseb: request 3: ok - Vary: Origin is needed when the allowed origin depends on th
voseb: request 4: ok - a CORS preflight is only sent for non-simple methods or head
voseb: request 5: warn - header names are case-insensitive but some proxies still man
voseb: request 6: ok - redirects drop or keep the method depending on the status co
voseb: request 7: warn - Access-Control-Allow-Origin cannot be '*' when credentials a
voseb: request 8: ok - a 304 response carries no body, so validators matter
voseb: request 9: warn - Vary: Origin is needed when the allowed origin depends on th
```

## Testing

The test suite feeds each edge case above through the main.py entry point and compares the report byte for byte with a stored expectation. Add a fixture and an expected report for every bug you fix.

## Design choices

Errors go to stderr and findings to stdout. The parser never guesses silently; it reports ambiguity. There is no configuration file, only flags.

## Changelog

- 0.1.0: first release.
