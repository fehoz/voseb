"""voseb: vary watch.

Reads HTTP exchanges separated by lines starting with ``###``. Each exchange is
a start line, headers, a blank line and an optional body.

``warn``: Access-Control-Allow-Origin ``*`` together with
Access-Control-Allow-Credentials ``true``; or a 304 response that has a body.
``fix``: a specific Access-Control-Allow-Origin without ``Vary: Origin``
(--fix adds the header).

>>> blk = "HTTP/1.1 200 OK\\nAccess-Control-Allow-Origin: https://a.test\\n"
>>> check(blk)[0]
'fix'
>>> check(blk + "Vary: Origin\\n")[0]
'ok'
>>> check(blk + "vary: Accept-Encoding, origin\\n")[0]
'ok'
>>> check("HTTP/1.1 200 OK\\nAccess-Control-Allow-Origin: *\\nAccess-Control-Allow-Credentials: true\\n")[0]
'warn'
>>> check("HTTP/1.1 304 Not Modified\\nETag: x\\n\\nbody")[0]
'warn'
>>> print(check(blk)[1], end="")
HTTP/1.1 200 OK
Access-Control-Allow-Origin: https://a.test
Vary: Origin
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "x.http")
>>> _ = open(p, "w").write("GET /a HTTP/1.1\\n###\\n" + blk + "###\\nHTTP/1.1 304 Not Modified\\n\\nhi\\n")
>>> run([p])
voseb: request 1: ok - GET /a HTTP/1.1
voseb: request 2: fix - HTTP/1.1 200 OK
voseb: request 3: warn - HTTP/1.1 304 Not Modified
1
>>> run(["--strict", "--max", "3", p])
voseb: request 2: fix - HTTP/1.1 200 OK
1
>>> run(["--fix", "--quiet", p])
1
>>> open(p + ".fixed").read().count("Vary: Origin")
1
>>> run([])
2
"""
import re
import sys

VERSION = "0.3.6"
USAGE = "usage: voseb [--quiet] [--stdin] [--max N] [--strict] [--fix] FILE"


def parse(block):
    """Return (start_line, headers_dict_lowercase, body)."""
    parts = re.split(r"\r?\n[ \t]*\r?\n", block.strip("\r\n"), maxsplit=1)
    body = parts[1] if len(parts) > 1 else ""
    lines = parts[0].splitlines()
    headers = {}
    for ln in lines[1:]:
        name, sep, value = ln.partition(":")
        if sep:
            headers[name.strip().lower()] = value.strip()
    return (lines[0] if lines else ""), headers, body.strip()


def check(block):
    """Return (status, block_text_after_fix)."""
    start, h, body = parse(block)
    origin = h.get("access-control-allow-origin")
    if origin == "*" and h.get("access-control-allow-credentials", "").lower() == "true":
        return "warn", block
    if start.split()[1:2] == ["304"] and body:
        return "warn", block
    varies = [v.strip().lower() for v in h.get("vary", "").split(",")]
    if origin and origin != "*" and "origin" not in varies and "*" not in varies:
        head, sep, rest = block.partition("\n\n")
        fixed = head.rstrip("\n") + "\nVary: Origin\n" + (sep + rest if sep else "")
        return "fix", fixed
    return "ok", block


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    quiet = use_stdin = strict = fix = False
    limit = None
    paths = []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--quiet":
            quiet = True
        elif a in ("--stdin", "-"):
            use_stdin = True
        elif a == "--strict":
            strict = True
        elif a == "--fix":
            fix = True
        elif a == "--max":
            try:
                limit = int(args.pop(0))
                assert limit > 0
            except (IndexError, ValueError, AssertionError):
                print("voseb: --max needs a positive integer", file=sys.stderr)
                return 2
        elif a.startswith("-"):
            print("voseb: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not use_stdin and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if use_stdin else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("voseb: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    blocks = [b for b in re.split(r"^###.*$\n?", text, flags=re.M) if b.strip()]
    bad, fixed = 0, []
    for n, block in enumerate(blocks[:limit], 1):
        status, new = check(block)
        fixed.append(new.rstrip("\n"))
        if strict and status == "ok":
            continue
        bad += status != "ok"
        if not quiet:
            print("voseb: request %d: %s - %s" % (n, status, block.strip().splitlines()[0][:70]))
        if strict:
            break
    if fix and not use_stdin:
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as out:
            out.write("\n###\n".join(fixed) + "\n")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
