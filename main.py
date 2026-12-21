import pygame as pg
import rules
import view

KEYS = {
    pg.K_LCTRL: (0, "flip"), pg.K_RCTRL: (1, "flip"),
    pg.K_LSHIFT: (0, "bell"), pg.K_RSHIFT: (1, "bell"),
}


def start_audio():
    sounds = {}
    try:
        pg.mixer.init(frequency=44100, buffer=512)
        for name in ["flip", "win", "wrong", "end"]:
            sounds[name] = pg.mixer.Sound(str(view.ASSETS / (name + ".wav")))
    except (pg.error, OSError):
        return {}
    return sounds


def new_session():
    return {"mode": "home", "first": 0,
            "game": rules.new_game(), "message": "", "accent": view.YELLOW,
            "last_flip": -1000, "last_ring": -1000, "unlock": 0, "won_piles": None}


def handle(state, key, now):
    mode = state["mode"]
    if mode == "pause":
        if key in (pg.K_ESCAPE, pg.K_SPACE):
            state["mode"] = "game"
        if key == pg.K_t:
            state["mode"] = "home"
    elif mode == "home" and key == pg.K_ESCAPE:
        state["mode"] = "quit"
    elif mode == "result" and now < state["unlock"]:
        return ""
    elif mode == "result" and key == pg.K_ESCAPE:
        state["mode"] = "home"
    elif (mode == "home" and key == pg.K_SPACE) or (mode == "result" and key == pg.K_r):
        state["game"] = rules.new_game(state["first"])
        state["first"] = 1 - state["first"]
        state["mode"] = "game"
        state["message"] = ""
        state["unlock"] = 0
        state["last_flip"] = -1000
        state["last_ring"] = -1000
        state["won_piles"] = None
    elif mode == "game":
        if key == pg.K_ESCAPE:
            state["mode"] = "pause"
        elif key in KEYS:
            player, action = KEYS[key]
            if now < state["unlock"]:
                return ""
            if now - state["last_flip"] < view.FLIP_TIME:
                return ""
            if action == "flip" and now - state["last_flip"] < 650:
                return ""
            # 정답을 맞힌 뒤에도 잠시 방금 나온 그림을 보여 준다.
            old_piles = state["game"]["piles"]
            event, message = rules.play(state["game"], player, action)
            if event and action == "flip":
                state["last_flip"] = now
            if event and event != "flip":
                state["won_piles"] = old_piles if event == "win" else None
                state["message"] = message
                state["unlock"] = now + 1050
                state["accent"] = view.YELLOW
                if action == "bell":
                    state["last_ring"] = now
                if event == "wrong":
                    state["accent"] = view.COLORS[0]
                if state["game"]["winner"] is not None:
                    state["mode"] = "result"
                    return "end"
                if event == "end":
                    return "flip"
            return event
    return ""


def draw(state, now):
    mode = state["mode"]
    view.BOARD.blit(view.background, (0, 0))
    if mode == "home":
        view.home()
    else:
        ready = now >= state["unlock"]
        message = "" if ready else state["message"]
        replay = None if ready else state["won_piles"]
        view.table(state["game"], now, message, state["accent"], state["last_flip"],
                   state["last_ring"], replay)
    if mode == "pause":
        view.overlay("잠시 멈춤", ["T    처음으로 돌아가기  (현재 판 종료)"], "SPACE     이어하기")
    if mode == "result" and now >= state["unlock"]:
        winner = state["game"]["winner"]
        hands = state["game"]["hands"]
        rows = [state["message"], f"남은 카드     1P   {len(hands[0])}장      /      2P   {len(hands[1])}장",
                "ESC    처음으로"]
        view.overlay(f"{winner+1}P 승리!", rows, "R     다시 대결", view.COLORS[winner])


def main():
    # 전체 초기화를 해야 get_ticks()가 0에서 멈추지 않는다.
    pg.mixer.pre_init(44100, -16, 2, 512)
    pg.init()
    width, height = pg.display.get_desktop_sizes()[0]
    scale = min(1, width / 1200, (height-90) / 700)
    size = (int(1200 * scale), int(700 * scale))
    screen = pg.display.set_mode(size)
    pg.display.set_caption("할리갈리")
    pg.display.set_icon(pg.image.load_sized_svg(str(view.ASSETS / "1f353.svg"), (48, 48)))
    view.setup()
    sounds = start_audio()
    clock = pg.time.Clock()
    state = new_session()
    while state["mode"] != "quit":
        now = pg.time.get_ticks()
        for event in pg.event.get():
            if event.type == pg.QUIT:
                state["mode"] = "quit"
                break
            if event.type == pg.WINDOWFOCUSLOST and state["mode"] == "game":
                state["mode"] = "pause"
            if event.type == pg.KEYDOWN:
                effect = handle(state, event.key, now)
                if effect in sounds:
                    sounds[effect].play()
        draw(state, now)
        if size == view.SIZE:
            screen.blit(view.BOARD, (0, 0))
        else:
            pg.transform.smoothscale(view.BOARD, size, screen)
        pg.display.flip()
        clock.tick(60)
    pg.quit()


if __name__ == "__main__":
    main()

