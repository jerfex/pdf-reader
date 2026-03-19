import asyncio
import math
from collections.abc import AsyncIterator

import numpy as np


async def generate_realtime_pcm(
    text: str,
    sample_rate: int = 22050,
    chunk_duration_sec: float = 0.08,
) -> AsyncIterator[bytes]:
    text = text.strip() or "Sem texto para leitura"
    samples_per_chunk = int(sample_rate * chunk_duration_sec)

    freq_base = 160
    amplitude = 0.22

    for idx, char in enumerate(text):
        char_freq = freq_base + (ord(char) % 40) * 4
        t = np.arange(samples_per_chunk, dtype=np.float32) / sample_rate

        signal = amplitude * np.sin(2 * math.pi * char_freq * t)
        if char in ".,!?:;":
            signal *= 0.45

        pcm = np.clip(signal * 32767, -32768, 32767).astype(np.int16)
        yield pcm.tobytes()

        sleep_time = chunk_duration_sec * (0.9 if idx % 3 else 1.1)
        await asyncio.sleep(max(sleep_time, 0.02))
