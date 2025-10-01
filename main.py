from fastapi import FastAPI, Request
import itertools

app = FastAPI()

# -------------------------
# Product → Warehouse mapping
# -------------------------
# Assumption based on common structure:
# C1 stores A, B, C
# C2 stores D, E, F
# C3 stores G, H, I
product_location = {
    "A": "C1", "B": "C1", "C": "C1",
    "D": "C2", "E": "C2", "F": "C2",
    "G": "C3", "H": "C3", "I": "C3",
}

# -------------------------
# Distance/Cost Table
# -------------------------
# Assumption (symmetric distances):
distances = {
    "C1": {"L1": 10, "C2": 15, "C3": 20},
    "C2": {"L1": 12, "C1": 15, "C3": 18},
    "C3": {"L1": 8,  "C1": 20, "C2": 18},
    "L1": {"C1": 10, "C2": 12, "C3": 8},
}


# -------------------------
# Minimum Delivery Cost Calculator
# -------------------------
def calculate_min_cost(order: dict) -> int:
    # Which centers do we need to visit?
    centers_needed = {product_location[p] for p, qty in order.items() if qty > 0}

    # If no products, cost = 0
    if not centers_needed:
        return 0

    min_cost = float("inf")

    # Try starting from each center that is needed
    for start in centers_needed:
        for perm in itertools.permutations(centers_needed):
            if perm[0] != start:
                continue  # must start from this center

            cost = 0
            loc = start

            for c in perm:
                # go from current location to c (if not same)
                if loc != c:
                    cost += distances[loc][c]
                # deliver to L1
                cost += distances[c]["L1"]
                loc = "L1"

            min_cost = min(min_cost, cost)

    return min_cost


# -------------------------
# REST API Endpoint
# -------------------------
@app.post("/calculate")
async def calculate(request: Request):
    order = await request.json()
    cost = calculate_min_cost(order)
    return {"minimum_cost": cost}
