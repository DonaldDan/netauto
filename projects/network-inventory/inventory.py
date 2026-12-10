
import json

# 1. Define our network devices
devices = {
    "R1": {
        "ip": "10.0.12.1",
        "platform": "FRR",
        "role": "Router",
        "router_id": "1.1.1.1",
        "Status": "Unknown"
    },
    "R2": {
        "ip": "10.0.12.2",
        "platform": "FRR",
        "role": "Router",
        "router_id": "2.2.2.2",
        "Status": "Unknown"
    },
    "R3": {
        "ip": "10.0.23.2",
        "platform": "FRR",
        "role": "Router",
        "router_id": "3.3.3.3",
        "Status": "Unknown"
    }
}

# 1. Calculate the total in memory and attach it directly to the dictionary
def router_count(inventory, role="Router"):
    inventory["router_count"] = sum(
        1
        for info in inventory.values()
        if isinstance(info, dict) and info.get("role") == role
    )

# 2. Save once to JSON
def save_inventory(inventory, filename="inventory.json"):
    with open(filename, "w") as file:
        json.dump(inventory, file, indent=4)

# 3. Display everything from the single dictionary
def display_inventory(inventory):
    for name, details in inventory.items():
        if isinstance(details, dict):
            print(f"Device: {name}")
            print(f"IP Address: {details['ip']}")
            print(f"Platform: {details['platform']}")
            print(f"Role: {details['role']}")
            print(f"Router ID: {details['router_id']}")
            print(f"Status: {details['Status']}")
            print("-" * 30)
    print(f"Total Routers: {inventory.get('router_count', 0)}")

# 4. Run the functions
router_count(devices)
save_inventory(devices)
display_inventory(devices)

print("Donald Inventory successfully saved!")
