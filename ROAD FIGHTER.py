"""
Road Racer v2 - 10 Niveles
Requiere: pip install pygame
Ejecutar: python road_racer_v2.py
Controles: Flechas ← → ↑ ↓  (o A/D/W/S)
"""

import pygame
import random
import sys

pygame.init()

W, H = 420, 660
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("🏎 Road Racer — 10 Niveles")
clock = pygame.time.Clock()
FPS = 40

# ─── Colores ──────────────────────────────────────────────────
BLACK       = (0,   0,   0)
WHITE       = (255, 255, 255)
ROAD_COLOR  = (90,  90,  90)
GRASS       = (45,  90,  30)
DARK_GRASS  = (30,  65,  20)
YELLOW      = (240, 224, 64)
DARK_YELLOW = (180, 160, 0)
RED         = (220, 50,  50)
DARK_RED    = (150, 20,  20)
BLUE        = (50,  130, 220)
DARK_BLUE   = (30,  80,  160)
GREEN_CAR   = (46,  200, 110)
DARK_GREEN  = (25,  140, 70)
ORANGE      = (230, 120, 30)
DARK_ORANGE = (180, 80,  10)
PURPLE      = (150, 80,  200)
DARK_PURPLE = (100, 40,  150)
TEAL        = (30,  180, 160)
DARK_TEAL   = (15,  120, 110)
WINDSHIELD  = (170, 220, 255)
FUEL_GREEN  = (0,   190, 60)
FUEL_LIGHT  = (0,   255, 80)
SHIELD_BLUE = (0,   150, 255)
HUD_BG      = (10,  10,  30)
CYAN        = (0,   220, 255)
GOLD        = (255, 200, 0)
PINK        = (255, 100, 180)

# ─── Geometría ───────────────────────────────────────────────
ROAD_LEFT  = 60
ROAD_RIGHT = 360
ROAD_W     = ROAD_RIGHT - ROAD_LEFT
LANE_W     = ROAD_W // 3
LANES_X    = [ROAD_LEFT + LANE_W*i + LANE_W//2 for i in range(3)]
HUD_H      = 52
PLAY_TOP   = HUD_H
PLAY_BOT   = H - 42
PLAY_H     = PLAY_BOT - PLAY_TOP

ROWS_Y = [
    PLAY_TOP + PLAY_H * 1 // 4,
    PLAY_TOP + PLAY_H * 2 // 4,
    PLAY_TOP + PLAY_H * 3 // 4,
]

# ─── Fuentes ──────────────────────────────────────────────────
font_big   = pygame.font.SysFont("couriernew", 30, bold=True)
font_med   = pygame.font.SysFont("couriernew", 19, bold=True)
font_small = pygame.font.SysFont("couriernew", 14)
font_hud   = pygame.font.SysFont("couriernew", 16, bold=True)
font_tip   = pygame.font.SysFont("couriernew", 12)
font_tiny  = pygame.font.SysFont("couriernew", 11)

CAR_COLORS = [
    (RED,       DARK_RED),
    (BLUE,      DARK_BLUE),
    (GREEN_CAR, DARK_GREEN),
    (PURPLE,    DARK_PURPLE),
    (TEAL,      DARK_TEAL),
]

# ─── 10 NIVELES ──────────────────────────────────────────────
# Cada nivel es INDEPENDIENTE: la meta es la cantidad de puntos
# que debes acumular DENTRO de ese nivel (el contador se reinicia).
# speed       : velocidad base al inicio del nivel
# speed_boost : velocidad extra que se suma al llegar al 100% de la meta
# drain       : combustible perdido por frame
# rate        : frames entre spawns de enemigos (menos = más frecuente)
# truck       : probabilidad de que el enemigo sea camión
# fuel_int    : cada cuántos frames aparece gasolina
# heart_int   : cada cuántos frames puede aparecer corazón (0 = nunca)
# shield_int  : cada cuántos frames puede aparecer escudo (0 = nunca)
# meta        : puntos a alcanzar DENTRO del nivel para pasarlo
# title       : nombre/descripción del nivel

LEVEL_DATA = {
    1:  dict(meta=600,  title="Calentando motores",    speed=3.2, speed_boost=0.8,  drain=0.050, rate=72, truck=0.08, fuel_int=190, heart_int=600, shield_int=900),
    2:  dict(meta=700,  title="Entrando al ritmo",     speed=3.7, speed_boost=1.0,  drain=0.055, rate=64, truck=0.11, fuel_int=180, heart_int=560, shield_int=860),
    3:  dict(meta=800,  title="Tráfico moderado",      speed=4.2, speed_boost=1.2,  drain=0.062, rate=56, truck=0.14, fuel_int=170, heart_int=520, shield_int=820),
    4:  dict(meta=900,  title="Autopista peligrosa",   speed=4.7, speed_boost=1.4,  drain=0.070, rate=48, truck=0.17, fuel_int=160, heart_int=500, shield_int=790),
    5:  dict(meta=1000, title="Zona de tormenta",      speed=5.2, speed_boost=1.6,  drain=0.078, rate=42, truck=0.20, fuel_int=155, heart_int=480, shield_int=760),
    6:  dict(meta=1100, title="Carretera al límite",   speed=5.7, speed_boost=1.8,  drain=0.086, rate=36, truck=0.24, fuel_int=148, heart_int=460, shield_int=730),
    7:  dict(meta=1200, title="El caos comienza",      speed=6.3, speed_boost=2.0,  drain=0.095, rate=30, truck=0.28, fuel_int=140, heart_int=440, shield_int=700),
    8:  dict(meta=1350, title="Velocidad extrema",     speed=6.9, speed_boost=2.2,  drain=0.105, rate=24, truck=0.32, fuel_int=132, heart_int=420, shield_int=670),
    9:  dict(meta=1500, title="Infierno sobre ruedas", speed=7.6, speed_boost=2.5,  drain=0.116, rate=19, truck=0.37, fuel_int=124, heart_int=400, shield_int=640),
    10: dict(meta=1800, title="¡MODO LEYENDA!",        speed=8.4, speed_boost=3.0,  drain=0.130, rate=14, truck=0.44, fuel_int=115, heart_int=380, shield_int=600),
}
MAX_LEVEL = 10

# ─── Colores temáticos por nivel ─────────────────────────────
LEVEL_COLORS = {
    1:  (100, 200, 100),   # verde suave
    2:  (80,  200, 160),
    3:  (60,  180, 220),
    4:  (80,  140, 255),
    5:  (140, 100, 255),
    6:  (200, 80,  220),
    7:  (255, 80,  160),
    8:  (255, 100, 60),
    9:  (255, 50,  50),
    10: (255, 210, 0),     # dorado
}

# ─── Helpers de dibujo ───────────────────────────────────────
def rr(surf, color, rect, radius=6):
    pygame.draw.rect(surf, color, rect, border_radius=radius)

def draw_player_car(surf, x, y):
    w, h = 28, 48
    l, t = int(x)-w//2, int(y)-h//2
    rr(surf, YELLOW,      (l, t, w, h), 5)
    rr(surf, DARK_YELLOW, (l+3, t+6, w-6, 14), 3)
    pygame.draw.rect(surf, WINDSHIELD, (l+4, t+7, (w-8)//2-1, 11))
    pygame.draw.rect(surf, WINDSHIELD, (l+4+(w-8)//2+1, t+7, (w-8)//2-1, 11))
    pygame.draw.rect(surf, (255,30,0), (l+2, t+h-10, 7, 7))
    pygame.draw.rect(surf, (255,30,0), (l+w-9, t+h-10, 7, 7))
    for wx, wy in [(l-4,t+7),(l+w-1,t+7),(l-4,t+h-19),(l+w-1,t+h-19)]:
        pygame.draw.rect(surf, BLACK, (wx, wy, 5, 12))
    pts = [(x-5,t+h),(x,t+h+10),(x+5,t+h)]
    pygame.draw.polygon(surf, ORANGE, pts)

def draw_enemy_car(surf, x, y, c1, c2):
    w, h = 28, 48
    l, t = int(x)-w//2, int(y)-h//2
    rr(surf, c1, (l, t, w, h), 5)
    rr(surf, c2, (l+3, t+h-20, w-6, 14), 3)
    pygame.draw.rect(surf, WINDSHIELD, (l+4, t+h-19, (w-8)//2-1, 11))
    pygame.draw.rect(surf, WINDSHIELD, (l+4+(w-8)//2+1, t+h-19, (w-8)//2-1, 11))
    pygame.draw.rect(surf, (255,255,60), (l+2, t+2, 7, 7))
    pygame.draw.rect(surf, (255,255,60), (l+w-9, t+2, 7, 7))
    for wx, wy in [(l-4,t+7),(l+w-1,t+7),(l-4,t+h-19),(l+w-1,t+h-19)]:
        pygame.draw.rect(surf, BLACK, (wx, wy, 5, 12))

def draw_truck(surf, x, y):
    w, h = 36, 68
    l, t = int(x)-w//2, int(y)-h//2
    rr(surf, ORANGE,      (l, t, w, h), 4)
    rr(surf, DARK_ORANGE, (l+2, t+2, w-4, 22), 3)
    pygame.draw.rect(surf, WINDSHIELD, (l+3, t+3, (w-6)//2-1, 17))
    pygame.draw.rect(surf, WINDSHIELD, (l+3+(w-6)//2+1, t+3, (w-6)//2-1, 17))
    pygame.draw.rect(surf, (255,255,60), (l+2, t+2, 6, 6))
    pygame.draw.rect(surf, (255,255,60), (l+w-8, t+2, 6, 6))
    for wx, wy in [(l-4,t+8),(l+w-1,t+8),(l-4,t+h-22),(l+w-1,t+h-22)]:
        pygame.draw.rect(surf, BLACK, (wx, wy, 5, 14))

def draw_fuel_pickup(surf, x, y):
    rr(surf, FUEL_GREEN, (int(x)-13, int(y)-22, 26, 36), 5)
    rr(surf, FUEL_LIGHT, (int(x)-10, int(y)-19, 20, 10), 3)
    lbl = font_tip.render("FUEL", True, WHITE)
    surf.blit(lbl, (int(x)-lbl.get_width()//2, int(y)+2))
    tip = font_tiny.render("+35% gas", True, FUEL_GREEN)
    surf.blit(tip, (int(x)-tip.get_width()//2, int(y)+22))

def draw_heart_pickup(surf, x, y):
    cx, cy = int(x), int(y)
    pygame.draw.circle(surf, RED, (cx-7, cy-4), 7)
    pygame.draw.circle(surf, RED, (cx+7, cy-4), 7)
    pygame.draw.polygon(surf, RED, [(cx-15,cy+2),(cx,cy+16),(cx+15,cy+2)])
    tip = font_tiny.render("+1 vida", True, PINK)
    surf.blit(tip, (cx-tip.get_width()//2, cy+19))

def draw_shield_pickup(surf, x, y):
    cx, cy = int(x), int(y)
    pygame.draw.circle(surf, SHIELD_BLUE, (cx, cy-6), 16)
    pygame.draw.rect(surf, SHIELD_BLUE, (cx-16, cy-6, 32, 18))
    pygame.draw.polygon(surf, (0,80,200), [(cx-16,cy+12),(cx,cy+26),(cx+16,cy+12)])
    pygame.draw.line(surf, WHITE, (cx-10,cy+2),(cx+10,cy+2), 3)
    pygame.draw.line(surf, WHITE, (cx,cy-10),(cx,cy+8), 3)
    tip = font_tiny.render("ESCUDO 5s", True, SHIELD_BLUE)
    surf.blit(tip, (cx-tip.get_width()//2, cy+30))

def draw_tree(surf, x, y):
    pygame.draw.rect(surf, (80,50,20), (x-3, y+8, 6, 18))
    pygame.draw.circle(surf, DARK_GRASS, (x, y), 16)
    pygame.draw.circle(surf, GRASS, (x, y-3), 13)

def draw_road(surf, road_off, dash_off, level=1):
    # Pasto con tinte según nivel
    lc = LEVEL_COLORS.get(level, GRASS)
    grass_col = (
        max(0,min(255, GRASS[0]//2 + lc[0]//4)),
        max(0,min(255, GRASS[1]//2 + lc[1]//4)),
        max(0,min(255, GRASS[2]//2 + lc[2]//4)),
    )
    surf.fill(grass_col)
    pygame.draw.rect(surf, ROAD_COLOR, (ROAD_LEFT, 0, ROAD_W, H))
    pygame.draw.rect(surf, (140,140,140), (ROAD_LEFT, 0, 8, H))
    pygame.draw.rect(surf, (140,140,140), (ROAD_RIGHT-8, 0, 8, H))
    dash_len, gap_len = 28, 18
    cycle = dash_len + gap_len
    for i in range(1, 3):
        lx = ROAD_LEFT + LANE_W * i
        offset = int(dash_off) % cycle
        y = -offset
        while y < H:
            y1, y2 = max(0, y), min(H, y+dash_len)
            if y2 > y1:
                pygame.draw.line(surf, WHITE, (lx, y1), (lx, y2), 2)
            y += cycle
    pygame.draw.line(surf, WHITE, (ROAD_LEFT,0),(ROAD_LEFT,H),3)
    pygame.draw.line(surf, WHITE, (ROAD_RIGHT,0),(ROAD_RIGHT,H),3)
    step = 130
    tree_off = int(road_off) % step
    for y in range(-tree_off, H+step, step):
        draw_tree(surf, 28, y)
        draw_tree(surf, W-28, y)

def draw_explosion(surf, x, y, t, max_t=24):
    if t >= max_t: return
    alpha  = int(255*(1-t/max_t))
    radius = int(10+t*3.5)
    es = pygame.Surface((radius*2+2, radius*2+2), pygame.SRCALPHA)
    for r, col in [(radius,(255,68,0,alpha//3)),(radius*2//3,(255,200,0,alpha//2)),(radius//3,(255,255,255,alpha))]:
        pygame.draw.circle(es, col, (radius+1,radius+1), r)
    surf.blit(es, (int(x)-radius-1, int(y)-radius-1))

def draw_hud(surf, level_score, lives, fuel, speed, level, meta, shield_frames=0, total_score=0):
    lc = LEVEL_COLORS.get(level, CYAN)
    pygame.draw.rect(surf, HUD_BG, (0, 0, W, HUD_H))
    pygame.draw.line(surf, lc, (0, HUD_H), (W, HUD_H), 2)

    # Score del nivel
    sc = font_hud.render(f"PTS {level_score:04d}/{meta}", True, YELLOW)
    surf.blit(sc, (8, 6))

    # Vidas (corazones)
    hx = W//2 - 28
    for i in range(3):
        col = RED if i < lives else (50,15,15)
        pygame.draw.circle(surf, col, (hx+i*22-5, 20), 6)
        pygame.draw.circle(surf, col, (hx+i*22+5, 20), 6)
        pygame.draw.polygon(surf, col, [(hx+i*22-11,22),(hx+i*22,32),(hx+i*22+11,22)])

    # Nivel y título
    lv = font_hud.render(f"LVL {level}", True, lc)
    surf.blit(lv, (W - lv.get_width() - 8, 5))
    sp = font_tiny.render(f"{speed:.1f} km/h", True, (150,200,255))
    surf.blit(sp, (W - sp.get_width() - 8, 26))

    # Escudo activo
    if shield_frames > 0:
        sh = font_hud.render(f"SHIELD {shield_frames//FPS+1}s", True, SHIELD_BLUE)
        surf.blit(sh, (8, 30))

    # ── Barra de progreso del nivel (encima del fuel)
    bx, by_meta = ROAD_LEFT, PLAY_BOT + 4
    bw = ROAD_W
    progress = min(1.0, level_score / meta)
    pygame.draw.rect(surf, (20,20,20), (bx, by_meta, bw, 11))
    pygame.draw.rect(surf, lc, (bx, by_meta, int(bw*progress), 11))
    pygame.draw.rect(surf, lc, (bx, by_meta, bw, 11), 1)
    pm = font_tiny.render(f"META DEL NIVEL  {int(progress*100)}%", True, lc)
    surf.blit(pm, (bx+bw//2-pm.get_width()//2, by_meta-13))

    # ── Barra de combustible (debajo)
    by_fuel = by_meta + 15
    fc = FUEL_GREEN if fuel > 40 else (255,170,0) if fuel > 20 else (255,40,0)
    pygame.draw.rect(surf, (20,20,20), (bx, by_fuel, bw, 11))
    pygame.draw.rect(surf, fc, (bx, by_fuel, int(bw*fuel/100), 11))
    pygame.draw.rect(surf, WHITE, (bx, by_fuel, bw, 11), 1)
    fl = font_tiny.render(f"GASOLINA  {int(fuel)}%", True, WHITE)
    surf.blit(fl, (bx+bw//2-fl.get_width()//2, by_fuel-13))

# ─── Clases de entidades ─────────────────────────────────────
class Enemy:
    def __init__(self, speed, truck_chance=0.18):
        self.lane     = random.randint(0, 2)
        self.x        = float(LANES_X[self.lane])
        self.y        = float(PLAY_TOP) - 80.0
        self.is_truck = random.random() < truck_chance
        self.color    = random.choice(CAR_COLORS)
        self.w = 36 if self.is_truck else 28
        self.h = 68 if self.is_truck else 48

    def update(self, speed): self.y += speed + 1.5
    def draw(self, surf):
        if self.is_truck: draw_truck(surf, self.x, self.y)
        else: draw_enemy_car(surf, self.x, self.y, self.color[0], self.color[1])
    def off_screen(self): return self.y > PLAY_BOT + 80
    def collides(self, px, py, pw, ph, margin=6):
        return abs(px-self.x) < (pw+self.w)/2-margin and abs(py-self.y) < (ph+self.h)/2-margin

class FuelPickup:
    w = h = 26
    def __init__(self):
        self.x = float(LANES_X[random.randint(0,2)]); self.y = float(PLAY_TOP)-50.0
    def update(self, speed): self.y += speed
    def draw(self, surf): draw_fuel_pickup(surf, self.x, self.y)
    def off_screen(self): return self.y > PLAY_BOT + 60
    def collides(self, px, py, pw, ph, m=5):
        return abs(px-self.x)<(pw+self.w)/2-m and abs(py-self.y)<(ph+self.h)/2-m

class HeartPickup:
    w = h = 30
    def __init__(self):
        self.x = float(LANES_X[random.randint(0,2)]); self.y = float(PLAY_TOP)-50.0
    def update(self, speed): self.y += speed
    def draw(self, surf): draw_heart_pickup(surf, self.x, self.y)
    def off_screen(self): return self.y > PLAY_BOT + 60
    def collides(self, px, py, pw, ph, m=5):
        return abs(px-self.x)<(pw+self.w)/2-m and abs(py-self.y)<(ph+self.h)/2-m

class ShieldPickup:
    w = h = 32
    def __init__(self):
        self.x = float(LANES_X[random.randint(0,2)]); self.y = float(PLAY_TOP)-50.0
    def update(self, speed): self.y += speed
    def draw(self, surf): draw_shield_pickup(surf, self.x, self.y)
    def off_screen(self): return self.y > PLAY_BOT + 60
    def collides(self, px, py, pw, ph, m=5):
        return abs(px-self.x)<(pw+self.w)/2-m and abs(py-self.y)<(ph+self.h)/2-m

# ─── Clase principal del juego ───────────────────────────────
class Game:
    def __init__(self, start_level=1, start_lives=3, start_total=0):
        self.level        = start_level
        self.lives        = start_lives
        self.total_score  = start_total
        self._reset_level()

    def _reset_level(self):
        self.col = 1; self.row = 2
        self.px  = float(LANES_X[1]); self.py = float(ROWS_Y[2])
        self.tx  = self.px;           self.ty = self.py
        self.pw, self.ph = 28, 48

        self.fuel          = 100.0
        self.level_score   = 0
        self.frame         = 0
        self.road_off      = 0.0; self.dash_off = 0.0

        self.enemies = []; self.fuels = []; self.hearts = []; self.shields = []
        self.explosion    = None
        self.invincible   = 0
        self.shield_frames= 0

        self.held       = {d: False for d in ("left","right","up","down")}
        self.move_timer = 0
        self.REPEAT_START = 18; self.REPEAT_RATE = 14

        p = LEVEL_DATA[self.level]
        self.speed = p["speed"]

    def _params(self):
        return LEVEL_DATA[self.level]

    def try_move(self, dc, dr):
        nc = self.col + dc; nr = self.row + dr
        if 0 <= nc <= 2: self.col = nc; self.tx = float(LANES_X[nc])
        if 0 <= nr <= 2: self.row = nr; self.ty = float(ROWS_Y[nr])

    def handle_held(self):
        if any(self.held.values()):
            self.move_timer += 1
            elapsed = self.move_timer - self.REPEAT_START
            if elapsed >= 0 and elapsed % self.REPEAT_RATE == 0:
                dc = -1 if self.held["left"] else 1 if self.held["right"] else 0
                dr = -1 if self.held["up"]   else 1 if self.held["down"]  else 0
                self.try_move(dc, dr)
        else:
            self.move_timer = 0

    def update(self):
        self.frame += 1
        p = self._params()

        # Velocidad sube progresivamente dentro del nivel
        progress = min(1.0, self.level_score / p["meta"])
        self.speed = p["speed"] + progress * p["speed_boost"]

        self.road_off = (self.road_off + self.speed) % 130
        self.dash_off = (self.dash_off + self.speed) % 500

        # Combustible
        self.fuel -= p["drain"]
        if self.fuel <= 0:
            return "fuel"

        self.level_score  += 1
        self.total_score  += 1

        # ¿Meta alcanzada?
        if self.level_score >= p["meta"]:
            return "level_clear"

        # Suavizado de movimiento
        for attr, tattr in (("px","tx"),("py","ty")):
            cur = getattr(self, attr); tgt = getattr(self, tattr)
            d = tgt - cur
            setattr(self, attr, tgt if abs(d) < 0.5 else cur + d*0.18)

        self.handle_held()
        if self.shield_frames > 0: self.shield_frames -= 1
        if self.invincible   > 0:  self.invincible    -= 1

        # Spawn
        rate = max(p["rate"], 12)
        if self.frame % rate == 0:
            self.enemies.append(Enemy(self.speed, p["truck"]))
        if self.frame % p["fuel_int"] == 0:
            self.fuels.append(FuelPickup())
        if p["heart_int"] and self.frame % p["heart_int"] == 0 and self.lives < 3:
            self.hearts.append(HeartPickup())
        if p["shield_int"] and self.frame % p["shield_int"] == 0 and self.shield_frames == 0:
            self.shields.append(ShieldPickup())

        # Mover y limpiar
        for lst in (self.enemies, self.fuels, self.hearts, self.shields):
            for obj in lst: obj.update(self.speed)
        self.enemies = [e for e in self.enemies if not e.off_screen()]
        self.fuels   = [f for f in self.fuels   if not f.off_screen()]
        self.hearts  = [h for h in self.hearts  if not h.off_screen()]
        self.shields = [s for s in self.shields if not s.off_screen()]

        # Colisiones con enemigos
        if self.invincible == 0 and self.shield_frames == 0:
            for e in self.enemies:
                if e.collides(self.px, self.py, self.pw, self.ph):
                    self.explosion = [self.px, self.py, 0]
                    self.lives    -= 1
                    self.invincible = 90
                    if self.lives <= 0:
                        return "crash"
                    break

        # Recoger items
        def collect(lst, action):
            kept = []
            for obj in lst:
                if obj.collides(self.px, self.py, self.pw, self.ph): action(obj)
                else: kept.append(obj)
            return kept

        self.fuels   = collect(self.fuels,   lambda _: setattr(self, "fuel",          min(100, self.fuel+35)))
        self.hearts  = collect(self.hearts,  lambda _: setattr(self, "lives",         min(3,   self.lives+1)))
        self.shields = collect(self.shields, lambda _: setattr(self, "shield_frames", 200))

        if self.explosion:
            self.explosion[2] += 1
            if self.explosion[2] >= 24: self.explosion = None

        return None

    def draw(self, surf):
        draw_road(surf, self.road_off, self.dash_off, self.level)
        for f in self.fuels:   f.draw(surf)
        for h in self.hearts:  h.draw(surf)
        for s in self.shields: s.draw(surf)
        for e in self.enemies: e.draw(surf)

        # Escudo aura
        if self.shield_frames > 0:
            aura = pygame.Surface((60,70), pygame.SRCALPHA)
            a    = 70 + int(30*abs(pygame.time.get_ticks()%500-250)/250)
            pygame.draw.ellipse(aura, (0,150,255,a), (5,5,50,60))
            surf.blit(aura, (int(self.px)-30, int(self.py)-35))

        blink = self.invincible > 0 and (self.invincible//7)%2 == 0
        if not blink:
            draw_player_car(surf, self.px, self.py)

        if self.explosion:
            draw_explosion(surf, self.explosion[0], self.explosion[1], self.explosion[2])

        # Leyenda power-ups (lateral derecho)
        items = [("♥ +vida", RED),("⛽ +gas", FUEL_GREEN),("🛡 escudo", SHIELD_BLUE)]
        for i,(txt,col) in enumerate(items):
            s = font_tiny.render(txt, True, col)
            surf.blit(s, (W-s.get_width()-4, PLAY_TOP+8+i*16))

        draw_hud(surf, self.level_score, self.lives, self.fuel,
                 self.speed, self.level, self._params()["meta"],
                 self.shield_frames, self.total_score)

# ─── Pantalla: MENÚ PRINCIPAL ────────────────────────────────
def draw_menu(surf, selected_level, high_score):
    surf.fill((5, 8, 22))

    # Título
    title = font_big.render("🏎  ROAD RACER", True, YELLOW)
    surf.blit(title, (W//2-title.get_width()//2, 18))
    sub = font_tiny.render("10 Niveles — Dificultad Progresiva", True, (140,140,140))
    surf.blit(sub, (W//2-sub.get_width()//2, 54))
    pygame.draw.line(surf, YELLOW, (30, 72), (W-30, 72), 1)

    # Selector de nivel (2 filas × 5)
    sel_lbl = font_small.render("ELIGE NIVEL DE INICIO:", True, CYAN)
    surf.blit(sel_lbl, (W//2-sel_lbl.get_width()//2, 80))

    btn_rects = []
    for lvl in range(1, MAX_LEVEL+1):
        row_i = (lvl-1) // 5
        col_i = (lvl-1) % 5
        bw, bh = 72, 34
        bx = 14 + col_i * (bw+4)
        by = 102 + row_i * (bh+6)
        lc = LEVEL_COLORS[lvl]
        bg  = lc if lvl == selected_level else (25,25,50)
        bdr = lc
        rr(surf, bg,  (bx, by, bw, bh), 6)
        pygame.draw.rect(surf, bdr, (bx, by, bw, bh), 2, border_radius=6)
        lt = font_small.render(f"LVL {lvl}", True, BLACK if lvl==selected_level else WHITE)
        surf.blit(lt, (bx+bw//2-lt.get_width()//2, by+bh//2-lt.get_height()//2))
        btn_rects.append((lvl, pygame.Rect(bx, by, bw, bh)))

    # Info nivel seleccionado
    ld = LEVEL_DATA[selected_level]
    lc = LEVEL_COLORS[selected_level]
    iy = 184
    rr(surf, (18,18,44), (20, iy, W-40, 86), 8)
    pygame.draw.rect(surf, lc, (20, iy, W-40, 86), 2, border_radius=8)
    t1 = font_med.render(f"Nivel {selected_level}: {ld['title']}", True, lc)
    surf.blit(t1, (W//2-t1.get_width()//2, iy+6))
    meta_txt = font_small.render(f"Meta: {ld['meta']} puntos", True, GOLD)
    surf.blit(meta_txt, (W//2-meta_txt.get_width()//2, iy+30))
    enemies_label = "Extremos" if ld["rate"]<20 else "Muchos" if ld["rate"]<35 else "Moderados" if ld["rate"]<55 else "Pocos"
    t2 = font_tiny.render(f"Velocidad {ld['speed']} | Enemigos: {enemies_label} | Gas: {'Alto' if ld['drain']>0.10 else 'Medio' if ld['drain']>0.07 else 'Bajo'}", True, (170,170,170))
    surf.blit(t2, (W//2-t2.get_width()//2, iy+52))
    t3 = font_tiny.render(f"Camiones: {int(ld['truck']*100)}% del tráfico", True, (130,130,130))
    surf.blit(t3, (W//2-t3.get_width()//2, iy+68))

    pygame.draw.line(surf, (50,50,70), (30, 278), (W-30, 278), 1)

    # Controles
    ctrl_y = 286
    ct = font_small.render("CONTROLES", True, CYAN)
    surf.blit(ct, (W//2-ct.get_width()//2, ctrl_y))
    for i,(k,d) in enumerate([("← → / A D","Cambiar carril"),("↑ ↓ / W S","Moverse adelante/atrás"),("ESC","Pausa/Menú")]):
        ky = ctrl_y+20+i*18
        surf.blit(font_tiny.render(k, True, YELLOW), (60, ky))
        surf.blit(font_tiny.render(d, True, (170,170,170)), (195, ky))

    pygame.draw.line(surf, (50,50,70), (30, 352), (W-30, 352), 1)

    # Power-ups
    pu_y = 358
    pt = font_small.render("POWER-UPS", True, CYAN)
    surf.blit(pt, (W//2-pt.get_width()//2, pu_y))
    for i,(icon,col,desc) in enumerate([("♥ CORAZÓN",RED,"+1 vida (máx 3)"),("⛽ GASOLINA",FUEL_GREEN,"+35% de gasolina"),("🛡 ESCUDO",SHIELD_BLUE,"5 seg invencible")]):
        py2 = pu_y+20+i*18
        surf.blit(font_tiny.render(icon, True, col),  (60,  py2))
        surf.blit(font_tiny.render(desc, True, (170,170,170)), (195, py2))

    pygame.draw.line(surf, (50,50,70), (30, 428), (W-30, 428), 1)

    # High score y puntaje total
    if high_score > 0:
        hs = font_small.render(f"MEJOR PUNTAJE TOTAL: {high_score:06d}", True, GOLD)
        surf.blit(hs, (W//2-hs.get_width()//2, 436))

    # Botón jugar
    bw2, bh2 = 230, 44
    bx2 = W//2-bw2//2
    by2 = H - 58
    rr(surf, YELLOW, (bx2, by2, bw2, bh2), 10)
    bt = font_med.render("¡ JUGAR !   [ENTER]", True, BLACK)
    surf.blit(bt, (bx2+bw2//2-bt.get_width()//2, by2+bh2//2-bt.get_height()//2))
    play_btn = pygame.Rect(bx2, by2, bw2, bh2)
    return play_btn, btn_rects

# ─── Pantalla: NIVEL COMPLETADO ──────────────────────────────
def draw_level_clear(surf, level, level_score, total_score, next_level):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((5, 5, 20, 215))
    surf.blit(overlay, (0,0))

    lc = LEVEL_COLORS.get(level, CYAN)
    t = font_big.render(f"¡NIVEL {level} SUPERADO!", True, lc)
    surf.blit(t, (W//2-t.get_width()//2, H//2-150))

    ld = LEVEL_DATA[level]
    lines = [
        (f"Meta: {ld['meta']} pts  ✓", GOLD,  font_med),
        (f"Puntos en este nivel: {level_score}", WHITE, font_small),
        (f"Puntaje total: {total_score}", CYAN, font_small),
    ]
    if next_level <= MAX_LEVEL:
        nd = LEVEL_DATA[next_level]
        lines.append(("", WHITE, font_small))
        lines.append((f"Siguiente → LVL {next_level}: {nd['title']}", LEVEL_COLORS[next_level], font_med))
        lines.append((f"Meta: {nd['meta']} pts", GOLD, font_small))

    for i,(text,col,fnt) in enumerate(lines):
        if text:
            s = fnt.render(text, True, col)
            surf.blit(s, (W//2-s.get_width()//2, H//2-80+i*28))

    # Botón continuar
    if next_level <= MAX_LEVEL:
        bw, bh = 240, 44
        bx, by = W//2-bw//2, H//2+120
        rr(surf, lc, (bx, by, bw, bh), 10)
        bt = font_med.render("CONTINUAR  [ENTER]", True, BLACK)
        surf.blit(bt, (bx+bw//2-bt.get_width()//2, by+bh//2-bt.get_height()//2))
        return pygame.Rect(bx, by, bw, bh)
    else:
        bw, bh = 240, 44
        bx, by = W//2-bw//2, H//2+120
        rr(surf, GOLD, (bx, by, bw, bh), 10)
        bt = font_med.render("¡VER PUNTAJE!", True, BLACK)
        surf.blit(bt, (bx+bw//2-bt.get_width()//2, by+bh//2-bt.get_height()//2))
        return pygame.Rect(bx, by, bw, bh)

# ─── Pantalla: GAME OVER / VICTORIA ──────────────────────────
def draw_gameover(surf, level, level_score, total_score, reason, high_score, win=False):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((5, 5, 20, 220))
    surf.blit(overlay, (0,0))

    tcol  = GOLD if win else RED
    ttext = "¡LEYENDA TOTAL!" if win else "GAME OVER"
    t = font_big.render(ttext, True, tcol)
    surf.blit(t, (W//2-t.get_width()//2, H//2-140))

    lines = [
        (f"Llegaste al nivel {level}", LEVEL_COLORS.get(level, CYAN), font_med),
        (f"Puntos en nivel: {level_score}", WHITE, font_small),
        (f"Puntaje total: {total_score}", CYAN, font_small),
        (reason, (190,190,190), font_small),
    ]
    if total_score >= high_score and total_score > 0:
        lines.append(("★ NUEVO RÉCORD ★", GOLD, font_med))

    for i,(text,col,fnt) in enumerate(lines):
        s = fnt.render(text, True, col)
        surf.blit(s, (W//2-s.get_width()//2, H//2-70+i*30))

    # Botón reintentar
    bw, bh = 220, 44
    bx, by = W//2-bw//2, H//2+90
    rr(surf, YELLOW, (bx, by, bw, bh), 10)
    bt = font_med.render("REINTENTAR  [ENTER]", True, BLACK)
    surf.blit(bt, (bx+bw//2-bt.get_width()//2, by+bh//2-bt.get_height()//2))
    retry_btn = pygame.Rect(bx, by, bw, bh)

    # Botón menú
    mbw, mbh = 170, 36
    mbx, mby = W//2-mbw//2, by+bh+10
    rr(surf, (30,30,60), (mbx, mby, mbw, mbh), 8)
    pygame.draw.rect(surf, CYAN, (mbx, mby, mbw, mbh), 2, border_radius=8)
    mt = font_small.render("Ir al Menú  [ESC]", True, WHITE)
    surf.blit(mt, (mbx+mbw//2-mt.get_width()//2, mby+mbh//2-mt.get_height()//2))
    menu_btn = pygame.Rect(mbx, mby, mbw, mbh)

    return retry_btn, menu_btn

# ─── MAIN ─────────────────────────────────────────────────────
def main():
    selected_level = 1
    high_score     = 0

    game       = Game(selected_level)
    state      = "menu"   # menu | playing | level_clear | gameover
    reason     = ""
    win        = False

    play_btn   = None
    lvl_btns   = []
    cont_btn   = None
    retry_btn  = None
    menu_btn   = None

    while True:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if state == "playing":
                    if event.key in (pygame.K_LEFT,  pygame.K_a): game.held["left"]  = True; game.move_timer=0; game.try_move(-1,0)
                    if event.key in (pygame.K_RIGHT, pygame.K_d): game.held["right"] = True; game.move_timer=0; game.try_move(1,0)
                    if event.key in (pygame.K_UP,    pygame.K_w): game.held["up"]    = True; game.move_timer=0; game.try_move(0,-1)
                    if event.key in (pygame.K_DOWN,  pygame.K_s): game.held["down"]  = True; game.move_timer=0; game.try_move(0,1)
                    if event.key == pygame.K_ESCAPE: state = "menu"

                elif state == "level_clear":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        nl = game.level + 1
                        if nl <= MAX_LEVEL:
                            game = Game(nl, game.lives, game.total_score)
                            state = "playing"
                        else:
                            win = True; state = "gameover"; reason = "¡Completaste los 10 niveles!"

                elif state in ("menu", "gameover"):
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        game = Game(selected_level)
                        state = "playing"; win = False; reason = ""
                    if event.key == pygame.K_ESCAPE and state == "gameover":
                        state = "menu"

            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_LEFT,  pygame.K_a): game.held["left"]  = False
                if event.key in (pygame.K_RIGHT, pygame.K_d): game.held["right"] = False
                if event.key in (pygame.K_UP,    pygame.K_w): game.held["up"]    = False
                if event.key in (pygame.K_DOWN,  pygame.K_s): game.held["down"]  = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                mp = event.pos
                if state == "menu":
                    if play_btn and play_btn.collidepoint(mp):
                        game = Game(selected_level); state = "playing"; win = False; reason = ""
                    for lvl, rect in lvl_btns:
                        if rect.collidepoint(mp): selected_level = lvl
                elif state == "level_clear":
                    if cont_btn and cont_btn.collidepoint(mp):
                        nl = game.level + 1
                        if nl <= MAX_LEVEL:
                            game = Game(nl, game.lives, game.total_score); state = "playing"
                        else:
                            win = True; state = "gameover"; reason = "¡Completaste los 10 niveles!"
                elif state == "gameover":
                    if retry_btn and retry_btn.collidepoint(mp):
                        game = Game(selected_level); state = "playing"; win = False; reason = ""
                    if menu_btn and menu_btn.collidepoint(mp):
                        state = "menu"

        # ── Lógica ──────────────────────────────────────────
        if state == "playing":
            result = game.update()
            if result == "fuel":
                reason = "¡Te quedaste sin gasolina!"; high_score = max(high_score, game.total_score); state = "gameover"
            elif result == "crash":
                reason = "¡Demasiados choques!";       high_score = max(high_score, game.total_score); state = "gameover"
            elif result == "level_clear":
                high_score = max(high_score, game.total_score)
                if game.level >= MAX_LEVEL:
                    win = True; reason = "¡Completaste los 10 niveles!"; state = "gameover"
                else:
                    state = "level_clear"

        # ── Dibujo ──────────────────────────────────────────
        if state == "playing":
            game.draw(screen)

        elif state == "level_clear":
            game.draw(screen)
            nl = game.level + 1
            cont_btn = draw_level_clear(screen, game.level, game.level_score, game.total_score, nl)

        elif state == "gameover":
            game.draw(screen)
            retry_btn, menu_btn = draw_gameover(screen, game.level, game.level_score,
                                                game.total_score, reason, high_score, win)

        elif state == "menu":
            play_btn, lvl_btns = draw_menu(screen, selected_level, high_score)

        pygame.display.flip()

if __name__ == "__main__":
    main()