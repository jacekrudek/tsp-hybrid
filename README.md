# Travelling salesman comparison

Compare ant colony optimization (ACO), a genetic algorithm (GA) and two
hybrids on the same set of cities. The local Streamlit app shows completed
results and iteration charts. The original `aco/` template at the project root
can be removed. The app uses its own implementation in `algorithms/aco/`.

## Run on Windows

From the project directory in PowerShell, start the app with the existing environment.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

For a fresh checkout, create the environment and install dependencies first.
The app was tested on Python 3.13.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Open the local address printed in the terminal if the browser does not open
automatically. Press Ctrl+C in the terminal to stop the app.

## Code map

Start with [app.py](app.py) for the UI or [solver.py](solver.py) for the shared
iteration loop. Each algorithm builds a population of closed tours with
`tours()`. ACO-GA then runs `refine()` before the solver records statistics.
The solver calls `update()` on the selected tours before the next iteration.

| Algorithm | State and behavior | Related operations |
|---|---|---|
| GA | [Population and chromosome decoding](algorithms/ga/algorithm.py) | [Selection, crossover, mutation and evolution](algorithms/ga/evolution.py) |
| ACO | [Colony, weights and pheromones](algorithms/aco/algorithm.py) | [City selection and tour construction](algorithms/aco/tour.py) |
| GACO · GA guides ants | [Joint colony and population updates](algorithms/gaco/algorithm.py) | [Chromosome-guided city selection and tours](algorithms/gaco/tour.py) |
| ACO-GA · GA refines tours | [Ant tours, survivor selection and pheromones](algorithms/aco_ga/algorithm.py) | [Order crossover and inversion mutation](algorithms/aco_ga/evolution.py) |

**GACO** evolves binary instructions for the ants. The first group of bits
chooses the starting city. Later groups restrict each ant's candidate cities.

**ACO-GA** evolves complete tours. Its implementation in `algorithms/aco_ga/`
is independent of the GA, ACO and GACO packages. Each iteration works as follows.

1. N ants build N closed tours using the current pheromones and inverse squared
   distances. The initial pheromone level is 0.1.
2. The tours form the parent population. Each of N children uses two randomly
   selected parents. The repeated start city is removed during breeding.
3. Order crossover (90% per child) copies a segment from one parent and fills
   the other positions in cyclic order from the second. Inversion mutation
   (20% per child) reverses a random segment. The tour is then closed.
4. The shortest N tours among parents and children survive. The charts and
   best results use this population, including in the last iteration.
5. Before the next iteration, pheromones retain 50% of their value. Each
   survivor adds 1 / tour length to both directions of each edge. The next
   ants build fresh tours using these updated pheromones.

These are project defaults for ACO-GA. The paper evaluated GACO only among
the two hybrids. Its special 25-city settings apply only to GACO.

| Location | Responsibility |
|---|---|
| [algorithms/presets.py](algorithms/presets.py) | Algorithm parameters and default experiment sizes |
| [algorithms/iteration.py](algorithms/iteration.py) and [algorithms/result.py](algorithms/result.py) | Per-iteration statistics and final run results |
| [graph/](graph/) | CSV parsing and Euclidean and geographic distances |
| [ui/controls.py](ui/controls.py) | Graph selection and experiment controls |
| [ui/progress.py](ui/progress.py) | Iteration charts and CSV export |
| [ui/results.py](ui/results.py) | Best tours, city data, summaries and paper comparisons |
| [tests/](tests/) | Solver, graph and UI regression tests |

## Compare results

The initial experiment runs all four solvers on Ulysses 16. Change the graph,
algorithm, population, iterations, runs or first seed and click **Run experiment**.
Run 1 uses the first seed, run 2 uses the next integer, and so on.
For population N, ACO-GA evaluates 2N tours per iteration. The other solvers
evaluate N. For an equal number of tour evaluations, run ACO-GA separately
with half as many iterations or compare the exported data at matching counts.

- **Best tour length** shows the shortest closed tour across runs, the mean of
  the runs' final best lengths, and mean solver time per run.
- **Progress** charts the best length so far, the shortest tour in each
  iteration, or the mean of that iteration's population. Choose a single run
  or the mean across runs. Hover anywhere in the plot to see a vertical line
  at the nearest iteration and the values for all algorithms in the experiment.
  Scroll to zoom, drag to pan and double-click to reset the view. Click legend
  labels to isolate curves.
- **Download iterations** saves every run and iteration, including the seed,
  all three measures, method description and number of tours evaluated per
  iteration. The run time is repeated on each row of that run.
- **Best tours** lists city IDs in visit order, including the return to the
  start. **City data** lists the input coordinates.
- **Paper comparison** places GA, ACO and GACO results for the two built-in
  graphs alongside Table 2 of the paper. ACO-GA has no published entry there.

## Load a graph

Choose **Upload CSV**. Use UTF-8 with one city per row, either `x,y` or
`city,x,y`. Headers are optional. Without IDs, cities are numbered from 1
in file order. Blank lines and lines beginning with `#` are ignored. Commas,
semicolons and whitespace are supported as separators. Provide at least
three distinct coordinate pairs with unique IDs.

```csv
city,x,y
A,0,0
B,3,0
C,3,4
D,0,4
```

The example has a shortest Euclidean tour of 14. Euclidean distances use
unrounded straight-line lengths. For geographic data, use `lat,lon` or
`city,lat,lon` in TSPLIB degrees and minutes (`DDD.MM`) and select a GEO metric.

## Paper settings and assumptions

The GA, ACO and GACO implementations follow sections 3 and 4 of Zukhri and Paputungan (2013),
[A Hybrid Optimization Algorithm Based on Genetic Algorithm and Ant Colony Optimization](https://doi.org/10.5121/ijaia.2013.4505).
The paper used ten runs. The app selects these defaults by city count.

| Cities | Ants or individuals | Iterations |
|---:|---:|---:|
| 13 | 10 | 100 |
| 16 | 15 | 150 |
| 22 | 20 | 200 |
| 25 | 25 | 250 |
| 35 | 50 | 500 |

Other sizes default to 20 individuals and 200 iterations. Uploaded files start
with one run. Choose ten to match the paper.

- **ACO** starts at random and samples unvisited cities with weights
  `pheromone^1 × (1 / distance)^2`. Trails start at 0.1. As in the template,
  updates happen after the whole colony has finished. Here both directions
  of a tour edge receive `Q / tour length`, with Q = 1 for ACO. The template
  used inverse edge length on directed edges.
- **GA** splits each chromosome into groups of n−1, n−2, …, 1 bits. Each
  group's count of ones selects a one-based index among remaining cities,
  with zero selecting the last. Uniform crossover probability is 0.50 and
  bit mutation probability is 0.05.
- **GACO** assigns one chromosome per ant. The first group selects the start
  as in GA. For later choices, zero allows all remaining cities, one forces
  the highest-weight city, and c > 1 allows weighted sampling among the top
  c cities by ACO weight. Each cycle updates both trails and chromosomes.
  Q = 100 and crossover probability is 0.70. For 25 cities the crossover,
  mutation and trail retention values are 0.90, 0.10 and 0.90 respectively.

Where the paper leaves details open, the app uses two-way tournament
selection, one unchanged elite chromosome per generation, independent bit
flips and probability order for the top c candidates. It interprets ρ as the
fraction of pheromone retained, normally 0.5. GACO can construct a different
tour from an elite chromosome as the trails change. All solvers keep the
best complete tour separately.

The bundled CSVs use the TSPLIB coordinates for
[Ulysses 16](https://github.com/pdrozdowski/TSPLib.Net/blob/master/TSPLIB95/tsp/ulysses16.tsp)
and [Ulysses 22](https://github.com/pdrozdowski/TSPLib.Net/blob/master/TSPLIB95/tsp/ulysses22.tsp).
The default [TSPLIB GEO formula](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSPFAQ.html)
uses integer edge lengths. **GEO without rounding** uses the same formula
before the final integer conversion. The paper reports decimals and omits
the exact distance convention, random seeds and coordinates for Random13,
Random25 and Random35. Direct numerical replication is therefore uncertain.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests cover all four solvers, CSV input, the Streamlit controls and the
[published Ulysses 16 tour](https://www.fourmilab.ch/documents/travelling/tsplib/ulysses16.opt.tour)
of length 6,859.
