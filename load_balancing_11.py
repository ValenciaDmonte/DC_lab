import threading
import time

class Server:
    def __init__(self, name):
        self.name = name

    def handle_request(self, req_id):
        print(f"Server {self.name} handling request {req_id}")
        time.sleep(0.2)

class RoundRobinLB:
    def __init__(self, servers):
        self.servers = servers
        self.index = 0

    def get_server(self):
        server = self.servers[self.index]
        self.index = (self.index + 1) % len(self.servers)
        return server

    def distribute(self, requests):
        for req in requests:
            server = self.get_server()
            thread = threading.Thread(target=server.handle_request, args=(req,))
            thread.start()

n = int(input("Enter number of servers: "))
servers = []

for i in range(n):
    name = input(f"Enter name for server {i+1}: ")
    servers.append(Server(name))

lb = RoundRobinLB(servers)

r = int(input("Enter number of requests: "))
requests = list(range(1, r + 1))

lb.distribute(requests)
