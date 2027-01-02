"""Runs the measured route of explore and sums it up. Windows, no packages needed.

  python tools/bench.py run OUT before=PATH/explore.exe after=PATH/explore.exe [--runs 5]
  python tools/bench.py report OUT [--json FILE]

Each run gets its own new save under OUT, so no world of a person is opened. The
versions take turns, and the order changes each round. One route of each comes
before, as a warm-up that is not counted. The save of each run is opened again,
and once more by a copy of the program with a new name, for which the driver has
no compiled shaders yet. Frames and deeds come from the program itself (explore --bench).
Memory and the running time of the GPU come from the counters of Windows, which
are read every 50 ms from outside. docs/benchmarks.md says what each number means.
"""
import ctypes as C
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from ctypes import wintypes as W

EVERY_S = 0.05
# A new world, the saved one, and the saved one without compiled shaders.
PARTS = ("route", "again", "cold")
LIMIT_S = 240
BUDGET_MS = 1000 / 60


# --- outside ------------------------------------------------------------------

class RawValue(C.Structure):
    _fields_ = [("status", W.DWORD), ("time", W.FILETIME), ("first", C.c_longlong), ("second", C.c_longlong), ("multi", W.DWORD)]


class RawItem(C.Structure):
    _fields_ = [("name", W.LPWSTR), ("value", RawValue)]


class Memory(C.Structure):
    _fields_ = [("cb", W.DWORD), ("faults", W.DWORD)] + [(n, C.c_size_t) for n in (
        "peak_working_set", "working_set", "peak_paged", "paged", "peak_nonpaged", "nonpaged", "pagefile", "peak_pagefile", "private")]


class Counters:
    """Running time of the GPU engines (100 ns) and dedicated memory, for each process."""

    def __init__(self):
        self.pdh = C.WinDLL("pdh")
        self.query = C.c_void_p()
        self.must(self.pdh.PdhOpenQueryW(None, 0, C.byref(self.query)))
        self.engines = self.add(r"\GPU Engine(*)\Running Time")
        self.memory = self.add(r"\GPU Process Memory(*)\Dedicated Usage")

    @staticmethod
    def must(code):
        if code:
            raise OSError(f"PDH error {code & 0xffffffff:#x}")

    def add(self, path):
        handle = C.c_void_p()
        self.must(self.pdh.PdhAddEnglishCounterW(self.query, path, 0, C.byref(handle)))
        return handle

    def read(self, handle):
        size, count = W.DWORD(0), W.DWORD(0)
        self.pdh.PdhGetRawCounterArrayW(handle, C.byref(size), C.byref(count), None)
        size = W.DWORD(size.value + 8192)
        buffer = C.create_string_buffer(size.value)
        if self.pdh.PdhGetRawCounterArrayW(handle, C.byref(size), C.byref(count), buffer):
            return []
        items = C.cast(buffer, C.POINTER(RawItem))
        return [(items[i].name, items[i].value.first) for i in range(count.value)]

    def sample(self, pid):
        """GPU time of the process and of all others, and its dedicated memory."""
        self.pdh.PdhCollectQueryData(self.query)
        mine, others = 0, 0
        for name, value in self.read(self.engines):
            if name.startswith(f"pid_{pid}_"):
                mine += value
            else:
                others += value
        return mine, others, sum(v for n, v in self.read(self.memory) if n.startswith(f"pid_{pid}_"))


def cpu_times():
    idle, kernel, user = W.FILETIME(), W.FILETIME(), W.FILETIME()
    C.windll.kernel32.GetSystemTimes(C.byref(idle), C.byref(kernel), C.byref(user))
    value = lambda t: (t.dwHighDateTime << 32) + t.dwLowDateTime
    return value(idle), value(kernel) + value(user)


def process_cpu(handle):
    t = [W.FILETIME() for _ in range(4)]
    C.windll.kernel32.GetProcessTimes(handle, *[C.byref(x) for x in t])
    return sum((x.dwHighDateTime << 32) + x.dwLowDateTime for x in t[2:])


def launch(exe, save, log, counters):
    """One run with a sample every 50 ms. Returns what was seen from outside."""
    memory = C.WinDLL("psapi").GetProcessMemoryInfo
    memory.argtypes = [W.HANDLE, C.POINTER(Memory), W.DWORD]
    idle, total = cpu_times()
    start = time.time_ns()
    with open(log + ".out", "w", encoding="utf8") as said:
        p = subprocess.Popen([exe, save, "--bench", log], stdout=said, stderr=subprocess.STDOUT)
        handle, samples, m = int(p._handle), [], Memory()
        m.cb = C.sizeof(m)
        while p.poll() is None:
            now = time.time_ns()
            mine, others, dedicated = counters.sample(p.pid)
            # An entry that is gone at the end must not hide the peak.
            if memory(handle, C.byref(m), m.cb):
                samples.append([now, mine, others, dedicated, m.working_set, m.private, m.peak_working_set, m.peak_pagefile, process_cpu(handle)])
            if (now - start) > LIMIT_S * 1e9:
                p.kill()
                raise SystemExit(f"{log} took longer than {LIMIT_S} s")
            time.sleep(EVERY_S)
    idle2, total2 = cpu_times()
    # The load of the computer without this program.
    busy = (total2 - total) - (idle2 - idle) - (samples[-1][8] if samples else 0)
    outside = {"start": start, "code": p.returncode, "others_cpu": max(busy, 0) / max(total2 - total, 1), "samples": samples}
    with open(log + ".json", "w", encoding="utf8") as f:
        json.dump(outside, f)
    if p.returncode:
        raise SystemExit(f"{log}: explore ended with {p.returncode}\n" + open(log + ".out", encoding="utf8").read()[-2000:])


def machine():
    ask = ("$v=Get-CimInstance Win32_VideoController|?{$_.CurrentRefreshRate};$c=Get-CimInstance Win32_Processor;"
           "$o=Get-CimInstance Win32_OperatingSystem;$m=(Get-CimInstance Win32_PhysicalMemory|measure Capacity -Sum).Sum/1GB;"
           "\"$($c.Name.Trim()), $([math]::Round($m)) GB, Windows $($o.Version)\";"
           "$v|%{\"$($_.Name), driver $($_.DriverVersion), $($_.CurrentHorizontalResolution)x$($_.CurrentVerticalResolution) at $($_.CurrentRefreshRate) Hz\"}")
    return subprocess.run(["powershell", "-NoProfile", "-Command", ask], capture_output=True, text=True).stdout.strip().splitlines()


def run(out, versions, runs):
    os.makedirs(out, exist_ok=True)
    counters = Counters()
    with open(os.path.join(out, "machine.json"), "w", encoding="utf8") as f:
        json.dump({"machine": machine(), "python": platform.python_version(), "when": time.strftime("%Y-%m-%d %H:%M"), "runs": runs,
                   "versions": {k: os.path.abspath(v) for k, v in versions}}, f, indent=1)
    for i in range(runs + 1):
        for label, exe in versions if i % 2 else versions[::-1]:
            base = os.path.join(out, f"{label}-{i}")
            if os.path.exists(base + "-save"):
                raise SystemExit(f"{base}-save is there already. Take a new OUT.")
            for part in PARTS if i else ("route",):
                t = time.time()
                program = os.path.abspath(exe)
                if part == "cold":
                    program = os.path.abspath(f"{base}-{time.time_ns()}.exe")
                    shutil.copyfile(exe, program)
                launch(program, base + "-save", f"{base}-{part}.csv", counters)
                if part == "cold":
                    os.remove(program)
                print(f"{label} {i} {part}: {time.time() - t:.1f} s", flush=True)


# --- sums ---------------------------------------------------------------------

def at(values, percent):
    """The nearest rank, as in explore."""
    values = sorted(values)
    return values[(len(values) - 1) * percent // 100] if values else float("nan")


def read(log):
    r = {"moments": {}, "legs": {}, "ends": {}, "arrivals": {}, "deeds": [], "pictures": {}, "drops": {}, "eyes": {}, "frames": []}
    names = None
    with open(log, encoding="utf8") as f:
        for line in f:
            kind, *rest = line.rstrip("\n").split(",")
            if kind == "moment":
                r["moments"][rest[0]] = int(rest[1])
            elif kind == "begin":
                r["legs"][rest[0]] = [int(rest[1]), None]
            elif kind == "end":
                r["legs"][rest[0]][1] = int(rest[1])
                r["ends"][rest[0]] = [int(x) for x in rest[2:]]
            elif kind == "arrival":
                r["arrivals"][rest[0]] = float(rest[1])
            elif kind == "picture":
                r["pictures"][rest[0]] = float(rest[1])
            elif kind == "drops":
                r["drops"][rest[0]] = int(rest[1])
            elif kind == "deed":
                r["deeds"].append({"leg": rest[0], "kind": rest[1], "call": float(rest[2]), "ready": float(rest[3]), "shown": float(rest[4]), "done": float(rest[5]), "frames": int(rest[6])})
            elif kind == "frame" and names is None:
                names = rest
            elif kind == "frame":
                r["frames"].append({n: (v if n == "leg" else int(v)) for n, v in zip(names, rest)})
            elif kind == "eye":
                r["eyes"][rest[0]] = rest[1:]
            elif kind in ("size", "adapter", "pit"):
                r[kind] = rest
    with open(log + ".json", encoding="utf8") as f:
        r["outside"] = json.load(f)
    return r


def between(samples, t, column):
    """A counter at a time between two samples."""
    for a, b in zip(samples, samples[1:]):
        if a[0] <= t <= b[0]:
            return a[column] + (b[column] - a[column]) * (t - a[0]) / (b[0] - a[0])
    return None


GROUPS = [
    ("Rest at the start", lambda n: n == "rest"),
    ("Walk", lambda n: n == "walk"),
    ("Climb to space", lambda n: n == "climb"),
    ("Descent from 4,000 km", lambda n: n == "descent"),
    ("Flight over the bay", lambda n: n == "bay"),
    ("Shore", lambda n: n == "shore"),
    ("Single digs, dry", lambda n: n == "digs"),
    ("Digs without a pause, dry", lambda n: n == "dig-burst"),
    ("Water at rest", lambda n: n == "pool-rest"),
    ("Single digs under water", lambda n: n == "wet-digs"),
    ("Digs without a pause under water", lambda n: n == "wet-burst"),
    ("Pits and pouring", lambda n: n in ("pool", "pit")),
    ("Channel to the sea", lambda n: n == "channel"),
    ("At the channel, before leaving", lambda n: n in ("before", "before-walk")),
    ("Places, first visit", lambda n: n.startswith("route-1")),
    ("Places, second visit", lambda n: n.startswith("route-2")),
    ("At the channel, after the route", lambda n: n in ("return", "return-walk")),
]


def cpu(f):
    """Work of the main thread in a frame, without waiting for the screen: neither for a picture to draw to, nor to hand it over."""
    return f["work_us"] - f["present_us"]


def quiet(frames):
    """Frames of play. While a place loads, the game takes no digs and shows the picture as it grows."""
    return [f for f in frames if not f["loading"]]


def busy(r, wanted, column):
    """Mean time in a frame that the GPU (1) or all threads together (8) ran for this program, from the counters of Windows."""
    total, frames = 0.0, 0
    samples = r["outside"]["samples"]
    for name, (a, b) in r["legs"].items():
        if not wanted(name) or b is None:
            continue
        x, y = between(samples, a, column), between(samples, b, column)
        if x is not None and y is not None:
            total += (y - x) / 1e4
            frames += sum(1 for f in r["frames"] if f["leg"] == name)
    return total / frames if frames else float("nan")


def middle(runs, f):
    """Median over the runs."""
    values = [v for v in (f(r) for r in runs) if v is not None and v == v]
    return statistics.median(values) if values else float("nan")


def n(x, digits=2):
    return "-" if x != x else f"{x:.{digits}f}"


def summarize(out):
    with open(os.path.join(out, "machine.json"), encoding="utf8") as f:
        about = json.load(f)
    lines = list(about["machine"]) + [f"{about['when']}, {about['runs']} runs of each version"]
    say = lines.append
    labels = list(about["versions"])
    data = {k: {p: [read(os.path.join(out, f"{k}-{i}-{p}.csv")) for i in range(1, about["runs"] + 1)] for p in PARTS} for k in labels}
    sizes = {tuple(r["size"]) for k in labels for p in data[k].values() for r in p}
    if len(sizes) != 1:
        raise SystemExit(f"The runs have different sizes: {sizes}")
    first = data[labels[0]]["route"][0]
    say(f"{first['adapter'][0]}, picture {' x '.join(first['size'])}, Fifo")
    for k in labels:
        every = [r for p in data[k].values() for r in p]
        say(f"{k}: load of other programs, CPU {n(100 * middle(every, lambda r: r['outside']['others_cpu']), 1)} %, "
            f"GPU {n(100 * middle(every, others_gpu), 1)} %")

    say("")
    say("START, ms after the process was made; median (least to most)")
    say(f"{'':34}" + "".join(f"{k + ' ' + p:>28}" for k in labels for p in ("new", "saved", "cold")))
    for m in ("main", "world", "window", "game", "first picture", "whole picture"):
        cells = []
        for k in labels:
            for p in PARTS:
                v = [(r["moments"][m] - r["outside"]["start"]) / 1e6 for r in data[k][p]]
                cells.append(f"{n(statistics.median(v), 0)} ({n(min(v), 0)} to {n(max(v), 0)})")
        say(f"{m:34}" + "".join(f"{c:>28}" for c in cells))
    say("new: a new world. saved: the world with the digs of the route. cold: the same, and the driver has no compiled shaders")

    say("")
    say("FULL FRAMES, ms from one turn of the loop to the next; median of the runs, the worst of all runs")
    head = ("p50", "p95", "p99", "worst", ">16.7", ">33", "CPU50", "CPU95", "CPU99", "CPUmax", "threads", "GPUmean", "pic50", "pic95", "pic99")
    say(f"{'':36}{'':8}{'frames':>7}" + "".join(f"{h:>8}" for h in head))
    for title, wanted in GROUPS:
        for k in labels:
            runs = data[k]["route"]
            pick = lambda r: [f for f in quiet(r["frames"]) if wanted(f["leg"])]
            cells = [middle(runs, lambda r: at([f["full_us"] for f in pick(r)], q) / 1e3) for q in (50, 95, 99)]
            cells.append(max(f["full_us"] for r in runs for f in pick(r)) / 1e3)
            late = [middle(runs, lambda r: sum(f["full_us"] > ms * 1e3 for f in pick(r))) for ms in (BUDGET_MS, 2 * BUDGET_MS)]
            work = [middle(runs, lambda r: at([cpu(f) for f in pick(r)], q) / 1e3) for q in (50, 95, 99)]
            work.append(max(cpu(f) for r in runs for f in pick(r)) / 1e3)
            gpu = [middle(runs, lambda r: busy(r, wanted, 8)), middle(runs, lambda r: busy(r, wanted, 1))] + [middle(runs, lambda r: at([f["gpu_draw_us"] for f in pick(r)], q) / 1e3) for q in (50, 95, 99)]
            say(f"{title if k == labels[0] else '':36}{k:8}{len(pick(runs[0])):7}" + "".join(f"{n(c):>8}" for c in cells)
                + "".join(f"{n(c, 0):>8}" for c in late) + "".join(f"{n(c):>8}" for c in work + gpu))

    say("")
    say("WHILE A PLACE LOADS, full frames in ms, all runs")
    for k in labels:
        load = [f["full_us"] / 1e3 for r in data[k]["route"] for f in r["frames"] if f["loading"]]
        say(f"{k:8}{len(load):6} frames, p50 {n(at(load, 50))}, p95 {n(at(load, 95))}, p99 {n(at(load, 99))}, worst {n(max(load))}")

    say("")
    say("PLACES, ms from the jump to the whole picture")
    for title, wanted in (("first visit", lambda x: x.startswith("route-1")), ("second visit", lambda x: x.startswith("route-2")), ("back at the channel", lambda x: x == "return"), ("at the channel, first time", lambda x: x == "pit")):
        for k in labels:
            v = [ms for r in data[k]["route"] for name, ms in r["arrivals"].items() if wanted(name)]
            say(f"{title if k == labels[0] else '':28}{k:8} p50 {n(at(v, 50), 0):>6}  worst {n(max(v), 0):>6}  of {len(v)}")
    for k in labels:
        v = [r["arrivals"]["reopened-pit"] for r in data[k]["again"]]
        say(f"{'after opening again' if k == labels[0] else '':28}{k:8} p50 {n(at(v, 50), 0):>6}  worst {n(max(v), 0):>6}  of {len(v)}")

    say("")
    say("DEEDS, ms from the order, all runs. call: saved, contacts and new ground are handed over. ready: picture and sea have no work left.")
    say("shown: the picture is given to the screen. GPU: seen to be done, up to a frame later than it was")
    say(f"{'':20}{'':8}{'count':>6}" + "".join(f"{x:>10}" for x in ("call50", "call95", "ready50", "ready95", "shown50", "shown95", "shownmax", "GPU50", "GPU95", "GPUmax", "frames50")))
    kinds = []
    for k in labels:
        for r in data[k]["route"]:
            for d in r["deeds"]:
                if d["kind"] not in kinds:
                    kinds.append(d["kind"])
    for kind in kinds:
        for k in labels:
            v = [d for r in data[k]["route"] for d in r["deeds"] if d["kind"] == kind]
            if v:
                col = lambda c: [d[c] for d in v]
                say(f"{kind if k == labels[0] else '':20}{k:8}{len(v):6}" + "".join(f"{n(x):>10}" for x in (
                    at(col("call"), 50), at(col("call"), 95), at(col("ready"), 50), at(col("ready"), 95), at(col("shown"), 50), at(col("shown"), 95), max(col("shown")),
                    at(col("done"), 50), at(col("done"), 95), max(col("done")), at(col("frames"), 50))))

    say("")
    say("CHANNEL, ms from the order until the game has no sea left to follow, so that the water of the pool knows all of it")
    for k in labels:
        v = [sea_done(r) for r in data[k]["route"]]
        say(f"{k:8} p50 {n(at(v, 50))}, least {n(min(v))}, most {n(max(v))}")

    say("")
    say("PICTURE WITHOUT A PAUSE, ms on the GPU for each of 200, same view")
    for leg in first["pictures"]:
        say(f"{leg:28}" + "".join(f"{k} {n(middle(data[k]['route'], lambda r: r['pictures'].get(leg, float('nan'))), 3):>8}   " for k in labels))

    say("")
    say("MEMORY, MB; median (least to most)")
    for title, f in (("RAM, peak working set", lambda r: max(s[6] for s in r["outside"]["samples"])), ("RAM, peak commit", lambda r: max(s[7] for s in r["outside"]["samples"])),
                     ("VRAM, peak dedicated", lambda r: max(s[3] for s in r["outside"]["samples"]))):
        for p, part in (("route", "whole route"), ("again", "opened again")):
            cells = []
            for k in labels:
                v = [f(r) / 2**20 for r in data[k][p]]
                cells.append(f"{k} {n(statistics.median(v), 0)} ({n(min(v), 0)} to {n(max(v), 0)})")
            say(f"{title:24}{part:14}" + "   ".join(f"{c:>28}" for c in cells))
    for leg in ("before-walk", "return-walk"):
        say(f"at the end of {leg:24}" + "   ".join(
            f"{k} RAM {n(middle(data[k]['route'], lambda r: between(r['outside']['samples'], r['legs'][leg][1], 4)) / 2**20, 0)} VRAM {n(middle(data[k]['route'], lambda r: between(r['outside']['samples'], r['legs'][leg][1], 3)) / 2**20, 0)}, "
            f"{n(middle(data[k]['route'], lambda r: r['ends'][leg][2]), 0)} cubes" for k in labels))

    say("")
    say("THE SAME WORLD: digs, samples with sea and drops")
    for k in labels:
        for p in ("route", "again"):
            for leg in ("before", "return", "reopened-pit"):
                v = {(r["ends"][leg][0], r["ends"][leg][1], r["drops"].get(leg)) for r in data[k][p] if leg in r["ends"]}
                if v:
                    say(f"{k:8}{leg:14}" + "; ".join(f"{a} digs, {b} samples, {c if c is not None else 'no'} drops" for a, b, c in sorted(v, key=str)))
    return "\n".join(lines) + "\n"


def sea_done(r):
    """The end of the last frame after the channel in which Game.step followed the sea, or of the order itself if there is none."""
    call = next(d["call"] for d in r["deeds"] if d["kind"] == "channel")
    frames = [f for f in r["frames"] if f["leg"] == "channel"]
    order = next(i for i, f in enumerate(frames) if f["step_us"] >= call * 1e3)
    busy = [i for i in range(order, min(order + 60, len(frames))) if frames[i]["sea_us"] > 50]
    return sum(f["full_us"] for f in frames[order:busy[-1] + 1]) / 1e3 if busy else call


def others_gpu(r):
    """Share of the time that the GPU ran for other programs. One that ends takes its time out of the counters."""
    s = r["outside"]["samples"]
    return sum(max(b[2] - a[2], 0) for a, b in zip(s, s[1:])) * 100 / (s[-1][0] - s[0][0])


def main(args):
    if len(args) >= 2 and args[0] == "report":
        text = summarize(args[1])
        sys.stdout.reconfigure(encoding="utf8")
        print(text, end="")
        return 0
    if len(args) >= 3 and args[0] == "run":
        runs = int(args[args.index("--runs") + 1]) if "--runs" in args else 5
        versions = [a.split("=", 1) for a in args[2:] if "=" in a]
        if versions:
            run(args[1], versions, runs)
            return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
