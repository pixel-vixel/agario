
from pygame import *
from random import randint, choice
import math as main_math
from launcher import AgarioLauncher
import base64
import io
import json
import pygame


win = AgarioLauncher()
win.mainloop()

name = win.name
host = win.host
port = int(win.port)

skin_bytes = None
if win.skin_path:
    with open(win.skin_path, 'rb') as skin_file:
        skin_bytes = skin_file.read()
skin_b64 = base64.b64encode(skin_bytes).decode('ascii') if skin_bytes else None

def make_skin_surface(raw, diam):
    if not raw:
        return None
    try:
        source = pygame.image.load(
            io.BytesIO(base64.b64decode(raw))
        ).convert_alpha()
        side = max(1, int(diam))
        source = pygame.transform.smoothscale(source, (side, side))
        mask = pygame.Surface((side, side), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255, 255), (side // 2, side // 2), side//2)
        source.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return source
    except:
        return None
#^ 1. Клас для кулі 
class Circle:
    def __init__(self, x, y, r, col, img=None):
        self.x = x
        self.y = y
        self.radius = r
        self.color = col
        self.skin_data = img
        self.skin_cache = None
        self.skin_cache_size = 0

    def draw(self, screen, pos, scale=1):
        diam = max(1, int(self.radius * 2 * scale))
        if self.skin_data:
            if self.skin_cache is None or self.skin_cache_size != diam:
                self.skin_cache = make_skin_surface(self.skin_data, diam)
                self.skin_cache_size = diam
            if self.skin_cache:
                screen.blit(self.skin_cache, (self.skin_cache.get_rect(center=pos)))
                return
        draw.circle(screen, self.color, (self.x, self.y), self.radius)

#^ 2. Клас для гравця 
class Player(Circle):
    def __init__(self, x, y, r, col, id, skin=None):
        super().__init__(x, y, r, col, skin)
        self.scale = 1
        self.id = id
        self.speed = 5
    #^ Рух
    def update(self):
        keys = key.get_pressed()
        if keys[K_w]: self.y -= self.speed
        if keys[K_s]: self.y += self.speed
        if keys[K_a]: self.x -= self.speed
        if keys[K_d]: self.x += self.speed
    #^ Перевіка колізій

    #^ Відображення
    def draw(self, screen):
        super().draw(screen, (W // 2, H // 2), self.scale)

food_colors = [
    "#46b050",
    "#b53838",
    "#c7be3d",
    "#39c9d4",
    "#3a30c6"
]
#^ 3. Клас для їжі 
class Food(Circle):
    def __init__(self):
        self.x = randint(-1 * MAP_W // 2, 1 * MAP_W // 2)
        self.y = randint(-1 * MAP_H // 2, 1 * MAP_H // 2)
        self.color = choice(food_colors)
        self.radius = 10
        
    def check_colision(self, player: Player):
        dx = self.x - player.x
        dy = self.y - player.y
        return main_math.hypot(dx, dy) <= self.radius + player.radius

    #^ Відображення (відносне гравця)
    def draw(self, screen, player: Player):
        pos = (
            int((self.x - player.x) * player.scale + W // 2),
            int((self.y - player.y) * player.scale + H // 2)
        )
        draw.circle(screen, self.color, pos, max(1, int(self.radius * player.scale)))

class Enemy(Circle):
    def __init__(self, data):
        super().__init__(data["x"], data["y"], data["r"], "#255836", data.get("skin"))
        self.id = data["id"]
        self.name = data.get("name", f"Enemy{self.id}")
        
    def draw(self, screen, player: Player):
        pos = (
            int((self.x - player.x) * player.scale + W // 2),
            int((self.y - player.y) * player.scale + H // 2)
        )
        super().draw(screen, pos, player.scale)

        
from socket import socket, AF_INET, SOCK_STREAM
from threading import Thread, Lock

sock = socket(AF_INET, SOCK_STREAM)
sock.connect((host, port))
sock_file = sock.makefile("r", encoding='utf-8')
handshake = {
    "type": "join",
    "name": name,
    "skin": skin_b64,
    "x": 0,
    "y": 0,
    "r": 20
}
sock.sendall((json.dumps(handshake) + "\n").encode("utf-8"))
welcome = json.loads(sock_file.readline())
if welcome.get("type") != "welcome":
    raise RuntimeError("Server did not respond correctly.")
my_id = welcome["id"]

all_players = []
players_lock = Lock()
def recv_data():
    global all_players, lose, running
    while running:
        try:
            line = sock_file.readline()
            if not line:
                break
            packet = json.loads(line)
            if packet.get("type") == "lose":
                lose = True
            elif packet.get("type") == "players":
                with players_lock:
                    all_players = packet.get("players", [])

        except:
            pass

Thread(target=recv_data, daemon=True).start()

init()

W, H = 1000, 1000
MAP_W, MAP_H = 3000, 3000
screen = display.set_mode((1000, 1000))
clock = time.Clock()
f = font.Font(None, 50)
lose = False

running = True

p = Player(0, 0, 20, "#747542", my_id, skin_b64)

foods = [Food() for _ in range(400) ]


while running:
    for e in event.get():
        if e.type == QUIT:
            running = False


    p.scale = min(1.5, 50 / p.radius)

    screen.fill("#d8d7c7")
    #* місце для відображення об'єктів
    p.draw(screen)
    for f in foods:
        f.draw(screen, p)
        if f.check_colision(p):
            p.radius += 1
            foods.remove(f)


    #* місце для апдейту об'єктів
    p.update()

    with players_lock:
        remote_players = list(all_players)
    for player_data in remote_players:
        if player_data.get("id") != my_id:
            Enemy(player_data).draw(screen, p)

    update_packet = {"type": "update",
                     "x": int(p.x),
                     "y": int(p.y),
                     "r": int(p.radius)}
    try:
        sock.sendall((json.dumps(update_packet) + "\n").encode("utf-8"))
    except:
        running = False

    if lose:
        print("You Lost!")
        running = False
    
    display.update()
    clock.tick(60)

quit()