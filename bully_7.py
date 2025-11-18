# Bully Algorithm Simulation (interactive, no sockets)

import time

class Node:
    def __init__(self, nid):
        self.id = nid
        self.alive = True
        self.is_coordinator = False

    def __repr__(self):
        status = "UP" if self.alive else "DOWN"
        coord = " (COORD)" if self.is_coordinator and self.alive else ""
        return f"P{self.id}{coord}[{status}]"

class BullyNetwork:
    def __init__(self, node_ids):
        self.nodes = {nid: Node(nid) for nid in sorted(node_ids)}
        self.log = []
        self.coordinator = None
        self.update_coordinator_initial()

    def update_coordinator_initial(self):
        # Initially choose highest alive as coordinator
        alive = [n.id for n in self.nodes.values() if n.alive]
        if alive:
            self.coordinator = max(alive)
            for n in self.nodes.values():
                n.is_coordinator = (n.id == self.coordinator)
        else:
            self.coordinator = None

    def print_nodes(self):
        print("Nodes:")
        for nid in sorted(self.nodes):
            print(" ", self.nodes[nid])
        print("Current coordinator:", f"P{self.coordinator}" if self.coordinator else "None")

    def fail_node(self, nid):
        if nid in self.nodes:
            self.nodes[nid].alive = False
            self.nodes[nid].is_coordinator = False
            self.log.append(f"** P{nid} FAILED **")
            if self.coordinator == nid:
                self.coordinator = None
            print(f"P{nid} has been marked DOWN.")
        else:
            print("No such node.")

    def recover_node(self, nid):
        if nid in self.nodes:
            self.nodes[nid].alive = True
            # recovered node will typically start election (Bully rule)
            self.log.append(f"** P{nid} RECOVERED **")
            print(f"P{nid} has been marked UP and will start election.")
            self.start_election(nid)
        else:
            print("No such node.")

    def start_election(self, initiator_id):
        if initiator_id not in self.nodes:
            print("No such node.")
            return
        if not self.nodes[initiator_id].alive:
            print(f"P{initiator_id} is DOWN and cannot start election.")
            return

        self.log.append(f"\n== Election started by P{initiator_id} ==")
        print(f"\n== Election started by P{initiator_id} ==")
        # active_elections set prevents duplicate recursive starts
        active = set()
        winner = self._election_recursive(initiator_id, active)
        # winner is the highest alive node that wins
        if winner is None:
            self.log.append("No alive nodes to become coordinator.")
            print("No alive nodes to become coordinator.")
            return
        # announce coordinator
        self._announce_coordinator(winner)
        return winner

    def _election_recursive(self, nid, active):
        """
        nid starts election:
         - send ELECTION to all higher nodes
         - collect OK replies (alive higher nodes reply and then start their own election)
         - if no higher alive -> nid becomes candidate winner
         - otherwise higher nodes will handle election; ultimately highest alive wins
        We'll simulate the message flow and return the id of the eventual winner.
        """
        if not self.nodes[nid].alive:
            return None

        active.add(nid)
        higher_ids = [hid for hid in sorted(self.nodes) if hid > nid]
        got_ok = False
        responders = []

        # Send election messages to higher nodes
        for hid in higher_ids:
            self.log.append(f"P{nid} -> P{hid} : ELECTION")
            print(f"P{nid} -> P{hid} : ELECTION")
            time.sleep(0.05)
            if self.nodes[hid].alive:
                # higher node replies OK
                self.log.append(f"P{hid} -> P{nid} : OK")
                print(f"P{hid} -> P{nid} : OK")
                got_ok = True
                responders.append(hid)

        # If no higher alive, nid wins among what it knows
        if not got_ok:
            self.log.append(f"P{nid} becomes COORDINATOR (no higher alive).")
            print(f"P{nid} becomes COORDINATOR (no higher alive).")
            return nid

        # If some higher nodes responded, each responder will start its own election
        # We simulate them in descending order to let highest take over eventually.
        # (This follows bully: higher node will bully lower ones.)
        eventual_winner = None
        for resp in sorted(responders, reverse=True):
            if resp not in active:
                self.log.append(f"P{resp} starts election (after replying OK).")
                print(f"P{resp} starts election (after replying OK).")
                time.sleep(0.05)
                winner = self._election_recursive(resp, active)
                if winner is not None:
                    # the highest winner found will be the actual coordinator
                    if eventual_winner is None or winner > eventual_winner:
                        eventual_winner = winner

        return eventual_winner

    def _announce_coordinator(self, winner_id):
        # Set coordinator flags and broadcast
        self.coordinator = winner_id
        for n in self.nodes.values():
            n.is_coordinator = (n.id == winner_id) and n.alive

        self.log.append(f"\n== P{winner_id} ANNOUNCES COORDINATOR ==")
        print(f"\n== P{winner_id} ANNOUNCES COORDINATOR ==")
        for nid in sorted(self.nodes):
            if nid != winner_id and self.nodes[nid].alive:
                self.log.append(f"P{winner_id} -> P{nid} : COORDINATOR")
                print(f"P{winner_id} -> P{nid} : COORDINATOR")
                time.sleep(0.03)
        # mark winner as coordinator (if alive)
        if self.nodes[winner_id].alive:
            self.nodes[winner_id].is_coordinator = True
            self.log.append(f"P{winner_id} is COORDINATOR now.")
            print(f"P{winner_id} is COORDINATOR now.")
        else:
            self.log.append(f"P{winner_id} unable to announce (DOWN).")
            print(f"P{winner_id} unable to announce (DOWN).")

    def print_log(self):
        print("\n--- Election Log ---")
        for line in self.log:
            print(line)
        print("--- End Log ---\n")

# -------------------------
# Interactive driver
# -------------------------
def main():
    print("Bully Algorithm Simulation\n")
    ids_input = input("Enter node ids separated by space (e.g. 1 2 3 4 5): ").strip()
    node_ids = sorted(set(int(x) for x in ids_input.split()))
    net = BullyNetwork(node_ids)

    while True:
        print("\n--- MENU ---")
        print("1. Show nodes")
        print("2. Fail node")
        print("3. Recover node")
        print("4. Trigger election (by node)")
        print("5. Show log")
        print("6. Reset log")
        print("7. Exit")
        choice = input("Choice: ").strip()

        if choice == "1":
            net.print_nodes()

        elif choice == "2":
            nid = int(input("Enter node id to fail: ").strip())
            net.fail_node(nid)

        elif choice == "3":
            nid = int(input("Enter node id to recover: ").strip())
            net.recover_node(nid)

        elif choice == "4":
            nid = int(input("Enter initiator node id: ").strip())
            net.start_election(nid)

        elif choice == "5":
            net.print_log()

        elif choice == "6":
            net.log = []
            print("Log cleared.")

        elif choice == "7":
            print("Exiting.")
            break

        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
