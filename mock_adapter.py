# Mock-Adapter: erzeugt Platzhalterbilder ohne API-Key.
# Zweck: Die komplette Hülle testen, bevor der erste Cent fließt.

import hashlib
import os
import time
from PIL import Image, ImageDraw


class MockAdapter:
    name = "mock"

    def generate(self, prompt: str, num_images: int = 1):
        os.makedirs("outputs/mock", exist_ok=True)
        pfade = []
        for i in range(num_images):
            # Farbton aus dem Prompt ableiten -> jedes Prompt sieht anders aus
            h = hashlib.md5((prompt + str(i)).encode()).hexdigest()
            farbe = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            img = Image.new("RGB", (512, 512), farbe)
            draw = ImageDraw.Draw(img)
            draw.text((20, 240), f"MOCK {i + 1}\n{prompt[:60]}", fill="white")
            pfad = os.path.join("outputs", "mock", f"mock_{int(time.time())}_{i}.png")
            img.save(pfad)
            pfade.append(pfad)
        return pfade