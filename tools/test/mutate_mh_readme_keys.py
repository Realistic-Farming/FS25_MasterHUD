#!/usr/bin/env python3
"""Mutation battery for readme_keybinds_test.lua. Each anchor must apply exactly once
and the runner must then FAIL (mutant killed). Files are restored after each run."""
import subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
MUT = [
 ("README toggle key G->H", "README.md", "`Right Shift + G`", "`Right Shift + H`"),
 ("README toggle back to Shift+H", "README.md", "`Right Shift + G`", "`Shift+H`"),
 ("README edit key B->G", "README.md", "`Right Shift + B`", "`Right Shift + G`"),
 ("README edit marked unbound again", "README.md", "| `Right Shift + B` |", "| *Edit HUD Layout* action |"),
 ("README toggle row loses its action tag", "README.md", "(`MH_TOGGLE_ALL_HUDS`)", "(toggle)"),
 ("README edit row loses its action tag", "README.md", "(`MH_EDIT_HUDS`;", "(edit;"),
 ("README modifier Right Shift -> Left Shift (toggle)", "README.md", "| `Right Shift + G` |", "| `Left Shift + G` |"),
 ("modDesc toggle key g->h", "modDesc.xml", 'input="KEY_rshift KEY_g"', 'input="KEY_rshift KEY_h"'),
 ("modDesc edit key b->n", "modDesc.xml", 'input="KEY_rshift KEY_b"', 'input="KEY_rshift KEY_n"'),
 ("modDesc toggle modifier rshift->lctrl", "modDesc.xml", 'input="KEY_rshift KEY_g"', 'input="KEY_lctrl KEY_g"'),
 ("modDesc edit binding removed", "modDesc.xml", '<binding device="KB_MOUSE_DEFAULT" input="KEY_rshift KEY_b" />', ''),
 ("modDesc toggle binding removed", "modDesc.xml", '<binding device="KB_MOUSE_DEFAULT" input="KEY_rshift KEY_g" />', ''),
 ("modDesc edit actionBinding renamed", "modDesc.xml", '<actionBinding action="MH_EDIT_HUDS">', '<actionBinding action="MH_EDIT_HUDS2">'),
]
def run():
    r = subprocess.run(["node", "run-tests.mjs"], cwd=ROOT / "tools/test", capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=180)
    return r.returncode, r.stdout
rc, _ = run()
assert rc == 0, "baseline must be green"
bad = 0
for name, f, a, b in MUT:
    p = ROOT / f
    orig = p.read_text(encoding="utf-8")
    assert orig.count(a) == 1, f"anchor not exactly once: {name} ({orig.count(a)})"
    p.write_text(orig.replace(a, b), encoding="utf-8")
    try:
        rc, out = run()
    finally:
        p.write_text(orig, encoding="utf-8")
    killed = rc != 0
    bad += (not killed)
    print(("KILLED  " if killed else "SURVIVED"), name)
print(f"killed {len(MUT)-bad}/{len(MUT)}")
sys.exit(1 if bad else 0)
