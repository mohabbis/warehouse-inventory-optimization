# AI Assistance: OpenAI ChatGPT (GPT-6.2), December 5, 2026.
# Used to assist with drafting the simulate_inventory() function based on my warehouse inventory model and simulation rules.
# Verification through correctness tests in test_inventory.py.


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

        # Include all outstanding orders in the inventory position.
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