"""화면에 이미지와 글자를 놓는다. 왼쪽 위 좌표는 (0, 0)이다."""
from pathlib import Path
import pygame as pg
from rules import FRUITS

ASSETS = Path(__file__).parent / "assets"
SIZE = (1200, 700)
INK = "#35261E"
PANEL = "#493127"
WHITE = "#FFFAEB"
SOFT = "#F1DABC"
YELLOW = "#FFDD78"
COLORS = ["#FF9E91", "#98D7FF"]
BOARD = pg.Surface(SIZE)
fonts = {}
pictures = {}
backs = []
faces = {}
background = pg.Surface(SIZE)

# 카드 한 장의 크기, 두 사람의 손패 위치와 공개 카드 위치
CARD = (222, 300)
HAND_X = [130, 1070]
PILE_X = [382, 818]
FLIP_TIME = 240


def box(x, y, w, h, color, radius=10, edge=0):
    area = pg.Rect(0, 0, w, h)
    area.center = (x, y)
    pg.draw.rect(BOARD, color, area, edge, border_radius=radius)


def put(image, x, y):
    BOARD.blit(image, image.get_rect(center=(x, y)))


def label(text, size, x, y, color=WHITE):
    if size not in fonts:
        fonts[size] = pg.font.Font(str(ASSETS / "Jua-Regular.ttf"), size)
    image = fonts[size].render(str(text), True, color)
    put(image, x, y)


# 카드 가운데를 (0, 0)으로 보고 과일 위치를 정한다.
SPOTS = {
    1: [(0, 0)],
    2: [(-42, -61), (42, 61)],
    3: [(-52, -84), (0, 0), (52, 84)],
    4: [(-48, -65), (48, -65), (-48, 65), (48, 65)],
    5: [(-52, -84), (52, -84), (0, 0), (-52, 84), (52, 84)]
}


def make_face(fruit, number):
    # 빈 카드에 과일 그림을 붙여서 앞면 한 장을 만든다.
    card = pg.Surface(CARD, pg.SRCALPHA)
    pg.draw.rect(card, WHITE, card.get_rect(), border_radius=10)
    size = [0, 162, 110, 86, 91, 83][number]
    image = pg.transform.smoothscale(pictures[fruit], (size, size))
    for dx, dy in SPOTS[number]:
        card.blit(image, image.get_rect(center=(111+dx, 150+dy)))
    return card


def setup():
    wood = pg.image.load(str(ASSETS / "table.jpg")).convert()
    # 배경만 부드럽게 만들어 과일 그림이 잘 보이게 한다.
    wood = pg.transform.smoothscale(wood, (360, 210))
    background.fill("#442D22")
    wood.set_alpha(140)
    background.blit(pg.transform.smoothscale(wood, SIZE), (0, 0))
    backs.clear()
    for filename in ["cardBack_red3.png", "cardBack_blue3.png"]:
        image = pg.image.load(str(ASSETS / filename)).convert_alpha()
        backs.append(pg.transform.smoothscale(image, CARD))
    files = {"딸기": "1f353", "바나나": "banana", "포도": "1f347",
             "수박": "1f349", "종": "1f6ce", "제목": "1f514"}
    for name, code in files.items():
        path = ASSETS / (code + ".svg")
        pictures[name] = pg.image.load_sized_svg(str(path), (168, 168)).convert_alpha()
    for fruit in FRUITS:
        for number in range(1, 6):
            faces[(fruit, number)] = make_face(fruit, number)


def banner(text, y, color=YELLOW):
    box(600, y, 454, 54, color)
    label(text, 29, 600, y, INK)


def controls():
    box(600, 651, 1200, 98, INK, 0)
    for p in range(2):
        x = [300, 900][p]
        label(f"{p+1}P", 26, x, 631, COLORS[p])
        side = ["왼쪽", "오른쪽"][p]
        label(f"{side} Ctrl   카드 내기       {side} Shift   종 치기", 23, x, 670)


def home():
    put(pg.transform.smoothscale(pictures["제목"], (65, 65)), 600, 137)
    label("할리갈리", 100, 600, 253, YELLOW)
    put(pg.transform.rotate(faces[("딸기", 3)], 9), 203, 302)
    put(pg.transform.rotate(faces[("딸기", 2)], -9), 997, 302)
    banner("SPACE     게임 시작", 374)
    label("ESC   종료", 23, 600, 455, WHITE)
    controls()


def stack(image, x, count):
    # 같은 그림을 몇 픽셀씩 올려 그리면 카드가 쌓여 보인다.
    if count == 0:
        return
    height = min(count - 1, 6)
    box(x+3, 403, 222, 300, "#291812")
    for level in range(height):
        box(x, 395-level*4, 222, 300, "#BDB3A6")
        box(x, 393-level*4, 222, 300, WHITE)
    put(image, x, 395-height*4)


def flip_card(player, pile, age, count):
    # 진행률은 0에서 시작해 1까지 커진다.
    t = age / FLIP_TIME
    x = HAND_X[player] + (PILE_X[player] - HAND_X[player]) * t
    start = 395 - min(count, 6)*4
    end = 395 - min(len(pile)-1, 6)*4
    y = start + (end-start)*t - 48 * (1 - abs(2*t - 1))
    # 가운데에서 폭을 좁히고 뒷면을 앞면으로 바꾼다.
    image = backs[player] if t < 0.5 else faces[pile[-1]]
    width = max(3, int(222 * abs(2*t - 1)))
    put(pg.transform.smoothscale(image, (width, 300)), x, y)


def table(game, now, message, accent, last_flip, last_ring, replay):
    turn = game["turn"]
    age = now - last_flip
    collecting = replay and now - last_ring >= 650
    for p in range(2):
        hand = game["hands"][p]
        pile = replay[p] if replay else game["piles"][p]
        x = HAND_X[p]
        stack(backs[p], x, len(hand))
        box(x, 114, 194, 58, COLORS[p])
        label(f"{p+1}P    {len(hand)}장", 32, x, 114, INK)
        moving = age < FLIP_TIME and p != turn and pile
        if moving:
            pile = pile[:-1]
        if pile and not collecting:
            stack(faces[pile[-1]], PILE_X[p], len(pile))
        if moving:
            flip_card(p, game["piles"][p], age, len(hand))

    bell = pictures["종"]
    if now - last_ring < 160:
        bell = pg.transform.smoothscale(bell, (168, 126))
    put(bell, 600, 460 - bell.get_height() // 2)
    # 공개된 카드가 정답을 맞힌 사람의 손패 쪽으로 이동한다.
    if collecting:
        t = (now - last_ring - 650) / 400
        for p in range(2):
            if replay[p]:
                x = PILE_X[p] + (HAND_X[turn] - PILE_X[p]) * t
                image = faces[replay[p][-1]] if t < 0.5 else backs[turn]
                put(image, x, 395 - 24*t)

    if message:
        banner(message, 114, accent)
    elif age >= FLIP_TIME and not game["hands"][turn]:
        banner("마지막 종!", 114)
    elif age >= 650:
        label(f"{turn+1}P 차례", 37, 600, 114, COLORS[turn])
    controls()


def overlay(title, rows, prompt, color=YELLOW):
    shade = pg.Surface(SIZE)
    shade.fill("#0B0920")
    shade.set_alpha(205)
    BOARD.blit(shade, (0, 0))
    box(600, 350, 750, 532, PANEL, 36)
    box(600, 350, 750, 532, SOFT, 36, 3)
    label(title, 54, 600, 163, color)
    for i, row in enumerate(rows):
        label(row, 25, 600, 340 + (i-(len(rows)-1)/2)*46)
    banner(prompt, 545, color)
