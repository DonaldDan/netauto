
import subprocess
import difflib
import json
from pathlib import Path
from datetime import datetime, timezone

BACKUP_DIR = Path.home() / "network-automation/labs/first-frr-lab/backups"
REPORT_FILE = Path(__file__).parent / "config_drift_report.json"

ROUTERS = ["r1", "r2", "r3"]


def get_current_config(router):
    command = [
        "docker", "exec", f"clab-frr-lab-{router}",
        "vtysh", "-c", "show running-config"
    ]

    result = subprocess.run(command, capture_output=True, text=True)

    if result.returncode != 0:
        return None

    return result.stdout.splitlines(keepends=True)


def detect_drift(router):
    backup_file = BACKUP_DIR / f"{router}-running-config.txt"

    if not backup_file.exists():
        return {"status": "ERROR", "differences": ["Baseline file missing"]}

    baseline = backup_file.read_text().splitlines(keepends=True)
    current = get_current_config(router)

    if current is None:
        return {"status": "ERROR", "differences": ["Could not retrieve configuration"]}

    differences = list(difflib.unified_diff(
        baseline,
        current,
        fromfile="Saved baseline",
        tofile="Current configuration"
    ))

    return {
        "status": "DRIFT_DETECTED" if differences else "NO_DRIFT",
        "differences": [line.rstrip("\n") for line in differences]
    }


def main():
    results = {}

    print("\n========== NETAUTO CONFIGURATION DRIFT REPORT ==========")

    for router in ROUTERS:
        result = detect_drift(router)
        results[router.upper()] = result

        print(f"\n{router.upper()}: {result['status']}")

        if result["differences"]:
            print("\n".join(result["differences"]))

    report = {
        "project": "NETAUTO",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "devices_checked": len(results),
        "devices_with_drift": sum(
            result["status"] == "DRIFT_DETECTED"
            for result in results.values()
        ),
        "devices_with_errors": sum(
            result["status"] == "ERROR"
            for result in results.values()
        ),
        "results": results
    }

    REPORT_FILE.write_text(json.dumps(report, indent=4))

    print("\n========== SUMMARY ==========")
    print(f"Devices checked: {report['devices_checked']}")
    print(f"Devices with drift: {report['devices_with_drift']}")
    print(f"Devices with errors: {report['devices_with_errors']}")
    print(f"JSON report saved to: {REPORT_FILE}")


if __name__ == "__main__":
    main()
