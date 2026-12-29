# last verified: v0.8.2 | 2026.12.12 | FINAL FIVE-WAY BENCHMARK

## RBL 0.8.2 performance benchmark results

This report records the current RBL 0.8.2 five-implementation benchmark. It is a workload-specific measurement, not a permanent ranking of programming languages. Re-run it when hardware, compiler versions, runtime sources or benchmark code change. The methodology is documented in [`README_5WAY.md`](README_5WAY.md); RBL-only measurements use a separate script.

## Five-implementation runtime benchmark

**Measurement scope:** RBL 0.8.2 with Runtime ABI 1.2.0 startup checks, the current SysV stack-alignment implementation and the fast integer-loop optimizations: shared noreturn overflow traps, leaf-direct fast-call arguments, direct conditional jumps for fast comparisons, rotated fast loops with `break`/`continue` support, multi-statement fast functions, and leaf inlining of eligible single-return calls. Two warmups and ten measured executions per implementation/workload; runner and child processes restricted to CPU 11. Values are medians.

| Workload | RBL 0.8.0 (previous run) | RBL 0.8.2 | C `-O2` | C++ `-O2` | CPython | Handwritten ASM |
|---|---:|---:|---:|---:|---:|---:|
| `sum` | 47.885 ms | **28.399 ms** | 26.362 ms | 25.687 ms | 5,427.849 ms | 26.233 ms |
| `calls` | 21.303 ms | **9.294 ms** | 14.873 ms | 15.083 ms | 743.965 ms | 15.015 ms |
| `branches` | 103.205 ms | **75.238 ms** | 47.090 ms | 47.161 ms | 5,728.855 ms | 51.068 ms |

The `RBL 0.8.0` column is the previously recorded run (last verified v0.8.0, 2026.11.09, same pinned-CPU-11 method, different host state). All other columns are the current run; do not compute ratios across columns from different runs — the previous run's own ratios are listed in the next table.

### Ratios from these medians

| Workload | Python / RBL | RBL / C | RBL / C++ | RBL / ASM | Python / RBL 0.8.0 (prev.) | RBL 0.8.0 / ASM (prev.) |
|---|---:|---:|---:|---:|---:|---:|
| `sum` | 191.130× | 1.077× | 1.106× | 1.083× | 135.398× | 1.957× |
| `calls` | 80.050× | 0.625× | 0.616× | 0.619× | 40.008× | 1.575× |
| `branches` | 76.140× | 1.598× | 1.595× | 1.473× | 65.621× | 1.932× |

For the native/ASM columns, a ratio above 1 means RBL took that many times as long. For `Python / RBL`, a ratio above 1 means CPython took that many times as long.

### Environment and caveats

- Host: WSL2, Ubuntu 24.04, Linux 6.6.87.2, x86-64; AMD Ryzen 5 5600 (6 cores / 12 threads).
- Python 3.12.3; GCC/G++ 13.3.0; GNU binutils 2.42.
- Two warmups and ten timed repetitions; the benchmark process and its children were pinned to CPU 11.
- The host was not globally isolated; treat this as a controlled WSL measurement rather than an idle-machine reference.
- RBL build phase: **187.933 ms total for the three RBL benchmark programs**, reported separately.
- The timer includes complete child-process startup. All programs returned success and validate their computed result through exit status.

The complete terminal output of this run is reproduced verbatim in the appendix below.

## Workloads

| Workload | Iterations | Operation |
|---|---:|---|
| `sum` | 100,000,001 | Sum integers from 0 through 100,000,000 inclusive. |
| `calls` | 10,000,000 | Calls to a one-line integer `inc` function; C/C++ use `noinline`. |
| `branches` | 100,000,000 | Update an integer according to the condition `i < 50,000,000`. |

Each program validates its result through its exit status. C/C++ iteration counts are passed at runtime so GCC/G++ cannot delete the complete measured workload as a constant result.

## Interpretation and limitations

- In these three synthetic integer-loop workloads, RBL was approximately **76–191× faster than CPython**.
- Against the previously recorded **RBL 0.8.0** run (2026.11.09, same pinned method, different host state), RBL medians improved by **40.7% on `sum`** (47.885 → 28.399 ms), **56.4% on `calls`** (21.303 → 9.294 ms) and **27.1% on `branches`** (103.205 → 75.238 ms). Treat this as directional rather than an exact A/B measurement: host state and background load differed between runs, and the other implementations' absolute numbers moved as well.
- On `sum`, RBL is now within **1.08–1.11×** of optimized C/C++ and the specialized handwritten assembly.
- On `calls`, RBL measured **faster than C/C++ and handwritten ASM (0.62×)**. This row now primarily reflects a policy difference: RBL inlines eligible single-return functions whose arguments are leaves, while the C/C++ and ASM versions are written to perform a real call on every iteration.
- On `branches`, RBL remains **1.47–1.60× slower** than C/C++ and handwritten ASM. The remaining gap is the branchless/conditional-move transformation GCC `-O2` applies to this shape (see `README_5WAY.md`), plus RBL's remaining per-iteration overflow checks; direct conditional jumps removed the earlier boolean materialization, but no cmov-style if-conversion exists yet.
- These results do not generalize to every RBL program: the suite does not cover I/O-heavy, memory-intensive, string/container-heavy or application-sized workloads.
- C/C++ were built with `-O2`. The compiler can transform loops and replace conditional branches with conditional moves while preserving results. This compares optimized programs, not identical instruction sequences.
- Process startup is included in every measurement; RBL build time is reported separately. This matters especially for short programs.
- Handwritten assembly is specialized for these algorithms and uses Linux syscalls; the five-way suite runs on Linux/WSL, not as a native Windows benchmark.

## Reproduce

Run from the repository root on Linux/WSL:

```bash
python3 benchmarks/compare_all.py --cpu 11 --warmups 2 --reps 10
```

The benchmark reports medians and individual sample statistics. See [`README_5WAY.md`](README_5WAY.md) for the timing model, native workload safeguards and interpretation notes.

## Separate RBL-only benchmark

The RBL-only suite is invoked with:

```bash
python3 rbl.py bench
```

It measures build time, whole-process run time, startup-baseline-adjusted `net` time and executable size for RBL workloads. Its values are not interchangeable with the five-implementation comparison above.

## Appendix: complete command output

Command: `python3 benchmarks/compare_all.py --cpu 11`

```text
RBL Studio high-resolution five-way benchmark
Python: 3.12.3 | OS: Linux-6.6.87.2-microsoft-standard-WSL2-x86_64-with-glibc2.39
Warmups: 2 | Timed runs: 10 | CPU affinity: 11
Timer: Python perf_counter_ns around the complete process execution
RBL path: RBL -> direct x86-64 ASM -> as -> ld
Pure ASM path: hand-written x86-64 ASM -> as -> ld

RBL build phase: 187.933 ms total

== sum ==
  RBL      median=   28.399 ms  mean=   29.974 ms min=   27.427 ms  max=   43.702 ms  sd=    4.937 ms
           27.678 27.600 27.427 31.028 28.966 43.702 27.734 28.285 28.512 28.804 ms
  C        median=   26.362 ms  mean=   26.470 ms min=   25.742 ms  max=   27.923 ms  sd=    0.744 ms
           26.561 25.780 25.764 26.163 25.742 25.862 27.923 27.281 26.781 26.843 ms
  C++      median=   25.687 ms  mean=   25.776 ms min=   25.076 ms  max=   26.765 ms  sd=    0.623 ms
           25.282 25.123 26.765 25.187 25.808 26.466 26.085 26.403 25.076 25.565 ms
  Python   median= 5427.849 ms  mean= 5443.549 ms min= 5312.848 ms  max= 5646.535 ms  sd=  107.645 ms
           5508.648 5383.797 5646.535 5387.156 5496.604 5340.182 5343.414 5468.543 5547.763 5312.848 ms
  ASM      median=   26.233 ms  mean=   26.184 ms min=   25.873 ms  max=   26.643 ms  sd=    0.247 ms
           26.344 25.939 26.189 26.355 26.277 25.941 26.307 26.643 25.971 25.873 ms
  Speedup Python / RBL      :  191.131x
  Gap RBL / hand ASM       :    1.083x
  Speedup Python / hand ASM:  206.905x

== calls ==
  RBL      median=    9.294 ms  mean=    9.323 ms min=    8.931 ms  max=    9.758 ms  sd=    0.272 ms
           8.931 9.102 9.345 9.243 9.056 9.508 9.615 9.534 9.758 9.142 ms
  C        median=   14.873 ms  mean=   14.996 ms min=   14.625 ms  max=   15.530 ms  sd=    0.353 ms
           15.460 15.530 15.173 14.698 14.741 14.988 15.339 14.625 14.759 14.643 ms
  C++      median=   15.083 ms  mean=   15.094 ms min=   14.502 ms  max=   15.751 ms  sd=    0.335 ms
           15.063 14.502 15.374 14.735 15.202 15.041 15.103 15.030 15.138 15.751 ms
  Python   median=  743.965 ms  mean=  738.867 ms min=  700.455 ms  max=  769.534 ms  sd=   24.134 ms
           700.455 727.490 722.376 704.736 740.688 760.317 769.534 757.541 758.291 747.242 ms
  ASM      median=   15.015 ms  mean=   14.861 ms min=   13.945 ms  max=   15.534 ms  sd=    0.628 ms
           14.058 15.331 15.493 15.441 15.534 15.297 14.432 14.347 14.732 13.945 ms
  Speedup Python / RBL      :   80.049x
  Gap RBL / hand ASM       :    0.619x
  Speedup Python / hand ASM:   49.550x

== branches ==
  RBL      median=   75.238 ms  mean=   75.551 ms min=   74.900 ms  max=   76.441 ms  sd=    0.603 ms
           75.027 75.221 76.109 75.254 74.900 75.136 75.057 76.441 76.012 76.356 ms
  C        median=   47.090 ms  mean=   47.415 ms min=   46.334 ms  max=   51.301 ms  sd=    1.435 ms
           47.747 46.849 51.301 47.330 46.334 46.961 47.344 47.219 46.417 46.649 ms
  C++      median=   47.161 ms  mean=   47.362 ms min=   46.235 ms  max=   49.491 ms  sd=    1.013 ms
           47.164 48.843 46.780 49.491 47.243 46.615 46.883 47.209 46.235 47.159 ms
  Python   median= 5728.855 ms  mean= 5748.330 ms min= 5503.227 ms  max= 6132.637 ms  sd=  180.866 ms
           5810.567 6132.637 5892.598 5733.926 5503.227 5695.565 5704.483 5774.336 5512.180 5723.784 ms
  ASM      median=   51.068 ms  mean=   51.008 ms min=   50.185 ms  max=   52.010 ms  sd=    0.545 ms
           51.337 50.440 50.587 51.453 51.109 51.028 52.010 50.185 51.259 50.678 ms
  Speedup Python / RBL      :   76.143x
  Gap RBL / hand ASM       :    1.473x
  Speedup Python / hand ASM:  112.181x

== Summary (median) ==
Workload          RBL      C -O2    C++ -O2       Python        ASM   RBL/ASM   Py/RBL
--------------------------------------------------------------------------------------------
sum          28.399ms   26.362ms   25.687ms   5427.849ms   26.233ms    1.083x  191.13x
calls         9.294ms   14.873ms   15.083ms    743.965ms   15.015ms    0.619x   80.05x
branches     75.238ms   47.090ms   47.161ms   5728.855ms   51.068ms    1.473x   76.14x

Note: these are workload-specific runtime measurements, not universal language rankings.
Process startup is included in all five measurements; compiler/build time is reported separately.
```
