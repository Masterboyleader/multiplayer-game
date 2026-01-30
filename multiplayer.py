import socket
import threading

PORT = 5555
WORLD_WIDTH = 10
WORLD_HEIGHT = 10

clients = {}
player_positions = {}

# ---------- SERVER ----------
def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("0.0.0.0", PORT))
    server.listen()

    print("🌍 World server started")

    def send_world():
        world = [["." for _ in range(WORLD_WIDTH)] for _ in range(WORLD_HEIGHT)]
        for name, (x, y) in player_positions.items():
            world[y][x] = name[0].upper()

        world_str = "\n".join(" ".join(row) for row in world)
        for c in clients.values():
            c.send(f"\n{world_str}\n".encode())

    def handle_client(client, name):
        while True:
            try:
                command = client.recv(1024).decode().strip().lower()
                if not command:
                    break

                x, y = player_positions[name]

                if command == "up" and y > 0:
                    y -= 1
                elif command == "down" and y < WORLD_HEIGHT - 1:
                    y += 1
                elif command == "left" and x > 0:
                    x -= 1
                elif command == "right" and x < WORLD_WIDTH - 1:
                    x += 1

                player_positions[name] = (x, y)
                send_world()
            except:
                break

        del clients[name]
        del player_positions[name]
        client.close()
        send_world()

    while True:
        client, address = server.accept()
        client.send(b"Enter your name: ")
        name = client.recv(1024).decode().strip()

        clients[name] = client
        player_positions[name] = (WORLD_WIDTH // 2, WORLD_HEIGHT // 2)

        send_world()
        threading.Thread(target=handle_client, args=(client, name)).start()


# ---------- CLIENT ----------
def start_client():
    host = input("Server IP (localhost if same PC): ")
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((host, PORT))

    def receive():
        while True:
            try:
                print(client.recv(4096).decode())
            except:
                break

    threading.Thread(target=receive).start()

    while True:
        move = input("Move (up/down/left/right): ")
        client.send(move.encode())


# ---------- START ----------
mode = input("Run as server or client? (s/c): ").lower()

if mode == "s":
    start_server()
elif mode == "c":
    start_client()
else:
    print("Invalid option.")