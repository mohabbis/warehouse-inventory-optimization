# AI Assistance: OpenAI ChatGPT (GPT-6.2), December 5, 2026.
# Used to assist with drafting correctness tests for simulate_inventory() based on manually calculated expected results.

from inventory import simulate_inventory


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

    print("All 6 tests passed.")
