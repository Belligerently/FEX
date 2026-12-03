# Building and measuring the FEX fork

The Linux build supports these independent performance options:

- `BUILD_FEX_RUNTIME_ONLY=ON` omits the graphical configuration tool, GDB reader, RootFS fetcher, interactive shell, process lookup tool, and standalone code size validator. Set up an x86-64 RootFS before running this build. The launcher, server, configuration query tool, Linux emulation, and offline compiler still build.
- `ENABLE_RUST_WILDCARD=ON` uses a native Rust implementation for configuration wildcard matching. It has no crate dependencies. The normal build uses the iterative C++ implementation.
- `ENABLE_RUST_ELF_PROBE=ON` uses a native Rust implementation to identify executable headers. Both implementations share the same Linux file reads and require no Rust runtime or crate dependencies.
- `ENABLE_PGO_GENERATE=ON` instruments the native Linux build. Train it on representative applications, merge the raw profiles with the matching version of `llvm-profdata`, and configure a second build with `FEX_PGO_PROFILE=/absolute/path/to/fex.profdata`. This optimizes the host executable code. FEX still generates guest ARM64 machine code at runtime.

The [ARM64 performance workflow](../.github/workflows/hematite-performance.yml) builds stock and modified FEX with the same Clang version on a single 4 KiB-page ARM64 runner. It trains the candidate, verifies Hematite's fixture at its preferred and relocated addresses, then reports median times from alternating runs of both builds. The timer stops at guest exit even if FEXServer still holds a log descriptor. The timing workloads also cover process startup, integer and memory operations, and guest process creation. Use title-specific workloads before drawing conclusions about game performance.

To compare two existing builds, run:

```sh
python3 Scripts/compare-runtime.py /path/to/stock/FEX /path/to/candidate/FEX \
  /path/to/x86-rootfs /path/to/hematite /path/to/hello.exe /path/to/compute
```

Build `compute` from `unittests/HematitePerformance/compute.c` using an x86-64 Linux C compiler.
