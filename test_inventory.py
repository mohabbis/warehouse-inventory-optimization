# AI assistance: OpenAI ChatGPT (GPT-6.2), December 5, 2026.
# I used AI to help draft inventory correctness tests and serial-parallel equivalence tests.
# I reviewed the test cases, checked expected results against the inventory model, and independently executed the tests to verify correctness.

import math

from inventory import simulate_inventory, generate_demand, generate_policies, evaluate_policy
from inventory import run_serial, run_parallel


def test_reference_simulation():
    result = simulate_inventory(
        daily_demand=[30, 30, 20, 40, 10, 20],
        reorder_point=30,
        order_quantity=60,
        starting_inventory=50,
        lead_time=2,
        holding_cost=0.25,
        ordering_cost=50,
        stockout_cost=10
    )

    assert result["total_cost"] == 325
    assert result["total_holding_cost"] == 25
    assert result["total_ordering_cost"] == 100
    assert result["total_stockout_cost"] == 200
    assert result["ending_inventory"] == 40
    assert result["orders_placed"] == 2
    assert result["total_unmet_demand"] == 20


def test_sufficient_inventory():
    result = simulate_inventory(
        daily_demand=[10, 10, 10],
        reorder_point=20,
        order_quantity=50,
        starting_inventory=100,
        lead_time=3,
        holding_cost=0.25,
        ordering_cost=50,
        stockout_cost=10
    )

    assert result["total_cost"] == 60
    assert result["total_holding_cost"] == 60
    assert result["total_ordering_cost"] == 0
    assert result["total_stockout_cost"] == 0
    assert result["ending_inventory"] == 70
    assert result["orders_placed"] == 0
    assert result["total_unmet_demand"] == 0


def test_insufficient_inventory():
    result = simulate_inventory(
        daily_demand=[30],
        reorder_point=10,
        order_quantity=50,
        starting_inventory=20,
        lead_time=3,
        holding_cost=0.25,
        ordering_cost=50,
        stockout_cost=10
    )

    assert result["total_cost"] == 150
    assert result["total_holding_cost"] == 0
    assert result["total_ordering_cost"] == 50
    assert result["total_stockout_cost"] == 100
    assert result["ending_inventory"] == 0
    assert result["orders_placed"] == 1
    assert result["total_unmet_demand"] == 10


def test_delivery_timing():
    result = simulate_inventory(
        daily_demand=[10, 10, 10],
        reorder_point=10,
        order_quantity=50,
        starting_inventory=20,
        lead_time=2,
        holding_cost=0.25,
        ordering_cost=50,
        stockout_cost=10
    )

    assert result["total_cost"] == 62.50
    assert result["total_holding_cost"] == 12.50
    assert result["total_ordering_cost"] == 50
    assert result["total_stockout_cost"] == 0
    assert result["ending_inventory"] == 40
    assert result["orders_placed"] == 1
    assert result["total_unmet_demand"] == 0


def test_outstanding_orders():
    result = simulate_inventory(
        daily_demand=[20, 20, 20],
        reorder_point=20,
        order_quantity=100,
        starting_inventory=30,
        lead_time=3,
        holding_cost=0.25,
        ordering_cost=50,
        stockout_cost=10
    )

    assert result["total_cost"] == 352.50
    assert result["total_holding_cost"] == 2.50
    assert result["total_ordering_cost"] == 50
    assert result["total_stockout_cost"] == 300
    assert result["ending_inventory"] == 0
    assert result["orders_placed"] == 1
    assert result["total_unmet_demand"] == 30


def test_reorder_boundary():
    result = simulate_inventory(
        daily_demand=[10],
        reorder_point=20,
        order_quantity=50,
        starting_inventory=30,
        lead_time=3,
        holding_cost=0.25,
        ordering_cost=50,
        stockout_cost=10
    )

    assert result["total_cost"] == 55
    assert result["total_holding_cost"] == 5
    assert result["total_ordering_cost"] == 50
    assert result["total_stockout_cost"] == 0
    assert result["ending_inventory"] == 20
    assert result["orders_placed"] == 1
    assert result["total_unmet_demand"] == 0


def test_demand_reproducibility():
    demand1 = generate_demand(3, 5, 10, 50, 42)
    demand2 = generate_demand(3, 5, 10, 50, 42)

    assert demand1 == demand2


def test_demand_dimensions_and_range():
    scenarios = generate_demand(100, 365, 10, 50, 42)

    assert len(scenarios) == 100

    for scenario in scenarios:
        assert len(scenario) == 365

        for demand in scenario:
            assert 10 <= demand <= 50


def test_policy_generation():
    policies = generate_policies()

    assert len(policies) == 513
    assert len(set(policies)) == 513
    assert policies[0] == (20, 40)
    assert policies[-1] == (200, 300)

    reorder_points = set()
    order_quantities = set()

    for reorder_point, order_quantity in policies:
        reorder_points.add(reorder_point)
        order_quantities.add(order_quantity)

    assert reorder_points == set(range(20, 201, 10))
    assert order_quantities == set(range(40, 301, 10))


def test_policy_average_cost():
    scenarios = [
        [10, 20],
        [40, 50]
    ]

    result = evaluate_policy((20, 40), scenarios)

    assert result["reorder_point"] == 20
    assert result["order_quantity"] == 40
    assert result["average_cost"] == 53.75


def test_policy_replenishment_and_stockouts():
    scenarios = [
        [50, 50, 50, 50],
        [10, 10, 10, 10]
    ]

    result = evaluate_policy((90, 100), scenarios)

    assert result["reorder_point"] == 90
    assert result["order_quantity"] == 100
    assert result["average_cost"] == 356.25


def compare_execution_results(serial, parallel, num_scenarios):
    """Compare computational results from serial and parallel execution."""

    # Verify that both versions evaluate the same workload.
    assert serial["num_scenarios"] == parallel["num_scenarios"] == num_scenarios
    assert serial["num_policies"] == parallel["num_policies"] == 513
    assert serial["num_simulations"] == parallel["num_simulations"] == 513 * num_scenarios

    serial_results = serial["results"]
    parallel_results = parallel["results"]

    assert len(serial_results) == 513
    assert len(parallel_results) == 513

    policies = generate_policies()

    # Compare every policy and its average cost in the original order.
    for i in range(len(policies)):
        serial_policy = serial_results[i]
        parallel_policy = parallel_results[i]
        reorder_point, order_quantity = policies[i]

        assert serial_policy["reorder_point"] == parallel_policy["reorder_point"] == reorder_point
        assert serial_policy["order_quantity"] == parallel_policy["order_quantity"] == order_quantity

        assert math.isclose(
            serial_policy["average_cost"],
            parallel_policy["average_cost"],
            rel_tol=1e-9,
            abs_tol=1e-8
        ), f"Cost mismatch for policy {policies[i]}"

    # Verify that both versions identify the same optimal policy.
    serial_best = serial["best_policy"]
    parallel_best = parallel["best_policy"]

    assert serial_best["reorder_point"] == parallel_best["reorder_point"]
    assert serial_best["order_quantity"] == parallel_best["order_quantity"]

    assert math.isclose(
        serial_best["average_cost"],
        parallel_best["average_cost"],
        rel_tol=1e-9,
        abs_tol=1e-8
    )

    # Verify that the reported optimal policy has the minimum cost.
    for result in serial_results:
        assert serial_best["average_cost"] <= result["average_cost"]

    for result in parallel_results:
        assert parallel_best["average_cost"] <= result["average_cost"]


def test_serial_parallel_two_workers():
    serial = run_serial(num_scenarios=10)
    parallel = run_parallel(num_workers=2, num_scenarios=10)

    compare_execution_results(serial, parallel, 10)


def test_serial_parallel_four_workers():
    serial = run_serial(num_scenarios=10)
    parallel = run_parallel(num_workers=4, num_scenarios=10)

    compare_execution_results(serial, parallel, 10)


if __name__ == "__main__":
    test_reference_simulation()
    print("PASS: Six-day reference simulation")

    test_sufficient_inventory()
    print("PASS: Sufficient inventory")

    test_insufficient_inventory()
    print("PASS: Insufficient inventory")

    test_delivery_timing()
    print("PASS: Delivery timing")

    test_outstanding_orders()
    print("PASS: Outstanding orders")

    test_reorder_boundary()
    print("PASS: Reorder point boundary")

    test_demand_reproducibility()
    print("PASS: Demand reproducibility")

    test_demand_dimensions_and_range()
    print("PASS: Demand dimensions and range")

    test_policy_generation()
    print("PASS: Policy generation")

    test_policy_average_cost()
    print("PASS: Average policy cost")

    test_policy_replenishment_and_stockouts()
    print("PASS: Policy replenishment and stockouts")

    test_serial_parallel_two_workers()
    print("PASS: Serial-parallel equivalence (2 workers)")

    test_serial_parallel_four_workers()
    print("PASS: Serial-parallel equivalence (4 workers)")

    print("All 13 tests passed.")
