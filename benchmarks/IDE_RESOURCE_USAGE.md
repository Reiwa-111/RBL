# last verified: v0.8.2 | 2026.12.29 | IDE RESOURCE AUDIT

# RBL Studio — memory and CPU budget

The primary desktop IDE is the native C++20/wxWidgets 3.2/Scintilla application
in `rbl-ide/wx-ui/` with the separate Rust `rbl-studio-worker`. The acceptance
target is a **512 MiB sampled process-tree ceiling** (Working Set on Windows,
RSS on Linux) for normal editing workloads including the worker, compiler
children and 32 open tabs. This is an engineering budget, not an operating-system
hard quota: graphics drivers, platform windowing code and external processes are
not fully controlled by the application. The measurement harnesses fail when a
sampled peak exceeds the configured budget.

The current editor and background work are bounded as follows:

| Resource | Bound |
|---|---:|
| Source/saved file bytes | 16 MiB per document |
| Aggregate open-document text | 64 MiB UTF-8 editor text |
| Open tabs | 32 |
| Project tree | 1,500 entries per directory, 50,000 nodes globally |
| Find in Files | 100,000 entries, 128 MiB total scanned data, 2 MiB per file, 10,000 results, depth 32 |
| Output buffer | 1 MiB per panel |
| Background process output queue | 256 bounded messages |

Large RBL files are styled and folded in bounded chunks (2,048 lines per UI
timer slice; folding is disabled above 50,000 logical lines). Find in Files runs
on a background thread and checks cancellation while streaming output.

## Current wx resource acceptance

The wx resource harness is `benchmarks/wx_resource_acceptance.py`. It creates
31 text documents of exactly 2 MiB each (62 MiB) plus one small RBL task
document, opens all 32 in the real GUI, verifies each Scintilla document length
against the original or EOL-normalized fixture size and checks the aggregate
64 MiB bound, performs Scintilla append/undo/redo operations, dispatches Check,
Build, Run and Tests, samples the full process tree once per second, then closes
the documents and records a post-close footprint. It records GUI and
process-tree Working Set/private bytes, process count, handles, GDI/USER
objects, task state and UI responsiveness. The current acceptance limits are
512 MiB sampled process-tree Working Set, 512 MiB sampled process-tree private
bytes and 500 ms maximum UI ping. The ping timeout is deliberately longer than
the acceptance threshold, so a timed-out window message cannot be recorded as a
deceptively healthy sub-threshold sample.

The harness was strengthened on 2026-11-10 to verify that all 32 Scintilla
document controls actually opened, that append/undo/redo changed and restored
the expected document lengths, and that Close All Tabs leaves exactly one empty
new document. It also requires Check, Build, Run and Tests all completed
successfully. A still-running task, a non-zero task exit or missing task
coverage now fails acceptance.

For 0.8.2, 60/120/300-second resource smoke runs passed with 32 documents and
all four task types, and the user confirms that the two-hour (7,200-second)
Windows resource soak completed successfully. That long run is marked PASS by
user confirmation; raw CSV/verdict and final GUI/worker hashes have not yet been
independently re-audited in this workspace. A pristine-VM run is not recorded.

Run the current harness on Windows:

```powershell
python benchmarks/wx_resource_acceptance.py --duration 300 --interval 1.0
```

Use `--duration 7200 --interval 1 --cycle-interval 60 --max-ui-ping-ms 500` for
the long acceptance run.

## Interpretation

- Working set / RSS is resident process memory, not the total memory reserved
  by the process or the amount of system RAM in use.
- Private bytes and Linux `VmData` are not directly interchangeable.
- Peaks are sampled, so very short spikes between samples may be missed.
- The 512 MiB target is supported by explicit document, tab, tree, search and
  output limits plus the sampled idle, single-large-file and 32-tab measurements
  below. It is not a hard allocator quota enforced by the operating system.
- A running compiler task retains an in-memory source snapshot for unsaved
  documents. Memory while a task is active, including child-process memory, is
  included in process-tree samples; short task dispatch is not a substitute for
  a sustained compiler-load measurement.
- Active editing, huge paste operations, large project search and continuous
  compiler workloads should be benchmarked separately when setting formal
  latency or CPU targets.

## Separate wxWidgets frontend observations — 2026-11-10

These measurements apply to `rbl-ide/wx-ui/` (wxWidgets 3.2 + Scintilla + the
Rust worker). They were captured
before the 2026-11-10 EOL and search-close follow-up patches; the retained
measurement record does not contain the exact executable hash. Do not attribute
them to the current rebuilt executable without repeating the workload.

| Workload | GUI Working Set / Private Bytes | Worker Working Set / Private Bytes | Process-set observation |
|---|---:|---:|---:|
| 32 tabs × 2 MiB (64 MiB source total) | ~175 / ~150 MB | ~10 / ~3 MB | ~185 MB WS / ~153 MB private |
| Same session after Close All Tabs | ~37 / ~11 MB | ~10 / ~3 MB | ~47.5 MB WS |
| One exact 16 MiB document | ~69 / ~44 MB | ~10 / ~3 MB | ~79 MB WS / ~47 MB private |
| ~20 MiB console output, after task completion | Not retained separately | Not retained separately | ~78 MB WS / ~46 MB private |

The 32-tab session remained responsive, and GUI memory fell substantially after
closing all documents. The exact 16 MiB file was visibly opened in Scintilla.
The output stress task completed with exit code 0 and the GUI remained
responsive. These are individual observed samples, not continuous peak traces;
the earlier runs did not retain a reliable CPU time series or a compiler-child
process-tree sample. No long-duration leak profile was accepted. The 512 MiB
whole-application target therefore remains unproven for sustained editing,
active compiler/tests and long-running searches.

The final Windows wx build after the 2026-11-10 EOL, search-close, Save
revalidation and worker stream-reader changes is identified by GUI SHA-256
`3A28F6BCA56317D5E7B391C1803328B8B7375000A9A7724ED02C7C86AB7D8C02` and worker
SHA-256
`3A8921D8503AB9AF53A88D732BD1FC830A084DF3890AF9DDEFEB6F299361405C`.
Those hashes identify the final build, not the earlier resource samples.

## wxWidgets frontend sustained resource sample — 2026-11-10

Ran `python benchmarks/wx_resource_acceptance.py --duration 180 --interval 1.0`
against the current wx executable above. The measured session lasted 200.4 s
with 195 process-tree samples. It opened 32 documents (31 × 2 MiB text files
plus one RBL task file; 64 MiB total), performed eight Scintilla append/undo/redo
cycles, started the IDE test task, then closed all tabs and sampled the reduced
footprint for a further 20 s. The sampler included the GUI, worker and all
observed descendants.

| Metric | Result |
|---|---:|
| GUI working-set mean / peak | 176.7 / 192.1 MiB |
| GUI private-bytes mean / peak | 154.3 / 170.1 MiB |
| Process-tree working-set mean / peak | 200.4 / 260.0 MiB |
| Process-tree private-bytes mean / peak | 160.4 / 191.3 MiB |
| Maximum observed process count | 7 |
| Process-tree CPU-time delta over sample | ~5.6 s |
| Final process-tree working set after Close All Tabs | 60.0 MiB |
| Final process-tree private bytes after Close All Tabs | 16.7 MiB |

The sampled peak stayed below 512 MiB for both working set and private bytes.
The GUI alone fell to 37.4 MiB working set / 11.3 MiB private bytes after the
documents were closed. The retained CSV is
`build/wx-ui-win/resource-acceptance/wx-resource-acceptance.csv` (build output,
not a tracked artifact). This is meaningful sustained multi-document and
edit-history evidence for this executable, but it is not a worst-case upper
bound: it does not include long-running Find in Files, large diagnostic result
sets, or a sustained compiler child process that continuously allocates memory.

## wxWidgets frontend extended acceptance — 2026-11-10

After the follow-up fixes, the Windows wx executable was rebuilt and measured
with `python benchmarks/wx_resource_acceptance.py --duration 300 --interval 1.0`.
The run lasted 319.5 s and retained 313 process-tree samples. It opened 32
documents (64 MiB total), exercised Scintilla append/undo/redo, dispatched the
actual Run Tests command (status changed from Ready to Starting tests), closed
all tabs and continued sampling the reduced footprint. The command ID was
verified against `ID_Tests` and the worker task mapping to `tests/run_tests.py`.

| Metric | Result |
|---|---:|
| GUI working-set mean / peak | 176.8 / 192.2 MiB |
| GUI private-bytes mean / peak | 154.7 / 169.9 MiB |
| Process-tree working-set mean / peak | 201.1 / 257.2 MiB |
| Process-tree private-bytes mean / peak | 165.8 / 191.1 MiB |
| Maximum observed process count | 7 |
| Process-tree CPU-time delta | 2.14 s |
| Final process-tree working set after Close All Tabs | 57.6 MiB |
| Final process-tree private bytes after Close All Tabs | 17.7 MiB |

The sampled process-tree peak remained below 512 MiB. The test task's descendant
processes were present in the process tree, but only during a short portion of
the five-minute run; this is not a five-minute continuous compiler stress test.
The retained CSV is `build/wx-ui-win/resource-acceptance/wx-resource-acceptance.csv`.
This run used GUI SHA-256
`3735FC7C08608E464DD0313C586BE82E7C39F0625AA6826A66C1E2E61F501AE2` and worker
SHA-256 `3A8921D8503AB9AF53A88D732BD1FC830A084DF3890AF9DDEFEB6F299361405C`.

A separate project-tree stress run created 34 directories with 1,500 files each,
expanded them through the real wx tree control, and reached exactly 50,000 tree
nodes without exceeding the global cap. The process-tree peak during expansion
was 276.3 MiB RSS / 224.7 MiB USS. A separate 1,501-entry single-directory test
confirmed the 1,500-entry cap plus its truncation marker (1,502 total tree nodes).

Follow-up directory-heavy stress used 35 parent directories with 1,500 child
directories each. Each child directory contributes both a visible node and a
lazy `...` placeholder. After correcting the global node accounting to charge
two nodes per directory and reserve the truncation marker, the real tree reached
49,999 nodes (the remaining single slot cannot fit another directory/placeholder
pair) and did not exceed the 50,000-node cap. Peak process-tree RSS was 88.5 MiB.

Find in Files was separately stressed with 12,000 candidate hits. The UI applied
the 10,000-result cap and populated the result list in 50-row timer batches. The
latest isolated rerun completed in 3.72 s, with 76.9 MiB process-tree RSS / 29.2
MiB USS peak and 92.0 ms maximum measured `WM_NULL` UI response. An earlier
unloaded run measured 6.16 s / 76.4 MiB RSS / 28.7 MiB USS / 264.7 ms. A combined
GUI acceptance batch under concurrent test load briefly exceeded the test's
1-second responsiveness timeout; the isolated rerun passed. A previous 200-row
batching trial exceeded 500 ms on a slower sample; the final 50-row batch is the
configuration measured here.

The current wx frontend also passed GUI cancellation tests: Stop disables stdin,
Send and EOF immediately; two consecutive infinite-loop Runs were each cancelled
with exit code 130 while the same worker process remained alive. A separate GUI
test queued a line and immediate EOF; the child persisted the line before
observing EOF and exited through the expected EOF path.

## Current rebuilt wx frontend sample — 2026-11-10

After the project-tree accounting, batched search-result insertion, Stop input
gating and worker shutdown-drain fixes, the current Windows binaries were sampled
with `python benchmarks/wx_resource_acceptance.py --duration 180 --interval 1.0`.
The run lasted 200.5 s and retained 196 samples. It opened 32 documents / 64 MiB,
exercised edit/undo/redo, dispatched the actual Tests command (status changed
from `Ready` to `Starting tests`) and closed all tabs.

| Metric | Mean | Peak | Final sample |
|---|---:|---:|---:|
| GUI working set | 176.4 MiB | 191.9 MiB | 34.8 MiB |
| GUI private bytes | 154.4 MiB | 170.1 MiB | 10.5 MiB |
| Process-tree working set | 200.3 MiB | 254.1 MiB | 57.3 MiB |
| Process-tree private bytes | 160.4 MiB | 191.0 MiB | 15.9 MiB |

Maximum process count was 7. The sample remained below 512 MiB. The process-tree
CPU-time delta was only 1.09 s; the Tests task dispatch was confirmed, but this
sample is not evidence of a sustained compiler stress workload. The CSV is
`build/wx-ui-win/resource-acceptance/wx-resource-acceptance.csv`.

Current measured binary hashes: GUI
`F84AEE828DD9E9F5A782C46623BF6B32E21FDBF06CA9D88FE763DA6F7E5665CB`, worker
`05B144E3AF0FE31D2D7E9696DED305F0AA9E1B7443D6BA642F84EDDE504790AE`.

## Sustained acceptance rerun — 2026-11-10

The same current binaries completed a 300 s requested run (`--duration 300
--interval 1.0`) in 319.9 s with 313 samples. The workload again opened 31 × 2 MiB
text documents plus the task document (32 tabs / 64 MiB), exercised editor
append/undo/redo, dispatched the actual IDE Tests command, then closed all tabs
and measured the post-close process tree. The test-task status was observed
transitioning from `Ready` to `Starting tests`; this sample does not claim a long
compiler stress phase.

| Metric | Mean | Peak | Final post-close |
|---|---:|---:|---:|
| GUI working set | 182.1 MiB | 191.9 MiB | 35.1 MiB |
| GUI private bytes | 160.0 MiB | 170.0 MiB | 10.6 MiB |
| Process-tree working set | 205.5 MiB | 263.0 MiB | 57.9 MiB |
| Process-tree private bytes | 165.8 MiB | 192.4 MiB | 16.2 MiB |

Maximum process count was 7. Process-tree CPU time increased by 1.69 s across
the sampling interval. The measured workload remained below 512 MiB. The raw
CSV was retained at `build/wx-ui-win/resource-acceptance/wx-resource-acceptance.csv`.

These observations support the 512 MiB target for the measured workloads; they
do not establish a hard allocator quota or a worst-case bound. Multi-hour leak
testing, continuous compiler/search stress, very large diagnostic lists and DPI
scaling remain outside this evidence.
