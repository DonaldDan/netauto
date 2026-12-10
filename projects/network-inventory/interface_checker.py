import subprocess

routers = {
    "R1": "clab-frr-lab-r1",
    "R2": "clab-frr-lab-r2",
    "R3": "clab-frr-lab-r3"
}


def check_interfaces(router_name, container_name):

    result = subprocess.run(
        [
            "docker",
            "exec",
            container_name,
            "vtysh",
            "-c",
            "show interface brief"
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(f"{router_name}: UNAVAILABLE")
        return

    down_interfaces = []

    print(f"\n--- {router_name} INTERFACE HEALTH ---")

    for line in result.stdout.splitlines():

        parts = line.split()

        if len(parts) >= 2 and parts[1] in ["up", "down"]:
            interface = parts[0]
            status = parts[1].upper()

            print(f"{interface}: {status}")

            if status == "DOWN":
                down_interfaces.append(interface)

    if down_interfaces:
        print(f"ALERT: {router_name} has DOWN interfaces: {down_interfaces}")
        print(f"DEVICE HEALTH: DEGRADED")
    else:
        print(f"DEVICE HEALTH: HEALTHY")


for router, container in routers.items():
    check_interfaces(router, container)