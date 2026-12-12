#!/usr/bin/env python3
"""Mutation battery for notice_idle_tick_test.lua (src/NoticeQueue.lua). Anchors apply exactly once; each mutant must FAIL the runner."""
import subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
F = "src/NoticeQueue.lua"
GUARD = "    if #self.queue == 0 then return end\n"
BLK = "    if self:isBlocked() then return end\n"
MUT = [
 ("revert: blocked check before empty check", GUARD + "    -- Queue silently while the tablet or a menu is up; surface after it closes.\n" + BLK,
   "    -- Queue silently while the tablet or a menu is up; surface after it closes.\n" + BLK + GUARD),
 ("drop empty guard", GUARD, ""),
 ("drop blocked guard", BLK, ""),
 ("empty guard > 1", GUARD, "    if #self.queue <= 1 then return end\n"),
 ("empty guard inverted", GUARD, "    if #self.queue ~= 0 then return end\n"),
 ("blocked guard inverted", BLK, "    if not self:isBlocked() then return end\n"),
 ("never take from queue", "    self.current = table.remove(self.queue, 1)\n", "    self.current = nil\n"),
 ("take newest", "    self.current = table.remove(self.queue, 1)\n", "    self.current = table.remove(self.queue)\n"),
 ("no show timer", "    self.timer   = MHNoticeQueue.SHOW_MS\n    surface", "    self.timer   = 0\n    surface"),
 ("no surface", "    surface(self.current)\nend", "end"),
 ("hudsHidden no longer blocks", "        if hud.hudsHidden then return true end\n", ""),
 ("gui visible no longer blocks", "if ok and visible then return true end", "if ok and visible then return false end"),
 ("isBlocked always false", "    return false\nend\n\n--- Post a notice.", "    return false\nend\nfunction MHNoticeQueue:isBlocked() return false end\n\n--- Post a notice."),
]
def run():
    r = subprocess.run(["node", "run-tests.mjs"], cwd=ROOT / "tools/test", capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=180)
    return r.returncode
assert run() == 0
p = ROOT / F; orig = p.read_text(encoding="utf-8"); bad = 0
for name, a, b in MUT:
    assert orig.count(a) == 1, f"anchor not once: {name} ({orig.count(a)})"
    p.write_text(orig.replace(a, b), encoding="utf-8")
    try: rc = run()
    finally: p.write_text(orig, encoding="utf-8")
    bad += rc == 0
    print("KILLED  " if rc else "SURVIVED", name)
print(f"killed {len(MUT)-bad}/{len(MUT)}"); sys.exit(1 if bad else 0)
