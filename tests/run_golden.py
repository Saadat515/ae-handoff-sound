#!/usr/bin/env python3
"""Golden test: regenerate JSX from the golden manifest, diff, and syntax-check.

The syntax check parses the generated JSX with `node --check` (on a .js copy,
since node rejects the .jsx extension) so a malformed builder string — e.g. a
real newline inside a single-quoted JS string — fails here instead of in AE.
Skipped with a notice when node is not installed.
"""
import pathlib, shutil, subprocess, sys, tempfile
here = pathlib.Path(__file__).resolve().parent
out = here / "golden-build.actual.jsx"
r = subprocess.run([sys.executable, str(here.parent/"scripts/manifest_to_ae.py"),
                    str(here/"golden-manifest.json"), str(out)], capture_output=True, text=True)
if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
node = shutil.which("node")
if node:
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as tf:
        tf.write(out.read_text()); tmp = tf.name
    c = subprocess.run([node, "--check", tmp], capture_output=True, text=True)
    pathlib.Path(tmp).unlink(missing_ok=True)
    if c.returncode:
        print("FAIL: generated JSX does not parse (node --check)")
        print(c.stdout, c.stderr); sys.exit(1)
    print("PASS: generated JSX parses (node --check)")
else:
    print("SKIP: node not found, JSX syntax check not run")
expected = (here/"golden-build.jsx").read_text(); actual = out.read_text()
if expected != actual:
    print("FAIL: JSX differs from golden snapshot"); sys.exit(1)
print("PASS: JSX matches golden snapshot")
