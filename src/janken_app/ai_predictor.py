from collections import Counter
import random

COUNTER = {
    "rock": "paper",
    "scissors": "rock",
    "paper": "scissors",
}


class MindReaderAI:
    def __init__(self, counter_weight: float = 0.7) -> None:
        self.history: list[str] = []
        self.counter_weight = counter_weight

    def record(self, user_hand: str) -> None:
        self.history.append(user_hand)

    def choose_hand(self) -> tuple[str, str]:
        if len(self.history) < 2 or random.random() > self.counter_weight:
            return random.choice(["rock", "scissors", "paper"]), "ランダム思考"

        most_common_user_hand, _ = Counter(self.history[-5:]).most_common(1)[0]
        ai_hand = COUNTER[most_common_user_hand]
        return ai_hand, f"履歴予測（相手の{most_common_user_hand}読み）"
