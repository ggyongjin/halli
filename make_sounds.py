"""제작용 도구. 표준 라이브러리로 짧은 효과음을 만들어 저장한다."""
import math
import random
import struct
import wave
from pathlib import Path

random.seed(10)
rate = 44100


def save(name, notes, duration):
    samples = bytearray()
    for i in range(int(duration * rate)):
        t = i / rate
        value = 0
        for start, hz, volume, fade in notes:
            age = t - start
            if age >= 0:
                tone = math.sin(2 * math.pi * hz * age)
                if hz == 0:
                    tone = random.uniform(-1, 1)
                value += tone * volume * min(1, age * 500) * math.exp(-fade * age)
        value *= min(1, (duration - t) * 50)
        samples.extend(struct.pack("<h", round(14500 * value)))
    path = Path(__file__).parent / "assets" / (name + ".wav")
    with wave.open(str(path), "wb") as sound:
        sound.setparams((1, 2, rate, 0, "NONE", ""))
        sound.writeframes(samples)


save("flip", [(0, 0, .42, 65), (.024, 420, .35, 60), (.025, 0, .28, 85)], .11)
save("win", [(0, 1046, .85, 6), (0, 2100, .28, 9), (.07, 1568, .55, 6)], .74)
save("wrong", [(0, 247, .6, 14), (.1, 165, .8, 11)], .46)
save("end", [(0, 523, .7, 8), (.12, 659, .7, 8), (.24, 784, .7, 8),
             (.36, 1046, .8, 5), (.36, 1568, .4, 6)], 1.2)
