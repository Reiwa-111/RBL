# last verified: v0.8.2 | 2026.12.29 | EXAMPLES INDEX / CURRENT SOURCE TREE

# RBL 0.8.2 — example programs

This directory contains **60 RBL programs**: twenty beginner-course lessons, eight introductory/compatibility examples, one compiler-lookup demonstration, eight focused examples retained in `v081/` from the 0.8.1 line, and twenty-three larger utility, algorithmic, numerical, statistical, simulation, formatting and image-generation workloads. The count includes the f-string formatting example in the last group; it is not counted twice. The simulations and pixel calculations are performed by RBL. Python is required to run the repository CLI (`rbl.py`); the additional visualization dependencies are optional.

RBL 0.8.2 retains the bounded f-string format specifications, managed dynamic strings, Runtime ABI 1.2.0 and modular compiler with indexed lookups established in the 0.8.x line. The examples are ordinary single-source RBL programs; they do not import compiler modules or access private compiler data structures. The eight programs under `v081/` are retained examples from the earlier 0.8.1 line, not a separate current language version.

## 0.8.x focused examples

See the [eight new 0.8.x examples](v081/README.md) and the [ten-lesson tutorial course](../docs/eng/tutorials/README.md).

## Start here: Beginner Course

New to programming or RBL? Follow the [20-lesson Beginner Course](beginner/README.md). Choose the [Russian guide](beginner/README_RUS.md) or the [English guide](beginner/README_ENG.md). It introduces the language through small standalone programs before the larger examples below.

## Basic language examples

These compact programs cover the language surface, standard library, input and file I/O. `game_of_life.rbl` is a small dictionary/string/file-I/O stress example; the larger CSV-based simulation is `simulations/conway_life.rbl`.

| Program | What it demonstrates | Output / side effects |
|---|---|---|
| [`blocks_demo.rbl`](blocks_demo.rbl) | Functions, conditionals and inclusive range loops. | Branch result and loop values. |
| [`test.rbl`](test.rbl) | Variables, reassignment, functions, conditionals, loops and logging. | Short language smoke-test output. |
| [`input_demo.rbl`](input_demo.rbl) | Reading one line from standard input. | Greets the supplied name. |
| [`stdlib.rbl`](stdlib.rbl) | Global utility functions and basic file I/O. | Prints utility results; writes, reads and deletes `rbl_example.txt` in the current working directory. |
| [`stdlib_demo.rbl`](stdlib_demo.rbl) | Namespaced math, string, filesystem, time and random APIs. | Prints representative standard-library results. |
| [`game_of_life.rbl`](game_of_life.rbl) | A compact 48×24 Conway simulation using dictionaries, nested loops and strings. | ASCII snapshots every five generations; writes `build/life_report.txt` under the repository build directory. |
| [`mega_test.rbl`](mega_test.rbl) | Broad language smoke test: numeric types, functions, branching, ranges, Unicode and logging. | Sectioned console output. |
| [`mega_test_v07.rbl`](mega_test_v07.rbl) | RBL 0.7-era syntax and standard-library smoke test. | Console output covering core and namespaced APIs. |

## Strings and formatting

[`strings/fstring_formatting.rbl`](strings/fstring_formatting.rbl) demonstrates the current bounded f-string format grammar: alignment, custom and Unicode fill, width, float precision, and integer bases. It also covers the valid fill/alignment pairs `<<`, `>>` and `^^`.

## Small CLI utilities

[`utilities/unit_converter.rbl`](utilities/unit_converter.rbl) is an interactive terminal program that converts kilometres to miles, Celsius to Fahrenheit, or kilograms to pounds. It demonstrates input, numeric conversion, `switch`, typed floating-point calculations and formatted output. Run it with `python rbl.py run examples/utilities/unit_converter.rbl` and follow the prompts.

Enter a menu choice from 1 to 3 and a value that can be parsed as a number. Invalid numeric text is reported by the runtime conversion; the program handles an out-of-range numeric menu choice but does not implement a separate text-validation loop.

For a non-interactive demonstration, provide the menu choice and value on standard input:

```bash
printf '2\n100\n' | python3 rbl.py run examples/utilities/unit_converter.rbl
```

Expected result: `100.000 C = 212.000 F`.

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force build | Out-Null
Set-Content -Path build\unit-converter-input.txt -Value @('2', '100') -Encoding ascii
cmd /c "python rbl.py run examples\utilities\unit_converter.rbl < build\unit-converter-input.txt"
Remove-Item build\unit-converter-input.txt
```

## Compiler implementation example

[`compiler/lookup_demo.rbl`](compiler/lookup_demo.rbl) is a normal RBL program that repeatedly resolves local variables and function names and reuses string values. It is a small source-level workload for exploring the compiler lookup changes in 0.8.0. The variable, function and string-pool hash indexes are private implementation details; this example does not expose or benchmark their internal collision behavior. See the [compiler example notes](compiler/README.md) for expected output and implementation context.

## Run an example

Run commands from the repository root. The CLI compiles and executes the selected source file:

```bash
python3 rbl.py check examples/simulations/double_pendulum.rbl
python3 rbl.py run examples/simulations/double_pendulum.rbl
```

To save a data stream, redirect standard output. The programs deliberately emit standard formats rather than custom diagnostic protocols:

```bash
mkdir -p build/examples
python3 rbl.py run examples/simulations/double_pendulum.rbl > build/examples/double_pendulum.csv
python3 rbl.py run examples/fractals/mandelbrot_256.rbl > build/examples/mandelbrot_256.pgm
```

On Windows PowerShell, text CSV output can be redirected with `>` in the usual way. For portable ASCII PGM files, use `cmd /c` for byte-preserving native redirection:

```powershell
New-Item -ItemType Directory -Force build\examples | Out-Null
cmd /c "python rbl.py run examples\fractals\mandelbrot_256.rbl > build\examples\mandelbrot_256.pgm"
```

The PGM examples use the plain-text `P2` variant of Netpbm. It is intentionally easy to inspect, parse and open in image tools that support PGM. CSV files include column headers and use decimal values with a dot separator.

## Visualize supported scientific examples

The RBL programs perform the calculations; the optional Python visualization pipeline runs a supported subset of scientific workloads and converts their PGM/CSV output into viewable images, plots and animations. It does not visualize all 60 example programs. From the repository root, install the visualization dependencies and run:

```bash
python -m pip install -r requirements-visualize.txt
python tools/visualize_examples.py
```

Generated images, plots and animations go to `build/visualizations/`. The captured PGM/CSV text emitted by RBL is also saved under `build/visualizations/data/` for further analysis:

| RBL program | Visual output |
|---|---|
| `mandelbrot_256.rbl` | `mandelbrot_256.png` |
| `mandelbrot_4k_tile.rbl` | A preview tile `mandelbrot_4k_tile_x0_y0.png`; the complete 3840×2160 image can be assembled from all 30 tiles (6×5). |
| `newton_fractal_512.rbl` | `newton_fractal_512.png`, with a different colour for each attracting root. |
| `white_noise_64.rbl` | `white_noise_64.png` |
| `conway_life.rbl` | `conway_life.gif` and `conway_life_final.png` |
| `double_pendulum.rbl` | `double_pendulum.gif` and `double_pendulum.png` (trajectory and angle plots). |
| `gravity_orbit_3d.rbl` | `gravity_orbit_3d.gif` (XY/XZ projections) and `gravity_orbit_3d.png` (3D trajectories). |

Run one visualization instead of the complete set with a target name:

```bash
python tools/visualize_examples.py life
python tools/visualize_examples.py pendulum
python tools/visualize_examples.py gravity
python tools/visualize_examples.py tile --x 640 --y 432
```

To render the complete 4K Mandelbrot image, run `python tools/visualize_examples.py tile --full`. The full render consists of 30 independent RBL tile runs (6 columns × 5 rows), assembled into a 3840×2160 PNG. To include it in the normal pipeline, pass `--full-4k`; the default `all` run renders only the top-left tile to keep the first run reasonably quick. Animation frame counts can be capped with `--max-frames 200` (the default), and the per-program timeout can be changed with `--timeout 300` (the default is 180 seconds).

The visualization dependencies are optional and are not needed to compile or run RBL programs directly.
The pipeline requires Python 3.10 or newer. Its optional dependencies are listed in `requirements-visualize.txt`.

## Simulations

| Program | What it demonstrates | Output |
|---|---|---|
| [`double_pendulum.rbl`](simulations/double_pendulum.rbl) | A two-link pendulum integrated with fourth-order Runge–Kutta (RK4). The derivative is computed once per RK4 stage and returned as a tuple. | CSV trajectory: step, time, angles, angular velocities and Cartesian bob coordinates. 3,001 samples over 60 simulated seconds. |
| [`gravity_orbit_3d.rbl`](simulations/gravity_orbit_3d.rbl) | Six mutually interacting bodies, pairwise Newtonian gravity, softened distances and velocity-Verlet integration. Pair forces are evaluated once and applied to both bodies. | CSV columns: step, simulation time in seconds, body, mass, position and velocity. One row per body per sampled step: 4,001 time samples and 24,006 data rows. Units are arbitrary and `G = 1`. |
| [`conway_life.rbl`](simulations/conway_life.rbl) | Conway's Game of Life on a finite 256×256 grid. The initial 256-cell population is seeded as 19 randomly grown connected clusters. Neighbour counts are computed over the active frontier using reusable dense arrays. | CSV rows `(generation,population,x,y)`, one row per living cell every two generations. An empty population is represented by a single row with blank coordinates. |

### Gravity model notes

The gravity example uses a small softening term in the squared distance to avoid singular acceleration at near-zero separation. Initial accelerations are evaluated before the first half-kick; this is required for the first Velocity-Verlet step to follow the same scheme as later steps. The star is allowed to move under the planets' gravity rather than being artificially fixed at the origin.

The simulation uses arbitrary units, not a calibrated model of the Solar System. Inclinations and phases are in radians. The chosen masses and initial orbital velocities are illustrative.

## Fractals

| Program | What it demonstrates | Output |
|---|---|---|
| [`mandelbrot_256.rbl`](fractals/mandelbrot_256.rbl) | Escape-time rendering of the Mandelbrot set with 128 maximum iterations. | PGM P2 image, 256×256 pixels. |
| [`mandelbrot_4k_tile.rbl`](fractals/mandelbrot_4k_tile.rbl) | Rendering a tile in a shared 3840×2160 coordinate space. It is suitable for splitting a large image into independent jobs. | PGM P2 tile, 640×432 pixels. Reads `x_offset` and `y_offset` as two separate integer lines from standard input. |
| [`newton_fractal_512.rbl`](fractals/newton_fractal_512.rbl) | Newton iteration for the complex polynomial `z³ − 1`. Each pixel is iterated once; the program returns the nearest root and iteration count together. | PGM P2 image, 512×512 pixels, with intensity encoding the attracting root and convergence speed. |

The 4K tile spans a 3840×2160 image. For a regular 6×5 tiling, use x offsets `0, 640, 1280, 1920, 2560, 3200` and y offsets `0, 432, 864, 1296, 1728`. Each offset pair is two lines in a text input file.

Linux example:

```bash
mkdir -p build/examples
printf '0\n0\n' | python3 rbl.py run examples/fractals/mandelbrot_4k_tile.rbl > build/examples/tile_0_0.pgm
```

Windows example (run from the repository root):

```powershell
New-Item -ItemType Directory -Force build\examples | Out-Null
Set-Content -Path build\examples\tile_offsets.txt -Value @('0', '0') -Encoding ascii
cmd /c "python rbl.py run examples\fractals\mandelbrot_4k_tile.rbl < build\examples\tile_offsets.txt > build\examples\tile_0_0.pgm"
```

## Generators

| Program | What it demonstrates | Output |
|---|---|---|
| [`white_noise_64.rbl`](generators/white_noise_64.rbl) | A grayscale white-noise image generated directly from RBL's pseudorandom integer function. | PGM P2 image, 64×64 pixels. |
| [`random_mosaic.rbl`](generators/random_mosaic.rbl) | Random axis-aligned rectangles drawn from a fixed character palette. | A 48×18 ASCII mosaic printed directly in the terminal; it does not read or write PNG files. |

The built-in pseudorandom generator is not cryptographically secure. Its sequences are not guaranteed to match between Linux and Windows, and the examples do not promise seeded, reproducible output.

## Algorithms

These examples calculate and print their results directly from RBL. They do not need the optional Python visualization pipeline.

| Program | What it demonstrates | Output |
|---|---|---|
| [`sorting_search.rbl`](algorithms/sorting_search.rbl) | Merge sort, heap sort, quicksort and binary search. | Sorted arrays, validation flags and search indices. |
| [`a_star_grid.rbl`](algorithms/a_star_grid.rbl) | A* search with Manhattan distance, a closed set, parent reconstruction and a flat grid representation. | ASCII map with the shortest path, 18 steps for the included obstacle layout. |
| [`sieve_eratosthenes.rbl`](algorithms/sieve_eratosthenes.rbl) | Sieve of Eratosthenes. | All primes up to 200 and their count. |
| [`prime_generation_factorization.rbl`](algorithms/prime_generation_factorization.rbl) | Trial-division prime generation and a reusable factorization function returning `(prime, exponent)` tuples. | Primes up to 100 and the factorization of 360360; 0 and 1 produce an empty factor list. |

The binary-search routine expects its input to be sorted. Quicksort uses a median-of-three pivot and a three-way partition, so duplicate-heavy inputs are handled as one equal range; it recursively sorts the smaller partition first and iterates over the larger one to bound call-stack depth. Median-of-three is a heuristic, not a worst-case time guarantee: adversarial inputs can still produce quadratic work. The A* example uses a linear scan of its open set to keep the algorithm visible; it is not intended as a high-performance priority queue.

## Numerical methods

| Program | What it demonstrates | Output |
|---|---|---|
| [`root_finding.rbl`](numerical/root_finding.rbl) | Newton's method and bisection for `x³ − 2x − 5`. | Root estimates, residuals and iteration counts. |
| [`gaussian_elimination.rbl`](numerical/gaussian_elimination.rbl) | Gauss–Jordan elimination with partial pivoting on a 3×3 system. | Solution vector and equation residuals. |
| [`ode_solvers.rbl`](numerical/ode_solvers.rbl) | Fourth-order Runge–Kutta integration for a harmonic oscillator and logistic growth. | Time-series values and oscillator energy. |
| [`monte_carlo_pi.rbl`](numerical/monte_carlo_pi.rbl) | Monte Carlo integration over the unit square with Bernoulli standard-error estimation. | Running π estimates and approximate standard errors every 5,000 samples. |
| [`linear_regression.rbl`](numerical/linear_regression.rbl) | Ordinary least-squares fit for paired sensor/reference readings. | Slope, intercept, R², RMSE, residual table and a constant-input rejection check. |

## Statistics

| Program | What it demonstrates | Output |
|---|---|---|
| [`shuffle_lab.rbl`](statistics/shuffle_lab.rbl) | Overhand, riffle, cut and Fisher–Yates card shuffles; permutation metrics over 30 repeated trials per point. | Mean and approximate 95% confidence intervals for seven metrics, normalized position entropy and sampled cross-run similarity for 0, 1, 2, 3, 5, 7, 10, 15 and 20 passes. |
| [`descriptive_statistics.rbl`](statistics/descriptive_statistics.rbl) | Calculates count, min/max, range, median, mean, population/sample variance and standard deviation. | Aligned terminal report using f-string width and precision; median sorts a copy and leaves the input unchanged. |

The descriptive-statistics helpers return `0.0` for empty input as a demonstration sentinel; callers that need to distinguish an empty sample from a real zero should check `len(values)` before using the result.

The SHUFFLE_LAB port uses RBL's built-in pseudorandom generator. Its sequences are not expected to match the original Python implementation or to be identical across operating systems. It validates every generated deck as a 52-card permutation and runs identity/reverse-permutation metric self-tests. The port does not yet reproduce the original command-line options, arbitrary sweep configuration, packet-count metric, per-experiment CSV export or exact Python PRNG stream. Its reported 95% confidence intervals use a normal approximation (`1.96 × standard error`) with 30 experiments; this is an approximate descriptive interval, not a small-sample Student-t interval. For bounded metrics, the approximation can extend beyond the metric's valid range.

## Physics

| Program | What it demonstrates | Output |
|---|---|---|
| [`magnetism_sandbox.rbl`](simulations/magnetism_sandbox.rbl) | Superposition of 2D point-dipole fields from two permanent magnets and an equivalent coil, with a smooth local material multiplier. | ASCII field-direction map, probe field, dipole energy, finite-difference force and torque. |
| [`sir_epidemic.rbl`](simulations/sir_epidemic.rbl) | Deterministic SIR compartment model integrated with fourth-order Runge–Kutta; state is returned as a tuple. | Daily CSV for susceptible/infectious/recovered populations, peak infectious count and population-conservation check. |

The magnetism example is an educational approximation, not a full Maxwell, FEM or MHD solver. Sources are point dipoles with a softened near-field distance. The material is represented by a smooth local field multiplier rather than a solved magnetic constitutive boundary problem. The example is a pure RBL CLI program: it does not use Tkinter, OpenCL, Python calculations or an image backend.

The SIR example is a deterministic compartment model, not an epidemiological forecast or medical guidance. It omits age structure, spatial spread, stochastic contacts, interventions and time-varying parameters; its coefficients are illustrative.

## Check and run the standalone programs

From the repository root, the following selected programs can be checked and executed directly:

```bash
python3 rbl.py check examples/algorithms/sorting_search.rbl
python3 rbl.py run examples/algorithms/sorting_search.rbl
python3 rbl.py check examples/algorithms/a_star_grid.rbl
python3 rbl.py run examples/algorithms/a_star_grid.rbl
python3 rbl.py check examples/algorithms/sieve_eratosthenes.rbl
python3 rbl.py run examples/algorithms/sieve_eratosthenes.rbl
python3 rbl.py check examples/algorithms/prime_generation_factorization.rbl
python3 rbl.py run examples/algorithms/prime_generation_factorization.rbl
python3 rbl.py check examples/generators/random_mosaic.rbl
python3 rbl.py run examples/generators/random_mosaic.rbl
python3 rbl.py check examples/numerical/root_finding.rbl
python3 rbl.py run examples/numerical/root_finding.rbl
python3 rbl.py check examples/numerical/gaussian_elimination.rbl
python3 rbl.py run examples/numerical/gaussian_elimination.rbl
python3 rbl.py check examples/numerical/ode_solvers.rbl
python3 rbl.py run examples/numerical/ode_solvers.rbl
python3 rbl.py check examples/numerical/monte_carlo_pi.rbl
python3 rbl.py run examples/numerical/monte_carlo_pi.rbl
python3 rbl.py check examples/numerical/linear_regression.rbl
python3 rbl.py run examples/numerical/linear_regression.rbl
python3 rbl.py check examples/simulations/sir_epidemic.rbl
python3 rbl.py run examples/simulations/sir_epidemic.rbl
python3 rbl.py check examples/statistics/shuffle_lab.rbl
python3 rbl.py run examples/statistics/shuffle_lab.rbl
python3 rbl.py check examples/strings/fstring_formatting.rbl
python3 rbl.py run examples/strings/fstring_formatting.rbl
python3 rbl.py check examples/statistics/descriptive_statistics.rbl
python3 rbl.py run examples/statistics/descriptive_statistics.rbl
python3 rbl.py check examples/utilities/unit_converter.rbl
printf '2\n100\n' | python3 rbl.py run examples/utilities/unit_converter.rbl
python3 rbl.py check examples/simulations/magnetism_sandbox.rbl
python3 rbl.py run examples/simulations/magnetism_sandbox.rbl
```

In Windows PowerShell, use `python` instead of `python3`. For the interactive unit converter, write the input lines as ASCII and redirect standard input:

```powershell
New-Item -ItemType Directory -Force build | Out-Null
Set-Content -Path build\unit-converter-input.txt -Value @('2', '100') -Encoding ascii
cmd /c "python rbl.py run examples\utilities\unit_converter.rbl < build\unit-converter-input.txt"
Remove-Item build\unit-converter-input.txt
```

To check every RBL source in this directory on Linux/macOS:

```bash
find examples -name '*.rbl' -print0 | while IFS= read -r -d '' file; do
    python3 rbl.py check "$file" || exit 1
done
```

On Windows PowerShell:

```powershell
Get-ChildItem examples -Recurse -Filter *.rbl | ForEach-Object {
    python rbl.py check $_.FullName
    if ($LASTEXITCODE -ne 0) { throw "RBL check failed: $($_.FullName)" }
}
```

## Implementation details worth reading

- **Streaming output:** image pixels and simulation records are printed incrementally. The examples do not build one enormous string and then write it at the end, avoiding unnecessary intermediate string copies and large temporary allocations.
- **Tuples as small result records:** the pendulum derivative, orbital initial state and Newton-fractal sample return several related values in a tuple.
- **Lists passed to functions:** the N-body acceleration routine accepts typed list parameters and updates the arrays in place.
- **Bounded loops and explicit state:** loop temporaries are declared before their loops and updated with `let`, following the current function-level variable model.
- **Portable text formats:** CSV and PGM keep the RBL computation independent from any optional renderer or plotting tool.

## Scope and validation

These programs target the current RBL 0.8.2 language/runtime contract. Programs are compiled one source file at a time; source imports and multi-file compilation are not implemented. The examples are illustrative workloads, not production-grade physical models or performance benchmarks. In the 2026-12-29 Windows corpus check, all 60 example sources were included in the 131-source corpus (60 examples plus 71 compiler-test sources); all 124 positive sources were assembled and the seven expected-negative fixtures were rejected. This is Windows-native evidence and does not claim that the full post-December matrix was rerun on Linux/WSL. The full compiler-validation matrix is documented in the repository README and testing guide.

The command block above is a curated check/run set spanning algorithms, generators, numerical methods, statistics, physics, formatting and interactive utilities. It supplements the twenty-lesson beginner course but is not exhaustive proof for arbitrary inputs. The algorithm demonstrations include empty, singleton, sorted, reverse-sorted and all-equal arrays, sieve limits 0 and 1, factorization of 0 and 1, and constant-reference regression input. These examples do not claim exhaustive validation for arbitrary inputs.

Known scope limits include the A* linear open-set scan, the approximate SHUFFLE_LAB intervals, the educational point-dipole approximation in the magnetism example and the simplified deterministic SIR assumptions. The numerical examples use fixed demonstration inputs; they do not expose general-purpose input validation or claim production-grade numerical stability. Their source files can be checked individually:

```bash
python3 rbl.py check examples/simulations/conway_life.rbl
python3 rbl.py check examples/simulations/double_pendulum.rbl
python3 rbl.py check examples/simulations/gravity_orbit_3d.rbl
python3 rbl.py check examples/fractals/mandelbrot_256.rbl
python3 rbl.py check examples/fractals/mandelbrot_4k_tile.rbl
python3 rbl.py check examples/fractals/newton_fractal_512.rbl
python3 rbl.py check examples/generators/white_noise_64.rbl
```

The repository's [regression and smoke-test guide](../docs/eng/how-to/testing.md) describes the compiler test suites. These example programs are demonstrations, not compiler regression cases.
