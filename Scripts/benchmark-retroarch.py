# SPDX-License-Identifier: MPL-2.0
"""Benchmark RetroArch's UWP menu under Hematite and FEX on Linux."""

import argparse
import os
from pathlib import Path
import re
import signal
from statistics import median
import subprocess
import tempfile
import time


FRAMES = re.compile(r"hematite: (\d+) frames in ([\d.]+) s \(([\d.]+) fps\)")
SECONDS = 5


def cpu_seconds(pid):
    stat = Path(f"/proc/{pid}/stat").read_text()
    fields = stat[stat.rfind(")") + 2:].split()
    return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")


def stop(process):
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()


def run(fex, args, folder, name, *, duration=SECONDS, profiler=None):
    screenshot = folder / f"{name}.ppm"
    logfile = folder / f"{name}.log"
    environment = dict(
        os.environ,
        FEX_ROOTFS=str(args.rootfs),
        LIBGL_ALWAYS_SOFTWARE="1",
        GALLIUM_DRIVER="llvmpipe",
        LP_NUM_THREADS="2",
        vblank_mode="0",
        EGL_PLATFORM="x11",
        HEMATITE_SCREENSHOT=str(screenshot),
        HEMATITE_SCREENSHOT_MS=str(duration * 1000),
        XDG_RUNTIME_DIR=str(folder),
        XDG_CONFIG_HOME=str(folder / "config"),
        XDG_CACHE_HOME=str(folder / "cache"),
        XDG_DATA_HOME=str(folder / "data"),
    )
    environment.pop("WAYLAND_DISPLAY", None)
    command = [fex, args.hematite, "run", "--desktop", "--mute", args.package]
    watcher = None
    if profiler:
        environment["FEX_LIBRARYJITNAMING"] = "1"
    with logfile.open("wb") as output:
        start = time.monotonic()
        process = subprocess.Popen(command, env=environment, stdout=output,
                                   stderr=subprocess.STDOUT, start_new_session=True)
        try:
            if profiler:
                perf_data = args.logs / f"{name}.perf.data"
                watcher = subprocess.Popen(
                    [profiler, "record", "-q", "-F", "199", "-e", "cpu-clock:u",
                     "--call-graph", "fp", "-p", str(process.pid), "-o", perf_data],
                    start_new_session=True,
                )
            until = start + 90
            stats = None
            reported = None
            cpu = None
            trailing_log = ""
            with logfile.open(errors="replace") as log:
                while time.monotonic() < until:
                    if stats is None:
                        trailing_log = (trailing_log + log.read())[-16384:]
                        stats = FRAMES.search(trailing_log)
                        if stats:
                            reported = time.monotonic() - start
                            cpu = cpu_seconds(process.pid)
                    if stats and screenshot.is_file() and screenshot.stat().st_size > 1024:
                        pixels = screenshot.read_bytes()
                        if pixels.startswith(b"P6") and len(set(pixels[128:])) > 1:
                            args.logs.mkdir(parents=True, exist_ok=True)
                            (args.logs / f"{name}.log").write_bytes(logfile.read_bytes())
                            return reported - float(stats[2]), float(stats[3]), cpu
                    if process.poll() is not None:
                        break
                    time.sleep(0.01)
            raise RuntimeError(f"{name} did not render a RetroArch frame\n{logfile.read_text(errors='replace')[-10000:]}")
        finally:
            stop(process)
            if watcher:
                stop(watcher)
                if perf_data.is_file():
                    with (args.logs / f"{name}-profile.txt").open("w") as report:
                        subprocess.run(
                            [profiler, "report", "--stdio", "--no-children", "--call-graph", "none", "--percent-limit", "0.1",
                             "--sort", "dso,symbol", "-i", perf_data],
                            stdout=report, check=False,
                        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("stock", "candidate", "rootfs", "hematite", "package"):
        parser.add_argument(path, type=lambda value: Path(value).resolve())
    parser.add_argument("--samples", type=int, default=5)
    parser.add_argument("--logs", type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--perf", type=Path)
    args = parser.parse_args()
    args.logs.mkdir(parents=True, exist_ok=True)
    if args.samples < 1:
        parser.error("--samples must be positive")

    binaries = [args.stock, args.candidate]
    labels = ["stock", "candidate"]
    with tempfile.TemporaryDirectory(prefix="retro-fex-") as temp:
        directories = [Path(temp) / label for label in labels]
        for index, folder in enumerate(directories):
            folder.mkdir(mode=0o700)
            # Desktop RetroArch may exit on its first launch when it changes
            # its selected graphics driver. Give each identical state to warm.
            try:
                run(binaries[index], args, folder, f"{labels[index]}-warm", duration=2)
            except RuntimeError as error:
                print(error, flush=True)
                run(binaries[index], args, folder, f"{labels[index]}-warm-retry", duration=2)
        results = [[], []]
        for sample in range(args.samples):
            for index in (0, 1) if sample % 2 == 0 else (1, 0):
                name = f"{labels[index]}-{sample + 1}"
                result = run(binaries[index], args, directories[index], name)
                results[index].append(result)
                print(
                    f"{name}: first frame ~{result[0]:.3f} s, {result[1]:.0f} fps, "
                    f"{result[2]:.2f} CPU s", flush=True,
                )
        for label, result in zip(labels, results, strict=True):
            startup, fps, cpu = map(median, zip(*result, strict=True))
            print(f"{label} median: first frame ~{startup:.3f} s, {fps:.0f} fps, {cpu:.2f} CPU s", flush=True)
        if args.perf:
            for index, label in enumerate(labels):
                run(binaries[index], args, directories[index], f"{label}-profile", profiler=args.perf)
                report = args.logs / f"{label}-profile-profile.txt"
                if report.is_file():
                    print(f"\n{label} CPU samples:\n" + "\n".join(report.read_text().splitlines()[:45]))


if __name__ == "__main__":
    main()
