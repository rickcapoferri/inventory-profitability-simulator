# Small Business Inventory and Profitability Simulator

Command-line program that imports a shop's product catalogue and sales history, stores them in
SQLite, summarises past sales with SQL, simulates future demand with NumPy and compares two
replenishment policies: how do we balance the cost of keeping stock against the sales we lose
when a product is out of stock?

Group 13. Selected extension: B - storage constraint (at most 300 units in the shop, two allocation rules).

## Requirements

- Python 3.11 or later (tested with 3.13), any operating system (Windows, macOS, Linux)
- NumPy (tested with 2.5.3 and 2.5.4, the submitted outputs were made with 2.5.4): `python -m pip install -r requirements.txt`
- sqlite3, csv, tomllib, argparse come with Python. Tests use plain `assert`: no extra package.

On macOS and Linux the command may be `python3` instead of `python`; on Windows also `py`.

## Files

The application modules remain in the main folder. Sample inputs, configuration,
checks and generated files follow the instructors' sample layout.

| Where | What |
|---|---|
| `main.py` | command-line entry point |
| `config.py`, `validation.py`, `database.py`, `demand.py`, `policies.py`, `storage.py`, `simulation.py`, `workflow.py`, `reporting.py`, `common.py` | application modules, one responsibility each |
| `tests.py` | automated tests |
| `config/storage.toml` | final submission configuration: extension B and 20-seed check |
| `config/core.toml` | compulsory core only, without storage constraints |
| `data/` | valid `products.csv` and `historical_sales.csv` inputs |
| `checks/` | instructor-provided expected historical totals, used only for verification |
| `validation/` | intentionally invalid sample inputs and their README |
| `working/` | SQLite database, including previously saved runs |
| `results/storage/` | generated CSV and text outputs for extension B |
| `results/core/` | generated when the core-only configuration is run |
| `docs/` | design note and contribution statement |

The data and policy/storage defaults come from the instructors' sample files:
threshold 20, fixed quantity 40, order-up-to target 60, capacity 300 and the two
allocation rules. These are example scenario settings, not optimised values.
The 20-seed ranking check is an additional feature. Only extension B is implemented;
the alternative promotion and policy-tuning configurations are not included.

## Commands

Run these commands from the project folder (paths inside TOML are relative to `config/`, so
they also work from another folder).

```
python main.py init-db --config config/storage.toml --reset     # new empty database
python main.py import --config config/storage.toml              # check + import the CSV files
python main.py summary --config config/storage.toml --start 2026-03-01 --end 2026-03-31 --top 3
python main.py simulate --config config/storage.toml            # check + import + compare + seed check + all outputs
python main.py runs --config config/storage.toml                # simulation runs saved in the database
python main.py validate --config config/storage.toml            # only check the CSV files
python tests.py                                          # run all the tests
```

`simulate` always checks and imports the CSV files first, so invalid input is never simulated.

To reproduce the numerical outputs with run IDs 1 to 6, reset the database first
(this deletes saved runs; omit the reset to retain their history):

```
python main.py init-db --config config/storage.toml --reset
python main.py simulate --config config/storage.toml
```

Exit codes: 0 = OK, 1 = invalid input files or import conflict, 2 = invalid configuration or data
not imported yet.

Invalid examples: `python main.py simulate --config validation/invalid_config.toml` stops with exit code 2.
For an invalid CSV, copy `config/storage.toml` to `config/invalid_sales.toml` and set
`historical_sales = "../validation/sales_missing_day.csv"`,
start from a new database (`init-db --reset`) and run `simulate`: it stops with exit code 1 and
lists the problems in `validation_report.txt`.

To run the compulsory core only:

```
python main.py simulate --config config/core.toml
```

## Optional experiment: sensitivity to product IDs

The `product_id_ascending` allocation rule gives priority to products with lower IDs.
This separate experiment compares the original IDs with the same IDs assigned to
products in reverse order. For each configured seed, both cases use the same demand
for each product, the same policy parameters and the same storage capacity.

The database must already contain the sample products and sales. If needed, initialise
and import them using the commands above. Then run:

```
python id_experiment.py
```

The script uses `config/storage.toml` and prints the mean operating result and mean
lost units across the configured seeds for each replenishment policy and ID assignment.
It does not add simulation runs to the database or change `report.txt`. The results
describe sensitivity to IDs for the configured data and parameters; they do not prove
that the same pattern holds for other datasets.

## Input files

UTF-8 CSV (files saved by Excel are accepted too), comma separated, one header row.

- `products.csv`: `product_id,name,category,purchase_cost,selling_price,initial_stock`
  (unique `product_id`; cost and price > 0 with at most 2 decimals; `initial_stock` integer >= 0)
- `historical_sales.csv`: `date,product_id,units_sold`
  (`date` as YYYY-MM-DD; known `product_id`; `units_sold` integer >= 0; each product and date
  at most once; every product needs a row for every day of the same window of at least 30
  consecutive days, zero sales written explicitly)

## Output files

Written in `output_directory` (the `results/storage/` folder). They are replaced every time; the database
instead keeps every run (new `run_id`, with configuration, seed and NumPy version).

| File | Columns / content |
|---|---|
| `validation_report.txt` | VALID or INVALID and every problem with file and line number |
| `historical_summary.csv` | `level,key,name,category,days,units_sold,mean_daily_units,revenue,cost_of_goods_sold,gross_profit` (`level` = product or category) |
| `daily_simulation.csv` | `run_id,scenario,policy,day,product_id,opening_stock,received,demand,sold,lost,closing_stock,ordered,revenue,cogs,holding_cost,ordering_cost,operating_result` |
| `policy_comparison.csv` | `run_id,scenario,policy,policy_parameters,capacity_units,allocation_rule,seed,level,demand,sold,lost,fill_rate,revenue,cogs,gross_profit,holding_cost,ordering_cost,operating_result,orders_placed,final_stock,final_inventory_value,outstanding_units,outstanding_value,operating_result_vs_baseline` (`level` = SHOP or a product_id) |
| `report.txt` | assumptions, SQL summaries, policy comparison, storage comparison, recommendation, seed check, limitations, saved runs |
| `seed_check.csv` | `seed,scenario,policy,demand,sold,lost,fill_rate,revenue,cogs,gross_profit,holding_cost,ordering_cost,operating_result,orders_placed,final_stock,final_inventory_value,outstanding_units,outstanding_value,best_of_seed` (shop totals; `best_of_seed` = `yes` for the best option of that seed) |

## Conventions

- Money is stored as integer cents and written in EUR with 2 decimals; mean demand with 8
  decimals; fulfilment rate with 4 decimals, `NA` (CSV) or `n/a` (report) when demand is 0.
- Every day: receive yesterday's orders, sell min(demand, stock), the rest of demand is lost,
  holding cost on the stock left, the policy orders for tomorrow morning.
- Orders of the last day are paid but never arrive: reported as outstanding, not as stock.
- Import: identical records are skipped; different values, or data in the database that is not
  in the files, cancel the whole import (rollback). Use `init-db --reset` for a new dataset.
- Unknown keys in the TOML file are errors. `SHOP` cannot be a product_id (it labels the shop
  totals). Initial stock above `capacity_units` is refused before importing.
- Random numbers: `numpy.random.default_rng(seed)` and `poisson`; one read-only
  (days x products) array, shared by every policy and scenario.
- Seed check: `seeds_to_check` in `[simulation]` (20 in `config/storage.toml`). The whole comparison is
  repeated with the seeds `seed`, `seed + 1`, ... (2026 to 2045); in each seed every option gets
  the same demand and all the other parameters stay the same. Only the shop totals are kept
  (`seed_check.csv` and the report): the daily rows are saved in the database only for `seed`,
  so the database stays small. Means over the seeds are rounded to the nearest cent.

The recommendation refers to the main seed. The seed check describes which choices stay the
same and which change across the demand paths examined; it does not select a replacement
recommendation from the highest mean. With the sample data, order-up-to with
`product_id_ascending` is best for seed 2026. Across the 20 seeds the selected best option uses
that allocation rule every time, while the two policies win 10 seeds each and have practically
similar operating results. This is evidence about this sample, not a guarantee for future demand.
