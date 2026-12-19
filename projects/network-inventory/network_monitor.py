
import json
import subprocess
from datetime import datetime
from config_drift_detector import detect_drift

routers = {
    "R1": "clab-frr-lab-r1",
    "R2": "clab-frr-lab-r2",
    "R3": "clab-frr-lab-r3"
}


def run_command(command):
    return subprocess.run(
        command,
        capture_output=True,
        text=True
    )


def check_reachability(ip):
    result = run_command([
        "ping", "-c", "2", "-W", "2", ip
    ])
    return result.returncode == 0


def check_interfaces(container):
    result = run_command([
        "docker", "exec", container,
        "vtysh", "-c", "show interface brief"
    ])

    if result.returncode != 0:
        return None

    statuses = {}

    for line in result.stdout.splitlines():
        parts = line.split()

        if len(parts) >= 2 and parts[1] in ("up", "down"):
            statuses[parts[0]] = parts[1].upper()

    return statuses


def check_ospf(container):
    result = run_command([
        "docker", "exec", container,
        "vtysh", "-c", "show ip ospf neighbor"
    ])

    if result.returncode != 0:
        return None

    states = []

    for line in result.stdout.splitlines():
        parts = line.split()

        if len(parts) >= 3 and parts[0].count(".") == 3:
            states.append({
                "neighbor": parts[0],
                "state": parts[2]
            })

    return states


def validate_inventory(inventory):
    required_fields = [
        "management_ip",
        "ip",
        "platform",
        "role",
        "router_id",
        "expected_ospf_neighbors"
    ]

    errors = []

    for router, details in inventory.items():
        if router == "router_count":
            continue
        if not isinstance(details, dict):
            errors.append(f"{router}: inventory record must be a dictionary")
            continue

        for field in required_fields:
            if field not in details:
                errors.append(
                    f"{router}: missing required field '{field}'"
                )

        if "expected_ospf_neighbors" in details:
            if not isinstance(details["expected_ospf_neighbors"], list):
                errors.append(
                    f"{router}: expected_ospf_neighbors must be a list"
                )

    if errors:
        print("\nINVENTORY VALIDATION FAILED")

        for error in errors:
            print(f"ERROR: {error}")

        return False

    print("INVENTORY VALIDATION: PASSED")
    return True


def monitor_network():
    with open("inventory.json", "r") as file:
        inventory = json.load(file)
    if not validate_inventory(inventory):
        return

    report = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "devices": {},
    }

    for name, container in routers.items():
        details = inventory[name]
        management_ip = details["management_ip"]

        reachable = check_reachability(management_ip)

        if not reachable:
            report["devices"][name] = {
                "reachability": "UNREACHABLE",
                "interface_health": "UNKNOWN",
                "ospf_health": "UNKNOWN",
                "configuration_drift": "UNKNOWN",
                "overall_status": "UNREACHABLE",
                "interfaces": [],
                "ospf_neighbors": []
            }
            continue

        interfaces = check_interfaces(container)
        neighbors = check_ospf(container)

        interface_health = (
            "HEALTHY"
            if interfaces is not None
            and all(status == "UP" for status in interfaces.values())
            else "DEGRADED"
        )

        expected = set(details["expected_ospf_neighbors"])

        observed = (
            {n["neighbor"]: n["state"] for n in neighbors}
            if neighbors is not None
            else {}
        )

        missing = expected - set(observed)

        non_full = [
            neighbor
            for neighbor in expected
            if neighbor in observed
            and not observed[neighbor].startswith("Full")
        ]

        ospf_health = (
            "HEALTHY"
            if neighbors is not None
            and not missing
            and not non_full
            else "DEGRADED"
        )

        drift_result = detect_drift(name.lower())
        overall = (
            "HEALTHY"
            if interface_health == "HEALTHY"
            and ospf_health == "HEALTHY"
            and drift_result["status"] == "NO_DRIFT"
            else "DEGRADED"
            )
        report["devices"][name] = {
                "reachability": "REACHABLE",
                "interface_health": interface_health,
                "ospf_health": ospf_health,
                "configuration_drift": drift_result["status"],
                "overall_status": overall,
                "interfaces": interfaces,
                "ospf_neighbors": neighbors
            }

    total = len(report["devices"])

    healthy = sum(
        1 for d in report["devices"].values()
        if d["overall_status"] == "HEALTHY"
    )

    unreachable = sum(
        1 for d in report["devices"].values()
        if d["overall_status"] == "UNREACHABLE"
    )

    drift_detected = sum(
        1 for d in report["devices"].values()
        if d["configuration_drift"] == "DRIFT_DETECTED"
        )

    drift_errors = sum(
        1 for d in report["devices"].values()
        if d["configuration_drift"] == "ERROR"
)
    report["summary"] = {
        "total_devices": total,
        "healthy": healthy,
        "degraded": total - healthy - unreachable,
        "unreachable": unreachable,
        "devices_with_drift": drift_detected,
        "devices_with_drift_errors": drift_errors
    }

    with open("opennia_report.json".replace(" ", ""), "w") as file:
        json.dump(report, file, indent=4)

    print("\n========== NETWORK AUTOMATION REPORT ==========")

    for name, device in report["devices"].items():
        print(f"\n{name}")
        print(f"Reachability: {device['reachability']}")
        print(f"Interface Health: {device['interface_health']}")
        print(f"OSPF Health: {device['ospf_health']}")
        print(f"Configuration Drift: {device['configuration_drift']}")
        print(f"Overall Status: {device['overall_status']}")

    print("\n========== SUMMARY ==========")
    print(f"Devices monitored: {total}")
    print(f"Healthy: {healthy}")
    print(f"Degraded: {report['summary']['degraded']}")
    print(f"Unreachable: {unreachable}")
    print(f"Devices with configuration drift: {drift_detected}")
    print(f"Devices with drift errors: {drift_errors}")
    print("\nReport saved to opennia_report.json")


monitor_network()
