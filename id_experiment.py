"""Compare product-ID allocation before and after reversing product IDs."""

from contextlib import closing
from pathlib import Path

import database as db
from config import load_config
from demand import estimate_means, generate_demand, history_matrix
from policies import policies_from_config
from simulation import compute_metrics, run_simulation


def reverse_product_ids(products: list) -> list:
    """Return copies of the products with their IDs assigned in reverse order."""
    ids = [product.product_id for product in products]
    reversed_ids = ids[::-1]
    return [product._replace(product_id=new_id)
            for product, new_id in zip(products, reversed_ids)]


def main() -> None:
    """Print results for both policies across the configured seeds."""
    config = load_config(Path(__file__).parent / "config" / "storage.toml")
    with closing(db.open_database(config["database"])) as conn:
        products = db.load_products(conn)
        product_ids = [product.product_id for product in products]
        history = history_matrix(db.load_history_rows(conn), product_ids)

    means = estimate_means(history)
    reversed_products = reverse_product_ids(products)
    policies = policies_from_config(config)
    totals = {(policy.name, label): {"operating": 0, "lost": 0}
              for policy in policies for label in ("original", "reversed")}

    first_seed = config["seed"]
    count = config["seeds_to_check"]
    for seed in range(first_seed, first_seed + count):
        demand = generate_demand(means, config["days"], seed)
        for policy in policies:
            for label, product_list in (("original", products),
                                        ("reversed", reversed_products)):
                result = run_simulation(product_list, demand, policy,
                                        config["holding_cost"], config["order_cost"],
                                        capacity=config["capacity"],
                                        rule="product_id_ascending")
                _, shop = compute_metrics(result, product_list)
                totals[(policy.name, label)]["operating"] += shop["operating_result"]
                totals[(policy.name, label)]["lost"] += shop["lost"]

    print(f"ID sensitivity: {count} seeds ({first_seed} to {first_seed + count - 1})")
    print("Mean operating result in EUR and mean lost units")
    print(f"{'policy':<17} {'IDs':<10} {'operating':>12} {'lost':>10}")
    for policy in policies:
        for label in ("original", "reversed"):
            total = totals[(policy.name, label)]
            print(f"{policy.name:<17} {label:<10} "
                  f"{total['operating'] / count / 100:>12.2f} "
                  f"{total['lost'] / count:>10.1f}")


if __name__ == "__main__":
    main()
