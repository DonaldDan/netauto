import json
import subprocess
from datetime import datetime

with open("inventory.json", "r") as file:
    devices = json.load(file)


def check_connectivity(ip_address):
    result = subprocess.run(
        ["ping", "-c", "2", "-W", "2", ip_address],
        capture_output=True,
        text=True
    )
    return result.returncode == 0


def check_all_devices(inventory):
    for name, details in inventory.items():
        ip = details["management_ip"]

        print(f"Checking {name} ({ip})...")

        if check_connectivity(ip):
            details["status"] = "reachable"
            print(f"{name}: REACHABLE")
        else:
            details["status"] = "unreachable"
            print(f"{name}: UNREACHABLE")

def generate_report(inventory):
    total = len(inventory)

    reachable = sum(
        1 for device in inventory.values()
        if device["status"] == "reachable"
    )

    unreachable = total - reachable

    report = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "total_devices": total,
        "reachable": reachable,
        "unreachable": unreachable,
        "devices": inventory
    }

    with open("health_report.json", "w") as file:
        json.dump(report, file, indent=4)

    print("\n--- NETWORK HEALTH REPORT ---")
    print(f"Time checked: {report['timestamp']}")
    print(f"Total devices: {total}")
    print(f"Reachable: {reachable}")
    print(f"Unreachable: {unreachable}")
    print("Report saved to health_report.json")


check_all_devices(devices)
generate_report(devices)

with open("inventory.json", "w") as file:
    json.dump(devices, file, indent=4)

print("\nNetwork health check completed!")
print(f"Total devices checked: {len(devices)}")