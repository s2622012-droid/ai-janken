from .ai_predictor import MindReaderAI
from .vision import capture_gesture
from .voice import generate_wav_files, play_wav

JP_LABEL = {"rock": "グー", "scissors": "チョキ", "paper": "パー"}


def judge(user: str, cpu: str) -> str:
    if user == cpu:
        return "draw"
    wins = {("rock", "scissors"), ("scissors", "paper"), ("paper", "rock")}
    return "win" if (user, cpu) in wins else "lose"


def run() -> None:
    audio = generate_wav_files()
    ai = MindReaderAI()
    round_no = 1

    print("=== AIじゃんけん開始（カメラプレビューなし） ===")
    while True:
        print(f"\n--- 第{round_no}ラウンド ---")
        play_wav(audio["aiko_desho" if round_no > 1 else "janken_pon"])

        cpu_hand, reason = ai.choose_hand()
        user_hand = capture_gesture()
        ai.record(user_hand)

        print(f"あなた: {JP_LABEL[user_hand]} / PC: {JP_LABEL[cpu_hand]}  [{reason}]")
        outcome = judge(user_hand, cpu_hand)

        if outcome == "draw":
            print("あいこ！もう一回！")
            round_no += 1
            continue

        if outcome == "win":
            play_wav(audio["you_win"])
            print("結果: あなたの勝ち！（終了）")
        else:
            play_wav(audio["you_lose"])
            print("結果: あなたの負け！（終了）")
        break


if __name__ == "__main__":
    run()
