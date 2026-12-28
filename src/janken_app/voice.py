from pathlib import Path
import math
import struct
import subprocess
import sys
import wave

AUDIO_DIR = Path(__file__).resolve().parents[2] / "assets" / "audio"

LINES = {
    "janken_pon": "じゃんけん、ぽん！",
    "aiko_desho": "あいこでしょ！",
    "you_win": "あなたの勝ち！",
    "you_lose": "あなたの負け！",
}


def _write_fallback_tone(path: Path, freq: float = 440.0, duration: float = 0.35) -> None:
    sample_rate = 22050
    n_samples = int(sample_rate * duration)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_samples):
            val = int(32767 * 0.3 * math.sin(2 * math.pi * freq * i / sample_rate))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))


def generate_wav_files(output_dir: Path = AUDIO_DIR) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    for key, text in LINES.items():
        wav_path = output_dir / f"{key}.wav"
        if sys.platform == "darwin" and not wav_path.exists():
            aiff_path = output_dir / f"{key}.aiff"
            subprocess.run(["say", "-o", str(aiff_path), text], check=False)
            if aiff_path.exists():
                subprocess.run(
                    ["afconvert", "-f", "WAVE", "-d", "LEI16@22050", str(aiff_path), str(wav_path)],
                    check=False,
                )
                aiff_path.unlink(missing_ok=True)

        if not wav_path.exists():
            _write_fallback_tone(wav_path, freq=520.0 if "win" in key else 360.0)

        paths[key] = wav_path
    return paths


def play_wav(wav_path: Path) -> None:
    if not wav_path.exists():
        return
    if sys.platform == "darwin":
        subprocess.run(["afplay", str(wav_path)], check=False)
    elif sys.platform.startswith("linux"):
        subprocess.run(["aplay", str(wav_path)], check=False)
    elif sys.platform == "win32":
        import winsound
        winsound.PlaySound(str(wav_path), winsound.SND_FILENAME)
