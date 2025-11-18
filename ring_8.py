# ================================
#   RING ELECTION ALGORITHM
# ================================

class Process:
    def __init__(self, pid):
        self.id = pid
        self.alive = True

    def __repr__(self):
        status = "UP" if self.alive else "DOWN"
        return f"P{self.id}[{status}]"


class RingElection:
    def __init__(self, ids):
        # Sort processes in ring order
        self.processes = [Process(pid) for pid in sorted(ids)]
        self.n = len(self.processes)
        self.coordinator = max(ids)

    def print_ring(self):
        print("\nCurrent Ring:")
        for p in self.processes:
            print(p, end="  ")
        print(f"\nCurrent Leader: P{self.coordinator}\n")

    def fail(self, pid):
        for p in self.processes:
            if p.id == pid:
                p.alive = False
                print(f"P{pid} FAILED.")
                if pid == self.coordinator:
                    print("Leader failed!")
                return
        print("Invalid process ID.")

    def recover(self, pid):
        for p in self.processes:
            if p.id == pid:
                p.alive = True
                print(f"P{pid} RECOVERED (joins ring again).")
                return

    def start_election(self, initiator):
        print(f"\n=== ELECTION STARTED BY P{initiator} ===")

        # Find index of initiator
        idx = next(i for i, p in enumerate(self.processes) if p.id == initiator)

        election_msg = []     # list of process IDs
        start = idx

        # Pass the message around ring
        i = idx
        while True:
            process = self.processes[i]

            if process.alive:
                print(f"P{process.id} adds its ID to election message.")
                election_msg.append(process.id)
            else:
                print(f"P{process.id} is DOWN. Skipped.")

            # move clockwise
            i = (i + 1) % self.n

            # message has completed one full circle
            if i == start:
                break

        # New leader = highest ID in election message
        new_leader = max(election_msg)
        self.coordinator = new_leader

        print("\n=== ELECTION MESSAGE COMPLETED RING ===")
        print("Processes participated:", election_msg)
        print(f"NEW LEADER SELECTED → P{new_leader}")

        # Broadcast new leader
        self.announce_leader(new_leader)

    def announce_leader(self, leader):
        print("\nLeader Announcement Passing Around Ring:")
        for p in self.processes:
            if p.alive:
                print(f"P{leader} → P{p.id}: I AM THE NEW LEADER")


# ----------------------------
#        MAIN DRIVER
# ----------------------------
def main():
    print("Ring Election Algorithm Simulation\n")
    ids = list(map(int, input("Enter process IDs (space separated): ").split()))
    ring = RingElection(ids)

    while True:
        print("\n---- MENU ----")
        print("1. Show Ring")
        print("2. Fail Process")
        print("3. Recover Process")
        print("4. Start Election")
        print("5. Exit")
        ch = input("Choice: ")

        if ch == "1":
            ring.print_ring()

        elif ch == "2":
            pid = int(input("Process ID to fail: "))
            ring.fail(pid)

        elif ch == "3":
            pid = int(input("Process ID to recover: "))
            ring.recover(pid)

        elif ch == "4":
            pid = int(input("Initiator ID: "))
            ring.start_election(pid)

        elif ch == "5":
            break

        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
