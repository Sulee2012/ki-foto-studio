# Phase 0: UI-Hülle + Adapterwahl. Verifizierung kommt in Phase 1.

import json
import os
import time
import uuid

import streamlit as st
from dotenv import load_dotenv

from mock_adapter import MockAdapter
from fal_adapter import FalAdapter

load_dotenv()  # lädt die .env-Datei (FAL_KEY)

st.set_page_config(page_title="KI-Foto-Studio", page_icon="📷")
st.title("📷 KI-Foto-Studio — Phase 0")

# Adapter automatisch wählen: Key vorhanden = echt, sonst Mock
if os.getenv("FAL_KEY"):
    adapter = FalAdapter()
    st.sidebar.success(f"Modus: ECHT ({adapter.name})")
else:
    adapter = MockAdapter()
    st.sidebar.warning("Modus: MOCK (kein FAL_KEY gefunden — Platzhalterbilder)")

# Fotorealismus-Template (Hebel Nr. 2 aus dem Design)
FOTO_SUFFIX = ("photorealistic, shot on 85mm lens, natural lighting, "
               "film grain, sharp focus, high detail")
template_an = st.sidebar.checkbox("Fotorealismus-Template anhängen", value=True)
anzahl = st.sidebar.slider("Kandidaten", 1, 5, 3)

prompt = st.text_area(
    "Deine Bildidee",
    height=100,
    placeholder="z. B. Eine Frau lacht auf einem Markt in Lissabon, warmes Abendlicht",
)

if st.button("Generieren", type="primary"):
    if not prompt.strip():
        st.warning("Bitte erst eine Bildidee eintippen.")
    else:
        voller_prompt = f"{prompt.strip()}, {FOTO_SUFFIX}" if template_an else prompt.strip()
        st.caption("Vollständiger Prompt: " + voller_prompt)

        start = time.time()
        with st.spinner("Generiere Kandidaten …"):
            try:
                pfade = adapter.generate(voller_prompt, num_images=anzahl)
            except Exception as e:
                st.error(f"Fehler beim Generieren: {e}")
                pfade = None
        dauer = time.time() - start

        if pfade:
            st.success(f"{len(pfade)} Kandidaten in {dauer:.1f} Sekunden")
            spalten = st.columns(len(pfade))
            for spalte, pfad in zip(spalten, pfade):
                spalte.image(pfad)

            # Metadaten-Log — Basis für die Pass-Raten-Messung ab Phase 1
            eintrag = {
                "id": uuid.uuid4().hex[:8],
                "zeit": time.strftime("%Y-%m-%d %H:%M:%S"),
                "prompt": voller_prompt,
                "adapter": adapter.name,
                "dauer_s": round(dauer, 1),
                "bilder": pfade,
            }
            os.makedirs("outputs", exist_ok=True)
            with open(f"outputs/log_{eintrag['id']}.json", "w", encoding="utf-8") as f:
                json.dump(eintrag, f, ensure_ascii=False, indent=2)