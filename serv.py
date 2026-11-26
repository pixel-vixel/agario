import json
import socket
import threading

HOST = "localhost"
PORT = 8080

serv_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serv_sock.bind((HOST, PORT))
serv_sock.listen(6)

players = {} # ключ - конекшн, дані - значення
players_lock = threading.Lock()
next_id = 0

def send_json(conn, data):
    conn.sendall((json.dumps(data, ensure_ascii=False) + "\n").encode("utf-8"))

def broadcast_data():
    with players_lock:
        data = [dict(d) for d in players.values()]
        conns = list(players.keys()) 
    packet = {
        "type": "players",
        "players": data
    }
    for conn in conns:
        try:
            send_json(conn, packet)
        except:
            remove_player(conn)

def remove_player(conn):
    with players_lock:
        players.pop(conn, None)

def handle_data(conn: socket.socket, adress, player_id):
    try:
        stream = conn.makefile('r', encoding='utf-8')
        first_line = stream.readline()
        if not first_line:
            return
        join_data = json.loads(first_line)
        if join_data.get("type") != "join":
            return

        player = {
            "id": player_id, 
            "x": int(join_data.get("x", 0)), 
            "y": int(join_data.get("y", 0)), 
            "r": int(join_data.get("r", 0)), 
            "name": str(join_data.get("name", "Player")),
            "skin": str(join_data.get("skin"))
                        
        }

        with players_lock:
            players[conn] = player

        send_json(conn, {"type": "welcome", "id": player_id})
        broadcast_data()

        for line in stream:
            if not line:
                break
            try:
                update = json.loads(line)
            except:
                continue
            if update.get("type") != "update":
                continue

            with players_lock:
                if conn not in players:
                    break

                current = players[conn]
                current["x"] = int(update.get("x", current["x"]))
                current["y"] = int(update.get("y", current["y"]))
                current["r"] = int(update.get("r", current["r"]))

                eliminated = None
                for conn2, data2 in list(players.items()):
                    if conn2 == conn:
                        continue
                    dist = (
                        (current["x"] - data2["x"]) ** 2 +
                        (current["y"] - data2["y"]) ** 2
                    ) ** 0.5

                    if dist < current["r"] + data2["r"] and current["r"] > data2["r"] * 1.1:
                        current["r"] += int(data2["r"] * 0.5)
                        eliminated = conn2
                        break

                if eliminated is not None:
                    try:
                        send_json(eliminated, {"type": "lose"})
                    except:
                        pass

                    players.pop(eliminated, None)
    except:
        remove_player(conn)
        try:
            conn.close()
        except:
            pass
    broadcast_data()

print("Server is running")

while True:
    conn, addr = serv_sock.accept()
    next_id += 1
    threading.Thread(target=handle_data, args=(conn, addr, next_id), daemon=True).start()