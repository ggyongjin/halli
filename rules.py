"""과일 톡! 게임 규칙. 1P는 0번, 2P는 1번이다."""
import random

FRUITS = ["딸기", "바나나", "포도", "수박"]


def new_game(first=0):
    cards = []
    for fruit in FRUITS:
        for number in range(1, 6):
            cards.append((fruit, number))
    random.shuffle(cards)

    return {
        "hands": [cards[:10], cards[10:]],
        "piles": [[], []],
        "turn": first,
        "winner": None,
    }


def totals(game):
    # 공개 더미가 비어 있으면 맨 위 카드도 없다.
    counts = {}
    for pile in game["piles"]:
        if pile:
            fruit, number = pile[-1]
            counts[fruit] = counts.get(fruit, 0) + number
    return counts


def answer(game):
    for fruit, count in totals(game).items():
        if count == 5:
            return fruit
    return None


def check_end(game):
    # 다음 차례에 낼 카드가 없어도 정답이면 마지막 종 기회를 준다.
    turn = game["turn"]
    hands = game["hands"]
    if hands[turn] or answer(game):
        return ""
    if hands[1 - turn]:
        game["winner"] = 1 - turn
        return "낼 카드가 없어요"
    # 양쪽 모두 동시에 소진된 경우
    game.update(new_game(1 - turn))
    return "둘 다 소진! 10장씩 다시 나눠요"


def play(game, player, action):
    """가능한 행동만 처리하고 (효과음 이름, 안내 문구)를 돌려준다."""
    hands = game["hands"]
    piles = game["piles"]
    other = 1 - player
    if game["winner"] is not None:
        return "", ""

    if action == "flip":
        if player != game["turn"] or not hands[player]:
            return "", ""
        card = hands[player].pop(0)
        piles[player].append(card)
        game["turn"] = other
        message = check_end(game)
        if message:
            return "end", message
        return "flip", ""

    if action != "bell" or not (piles[0] or piles[1]):
        return "", ""

    fruit = answer(game)
    if fruit:
        won = piles[0] + piles[1]
        random.shuffle(won)
        hands[player].extend(won)
        game["piles"] = [[], []]
        game["turn"] = player
        if not hands[other]:
            game["winner"] = player
        return "win", f"{player + 1}P 정답   +{len(won)}장"

    if not hands[player]:
        game["winner"] = other
        return "end", f"{player + 1}P 오답! 줄 카드가 없어요"
    penalty = hands[player].pop(0)
    hands[other].append(penalty)
    check_end(game)
    return "wrong", f"{player + 1}P 오답   -1장"
