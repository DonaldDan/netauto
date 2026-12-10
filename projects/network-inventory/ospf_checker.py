
import subprocess

routers = {
    "R1": "clab-frr-lab-r1",
    "R2": "clab-frr-lab-r2",
    "R3": "clab-frr-lab-r3"
}


def check_ospf(router_name, container_name):

    result = subprocess.run(
        [
            "docker",
            "exec",
            container_name,
            "vtysh",
            "-c",
            "show ip ospf neighbor"
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(f"{router_name}: Unable to retrieve OSPF neighbors")
        return

    full_neighbors = 0
    unhealthy_neighbors = 0

    print(f"\n--- {router_name} OSPF HEALTH ---")

    for line in result.stdout.splitlines():

        parts = line.split()

        # Neighbor rows begin with a router ID.
        if len(parts) >= 3 and parts[0].count(".") == 3:

            neighbor_id = parts[0]
            state = parts[2]

            if state.startswith("Full"):
                full_neighbors += 1
                print(f"{neighbor_id}: {state} - FULL")

            elif state.startswith("2-Way"):
                print(f"{neighbor_id}: {state} - 2-WAY")

            else:
                unhealthy_neighbors += 1
                print(f"{neighbor_id}: {state} - INVESTIGATE")

    if unhealthy_neighbors > 0:
        print("OSPF HEALTH: DEGRADED")
    elif full_neighbors == 0:
        print("OSPF HEALTH: NO FULL NEIGHBORS")
    else:
        print("OSPF HEALTH: HEALTHY")


for router, container in routers.items():
    check_ospf(router, container)
