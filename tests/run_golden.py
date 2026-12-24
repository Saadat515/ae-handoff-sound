#!/usr/bin/env python3
"""Golden test: regenerate JSX from the golden manifest and diff."""
import subprocess, sys, pathlib
here = pathlib.Path(__file__).resolve().parent
out = here / "golden-build.actual.jsx"
r = subprocess.run([sys.executable, str(here.parent/"scripts/manifest_to_ae.py"),
                    str(here/"golden-manifest.json"), str(out)], capture_output=True, text=True)
if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
expected = (here/"golden-build.jsx").read_text(); actual = out.read_text()
if expected != actual:
    print("FAIL: JSX differs from golden snapshot"); sys.exit(1)
print("PASS: JSX matches golden snapshot")
