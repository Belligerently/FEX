# SPDX-License-Identifier: MPL-2.0

"""Compare two Linux FEX installations with the same x86-64 workloads."""

import argparse
import os
from pathlib import Path
from select import POLLIN, poll
from statistics import median
import subprocess
import tempfile
from time import perf_counter


def run(executable, env, arguments):
    # FEXServer may inherit these descriptors and outlive FEX. A pipe would
    # make subprocess.run wait for the daemon to close it after the guest exits.
    with tempfile.TemporaryFile() as output:
        start = perf_counter()
        with subprocess.Popen(
            [executable, *arguments], env=env, stdout=output, stderr=subprocess.STDOUT,
        ) as process:
            # A blocking pidfd poll preserves short-run timing precision while
            # still bounding a failed workload.
            with os.fdopen(os.pidfd_open(process.pid), "rb", buffering=0) as pidfd:
                watcher = poll()
                watcher.register(pidfd.fileno(), POLLIN)
                if not watcher.poll(60_000):
                    process.kill()
                    raise subprocess.TimeoutExpired(process.args, 60)
            status = process.wait()
            elapsed = 1000 * (perf_counter() - start)
        output.seek(0)
        stdout = output.read().decode(errors="replace")
        if status:
            raise RuntimeError(
                f"{executable} exited with status {status}\n{stdout}"
            )
        return elapsed, stdout


def compare(binaries, workloads, samples, rootfs):
    with tempfile.TemporaryDirectory(prefix="fex-compare-") as directory:
        envs = []
        for index in range(len(binaries)):
            runtime_dir = Path(directory) / str(index)
            runtime_dir.mkdir(mode=0o700)
            envs.append(dict(
                os.environ,
                FEX_ROOTFS=str(rootfs),
                XDG_RUNTIME_DIR=str(runtime_dir),
                XDG_CONFIG_HOME=str(runtime_dir),
                XDG_CACHE_HOME=str(runtime_dir),
                XDG_DATA_HOME=str(runtime_dir),
            ))

        for name, arguments, expected in workloads:
            times = [[], []]
            for sample in range(samples + 1):
                # Reverse the run order every round and discard the warmup pair.
                for index in (0, 1) if sample % 2 == 0 else (1, 0):
                    elapsed, stdout = run(binaries[index], envs[index], arguments)
                    if expected and expected not in stdout.splitlines():
                        raise RuntimeError(f"{name} failed validation: {stdout}")
                    if sample:
                        times[index].append(elapsed)
            stock, candidate = map(median, times)
            change = 100 * (candidate / stock - 1)
            print(f"{name}: stock {stock:.2f} ms, candidate {candidate:.2f} ms ({change:+.1f}%)", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "rootfs", "hematite", "hello", "compute"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--samples", type=int, default=11)
    args = parser.parse_args()
    if args.samples < 3:
        parser.error("--samples must be at least 3")

    rootfs = args.rootfs.resolve()
    workloads = [
        ("Guest startup", [rootfs / "bin/true"], None),
        ("Hematite hello.exe", [args.hematite.resolve(), "run", args.hello.resolve()], "all checks passed"),
        ("Guest integer and memory workload", [args.compute.resolve()], "42950170315783340"),
        ("Guest fork and exec", [rootfs / "bin/bash", "-c", 'for i in {1..10}; do /bin/true || exit; done'], None),
    ]
    compare([args.stock.resolve(), args.candidate.resolve()], workloads, args.samples, rootfs)


if __name__ == "__main__":
    main()
