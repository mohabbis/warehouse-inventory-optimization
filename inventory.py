# AI assistance: OpenAI ChatGPT (GPT-6.2), December 5, 2026.
# I used AI to help draft inventory simulation, demand and policy generation, policy evaluation, serial execution, and performance timing.

import random
import time


def simulate_inventory(daily_demand, reorder_point, order_quantity,
                       starting_inventory, lead_time, holding_cost,
                       ordering_cost, stockout_cost):
    """Simulate one inventory policy and return its costs and statistics."""
    inventory = starting_inventory
    outstanding_orders = []

    total_holding_cost = 0
    total_ordering_cost = 0
    total_stockout_cost = 0
    orders_placed = 0
    total_unmet_demand = 0

    for day, demand in enumerate(daily_demand, start=1):
        # Receive deliveries scheduled for today.
        remaining_orders = []
        for order in outstanding_orders:
            delivery_day, quantity = order
            if delivery_day == day:
                inventory += quantity
            else:
                remaining_orders.append(order)
        outstanding_orders = remaining_orders

        # Fulfill demand using available inventory.
        units_sold = min(inventory, demand)
        inventory -= units_sold
        unmet_demand = demand - units_sold
        total_unmet_demand += unmet_demand

        # Charge holding and stockout costs for the day.
        total_holding_cost += inventory * holding_cost
        total_stockout_cost += unmet_demand * stockout_cost

        # Include outstanding orders in the inventory position.
        inventory_position = inventory
        for order in outstanding_orders:
            inventory_position += order[1]

        # Place at most one replenishment order per day.
        if inventory_position <= reorder_point:
            delivery_day = day + lead_time
            outstanding_orders.append([delivery_day, order_quantity])
            orders_placed += 1
            total_ordering_cost += ordering_cost

    total_cost = (total_holding_cost + total_ordering_cost
                  + total_stockout_cost)

    return {
        "total_cost": total_cost,
        "total_holding_cost": total_holding_cost,
        "total_ordering_cost": total_ordering_cost,
        "total_stockout_cost": total_stockout_cost,
        "ending_inventory": inventory,
        "orders_placed": orders_placed,
        "total_unmet_demand": total_unmet_demand
    }


def generate_demand(num_scenarios, num_days, min_demand,
                    max_demand, seed):
    """Generate reproducible daily demand scenarios."""
    rng = random.Random(seed)
    scenarios = []

    for scenario in range(num_scenarios):
        daily_demand = []

        for day in range(num_days):
            demand = rng.randint(min_demand, max_demand)
            daily_demand.append(demand)

        scenarios.append(daily_demand)

    return scenarios


def generate_policies():
    """Generate all approved inventory policy combinations."""
    policies = []

    for reorder_point in range(20, 201, 10):
        for order_quantity in range(40, 301, 10):
            policies.append((reorder_point, order_quantity))

    return policies


def evaluate_policy(policy, demand_scenarios):
    """Calculate the average total cost of one inventory policy."""
    reorder_point, order_quantity = policy
    total_cost = 0

    for daily_demand in demand_scenarios:
        result = simulate_inventory(
            daily_demand=daily_demand,
            reorder_point=reorder_point,
            order_quantity=order_quantity,
            starting_inventory=150,
            lead_time=3,
            holding_cost=0.25,
            ordering_cost=50,
            stockout_cost=10
        )

        total_cost += result["total_cost"]

    average_cost = total_cost / len(demand_scenarios)

    return {
        "reorder_point": reorder_point,
        "order_quantity": order_quantity,
        "average_cost": average_cost
    }


def run_serial():
    """Evaluate all inventory policies sequentially and measure runtime."""
    total_start = time.perf_counter()

    # Generate demand scenarios and inventory policies.
    preparation_start = time.perf_counter()

    demand_scenarios = generate_demand(100, 365, 10, 50, 42)
    policies = generate_policies()

    preparation_time = time.perf_counter() - preparation_start

    # Evaluate every policy sequentially.
    evaluation_start = time.perf_counter()

    results = []

    for policy in policies:
        result = evaluate_policy(policy, demand_scenarios)
        results.append(result)

    evaluation_time = time.perf_counter() - evaluation_start

    # Identify the policy with the lowest average cost.
    selection_start = time.perf_counter()

    best_policy = results[0]

    for result in results:
        if result["average_cost"] < best_policy["average_cost"]:
            best_policy = result

    selection_time = time.perf_counter() - selection_start

    total_time = time.perf_counter() - total_start

    return {
        "num_scenarios": len(demand_scenarios),
        "num_policies": len(policies),
        "num_simulations": len(demand_scenarios) * len(policies),
        "best_policy": best_policy,
        "results": results,
        "preparation_time": preparation_time,
        "evaluation_time": evaluation_time,
        "selection_time": selection_time,
        "total_time": total_time
    }


if __name__ == "__main__":
    serial_results = run_serial()
    best_policy = serial_results["best_policy"]

    print("Warehouse Inventory Optimization - Serial")
    print("-----------------------------------------")
    print("CPU cores: 1")
    print("Demand scenarios:", serial_results["num_scenarios"])
    print("Inventory policies:", serial_results["num_policies"])
    print("Total simulations:", serial_results["num_simulations"])

    print("\nOptimal Inventory Policy")
    print("Reorder point:", best_policy["reorder_point"])
    print("Order quantity:", best_policy["order_quantity"])
    print(f"Average total cost: ${best_policy['average_cost']:.2f}")

    print("\nPerformance Timings")
    print(f"Preparation time: {serial_results['preparation_time']:.6f} seconds")
    print(f"Policy evaluation time: {serial_results['evaluation_time']:.6f} seconds")
    print(f"Policy selection time: {serial_results['selection_time']:.6f} seconds")
    print(f"Total runtime: {serial_results['total_time']:.6f} seconds")
