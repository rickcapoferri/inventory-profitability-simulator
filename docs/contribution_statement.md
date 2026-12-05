# Contribution statement - Group 13

Group 13, six members. Every member implemented one part of the code with its tests and reviewed
the part of another member (rotation: each member reviews the next one). Documentation, slides,
the database and the tests are not anyone's only contribution.

## Implementation and review

Line numbers refer to the submitted files.

| Member | Implemented (code + tests) | Reviewed |
|---|---|---|
| Marco Vito Zingrillo | Configuration and shared tools: `common.py` (exceptions, named tuples, money in cents), `config.py`; configuration tests (`tests.py` lines 92-263) | Antonio Natale's validation |
| Antonio Natale | CSV validation and validation report: `validation.py`, `workflow.py` lines 1-58 (`check_inputs`, `validate_and_import`); CSV validation tests (`tests.py` lines 264-437) | Filippo Ferro's database |
| Filippo Ferro | Database schema, import without duplicates, SQL summaries: `database.py`, `main.py` lines 1-116 (command line, `init-db`, `validate`, `import`, `summary`); database tests (`tests.py` lines 438-550) | Gabriele Grisafi's demand, policies and simulation |
| Gabriele Grisafi | Demand with NumPy, policy classes (inheritance) and daily simulation: `demand.py`, `policies.py`, `simulation.py`; policy, simulation and demand tests (`tests.py` lines 551-775) | Riccardo Capoferri's comparison and seed check |
| Riccardo Capoferri | Comparison of the scenarios and seed check: `workflow.py` lines 59-128, `main.py` lines 117-195 (`simulate`, `runs`, `main`), `reporting.py` lines 142-302 (recommended run, seed check); seed check and command-line tests (`tests.py` lines 865-1086); product-ID sensitivity experiment (`id_experiment.py`), developed with AI assistance | Silvia Passaro's extension and outputs |
| Silvia Passaro | Extension B (storage) and output files: `storage.py`, `reporting.py` lines 1-141 and 303-460 (CSV files, `report.txt`); test helpers and storage tests (`tests.py` lines 1-91 and 776-864) | Marco Vito Zingrillo's configuration |

## Other work

| Task | Members |
|---|---|
| README and design note | Marco Vito Zingrillo, Filippo Ferro |
| AI-use statement | all members |
| Slides and presentation | all members (one slide each, Marco Vito Zingrillo introduces) |
| Final check: run all commands from a fresh copy, run the tests | Antonio Natale, Riccardo Capoferri |

## Decisions taken together

* Extension B (storage constraint), checked before ordering; two allocation rules compared.
* Money stored as integer cents.
* The same demand array for every policy and scenario.
* Base policy class with the common threshold rule; subclasses only decide how much to order.
* Import rule: identical records are skipped, different records cancel the whole import.
* After the teacher's answer: repeat the comparison with more seeds (seed check), with the same
  demand for every option in each seed; daily rows saved only for the main seed.

## Review notes

| Reviewer | Part reviewed | Main comments and changes made |
|---|---|---|
| Marco Vito Zingrillo | validation (Antonio Natale) | A CSV saved by Excel was refused (invisible BOM at the start of the header): files are now opened with `utf-8-sig`. `isdigit()` also accepted characters like `²`: added `isascii()`. A price `inf` made the program crash: now it is a validation problem. |
| Antonio Natale | database (Filippo Ferro) | The insert into `daily_results` had 15 `?` for 14 columns: fixed. After importing 90 days and then a 60-day file, the old days stayed in the database: rows in the database that are not in the files are now a conflict (rollback). Checked with a test that a conflict leaves the database unchanged. |
| Filippo Ferro | demand, policies and simulation (Gabriele Grisafi) | Recomputed the 4-day example by hand. NumPy integers were not stored correctly by sqlite3: `daily_rows` converts them with `int()`. An order reduced to zero by the capacity still paid the order cost: the cost is now computed after `allocate()`. The demand array is made read-only. |
| Gabriele Grisafi | comparison and seed check (Riccardo Capoferri) | Checked that every option of a seed gets the same demand and that the first seed gives the same results as the main comparison (two tests added). Asked to state in the report that the means over the seeds are descriptive and the recommendation is for the main seed. |
| Riccardo Capoferri | extension B and outputs (Silvia Passaro) | Checked that capacity includes the orders arriving the next morning and that initial stock above capacity is refused before the import. A product with id `SHOP` would be confused with the shop totals: `SHOP` is now reserved. The reports showed the full path of the computer: now only the file names. formatted the report generation timestamp |
| Silvia Passaro | configuration (Marco Vito Zingrillo) | A misspelled key in the TOML file was ignored: unknown keys are now errors. `days = true` was accepted as 1: `type(value) != int` instead of `isinstance`. A database path that is a folder was only found at the end: now checked with the other configuration errors. |
