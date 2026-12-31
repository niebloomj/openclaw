#!/usr/bin/env python3
import re, subprocess, sys, time, xml.etree.ElementTree as ET
phase, out = sys.argv[1], sys.argv[2]
PKG = "ai.openclaw.app.debug"
def adb(*a):
    reads = a[0] == "exec-out"
    for attempt in range(5 if reads else 1):
        r = subprocess.run(["adb", *a], capture_output=True, timeout=90)
        if r.returncode == 0:
            return r.stdout
        print("adb failed", a, r.returncode, r.stderr[-300:], flush=True)
        time.sleep(5)
        subprocess.run(["adb", "wait-for-device"], timeout=60)
    r.check_returncode()
def nodes():
    raw = adb("exec-out", "uiautomator", "dump", "/dev/tty").decode("utf-8", "replace")
    s, e = raw.find("<?xml"), raw.rfind("</hierarchy>")
    if s < 0 or e < 0:
        return "", []
    xml = raw[s:e + 12]
    return xml, list(ET.fromstring(xml).iter("node"))
def match(n, label):
    return any(re.fullmatch(label, n.get(k, "")) for k in ("text", "content-desc"))
def wait(label, timeout=60):
    end = time.time() + timeout
    while time.time() < end:
        _, ns = nodes()
        for n in ns:
            if match(n, label):
                return n
        time.sleep(1)
    shot("zz-timeout")
    raise SystemExit("timeout waiting for " + label)
def tap_node(n):
    l, t, r, b = map(int, re.findall(r"\d+", n.get("bounds")))
    adb("shell", "input", "tap", str((l + r) // 2), str((t + b) // 2))
    time.sleep(1.5)
def tap(label):
    tap_node(wait(label))
def shot(name):
    time.sleep(2)
    xml, _ = nodes()
    open(f"{out}/{phase}-{name}.xml", "w").write(xml)
    open(f"{out}/{phase}-{name}.png", "wb").write(adb("exec-out", "screencap", "-p"))
    print("captured", phase, name, flush=True)
def launch(scene):
    adb("shell", "am", "force-stop", PKG)
    adb("shell", "am", "start", "-W", "-n", PKG + "/ai.openclaw.app.MainActivity",
        "--ez", "openclaw.screenshotMode", "true", "--es", "openclaw.screenshotScene", scene)
    tap("Show Sidebar")
    tap("Threads")
    wait("Loose notes")
def toggle_all(label):
    for _ in range(20):
        _, ns = nodes()
        hit = [n for n in ns if match(n, label)]
        if not hit:
            return
        tap_node(hit[0])
    raise SystemExit("could not finish " + label)
def sort_menu():
    tap("Sort: .*")
    wait("Oldest first")
def layout():
    tap("Toggle thread layout")
def states(prefix):
    shot(prefix + "-detailed-expanded")
    toggle_all("Collapse child sessions")
    shot(prefix + "-detailed-collapsed")
    layout()
    shot(prefix + "-compact-collapsed")
    toggle_all("Expand child sessions")
    shot(prefix + "-compact-expanded")

launch("project-threads")
shot("00-manual-default")
sort_menu()
shot("01-sort-menu")
if phase == "after":
    tap("Group by Project")
    sort_menu()
    shot("02-sort-menu-checked")
tap("Sort: .*")
wait("Toggle thread layout")
states("10-running")
launch("project-threads")
shot("20-cold-relaunch")
launch("project-threads-stopped")
states("30-stopped")
if phase == "after":
    launch("project-threads")
    sort_menu()
    tap("Group by Project")
    shot("40-toggle-off-manual")
    launch("project-threads")
    shot("41-toggle-off-cold-relaunch")
