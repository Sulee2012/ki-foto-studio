# Echter Adapter: fal.ai, Modell FLUX.1 [dev].
# Benötigt FAL_KEY in der .env — fal_client liest ihn automatisch.

import os
import time
import requests
import fal_client


class FalAdapter:
    name = "fal-ai/flux/dev"

    def generate(self, prompt: str, num_images: int = 1):
        ergebnis = fal_client.subscribe(
            self.name,
            arguments={
                "prompt": prompt,
                "num_images": num_images,
                "output_format": "jpeg",
            },
        )
        os.makedirs("outputs/fal", exist_ok=True)
        pfade = []
        for i, bild in enumerate(ergebnis["images"]):
            antwort = requests.get(bild["url"], timeout=60)
            pfad = os.path.join("outputs", "fal", f"fal_{int(time.time())}_{i}.jpeg")
            with open(pfad, "wb") as f:
                f.write(antwort.content)
            pfade.append(pfad)
        return pfade