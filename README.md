# Audio Transcription Tool 🎵

Magyar nyelvű hanganyagok automatikus átírása ElevenLabs API segítségével.

## Funkciók

- 📊 Excel fájl beolvasása hanganyag névvel és URL-lel
- ⬇️ MP3 fájlok automatikus letöltése
- 🎙️ Magyar nyelvű transzkripció ElevenLabs API-val
- 💾 Transzkripciók mentése hanganyag név szerint
- ✅ Duplikáció elkerülés (már letöltött/transzkribált fájlok átugrása)

## Telepítés

### 1. Python környezet

Szükséges: Python 3.8 vagy újabb

```bash
# Virtuális környezet létrehozása (opcionális, de ajánlott)
python -m venv venv

# Aktiválás (Linux/Mac)
source venv/bin/activate

# Aktiválás (Windows)
venv\Scripts\activate
```

### 2. Függőségek telepítése

```bash
pip install -r requirements.txt
```

### 3. ElevenLabs API kulcs beállítása

1. Szerezz egy API kulcsot: [https://elevenlabs.io/](https://elevenlabs.io/)
2. Másold le a `.env.example` fájlt `.env` néven:
   ```bash
   cp .env.example .env
   ```
3. Nyisd meg a `.env` fájlt és add meg az API kulcsot:
   ```
   ELEVENLABS_API_KEY=your_actual_api_key_here
   ```

## Használat

### Excel fájl formátum

Az Excel fájlnak két oszlopot kell tartalmaznia:

| name | url |
|------|-----|
| Hanganyag_1 | https://example.com/audio1.mp3 |
| Hanganyag_2 | https://example.com/audio2.mp3 |
| Podcast_Epizód_5 | https://example.com/podcast5.mp3 |

Lásd: `template.xlsx` példa fájl

### Script futtatása

```bash
python transcribe_audio.py your_audio_list.xlsx
```

Példa:
```bash
python transcribe_audio.py template.xlsx
```

### Kimenet

A script két mappát használ:

- `audio_files/` - Letöltött MP3 fájlok
- `transcriptions/` - Magyar nyelvű transzkripciók (.txt fájlok)

Minden hanganyaghoz egy-egy .txt fájl készül ugyanazzal a névvel.

## Példa kimenet

```
============================================================
🎵 Audio Transcription Tool - Hungarian
============================================================

📖 Reading Excel file: audio_list.xlsx
✓ Excel file loaded: 3 rows found

🔑 Initializing ElevenLabs client...
✓ Client initialized

🔄 Processing 3 audio files...

[1/3] Processing: Hanganyag_1
  URL: https://example.com/audio1.mp3
  ⬇️  Downloading: Hanganyag_1.mp3
  ✓ Downloaded: Hanganyag_1.mp3
  🎙️  Transcribing: Hanganyag_1
  ✓ Transcribed: Hanganyag_1

[2/3] Processing: Hanganyag_2
  URL: https://example.com/audio2.mp3
  ⏭️  Already downloaded: Hanganyag_2.mp3
  ⏭️  Already transcribed: Hanganyag_2

[3/3] Processing: Podcast_Epizód_5
  URL: https://example.com/podcast5.mp3
  ⬇️  Downloading: Podcast_Epizód_5.mp3
  ✓ Downloaded: Podcast_Epizód_5.mp3
  🎙️  Transcribing: Podcast_Epizód_5
  ✓ Transcribed: Podcast_Epizód_5

============================================================
📊 Processing Complete!
============================================================
✓ Successful: 3
❌ Errors: 0
📁 Audio files: audio_files/
📄 Transcriptions: transcriptions/
============================================================
```

## Hibaelhárítás

### API kulcs hiba

```
❌ Error: ELEVENLABS_API_KEY not found in .env file
```

**Megoldás**: Ellenőrizd, hogy létrehoztad-e a `.env` fájlt és beállítottad az API kulcsot.

### Excel oszlopok hiányoznak

```
❌ Error: Excel must have 'name' and 'url' columns
```

**Megoldás**: Győződj meg róla, hogy az Excel fájl tartalmazza a `name` és `url` oszlopokat.

### Letöltési hiba

**Megoldás**:
- Ellenőrizd az URL-t
- Győződj meg róla, hogy az URL elérhető és valódi MP3 fájlra mutat

## Projekt struktúra

```
transcribe/
├── audio_files/          # Letöltött MP3 fájlok (gitignore-olva)
├── transcriptions/       # Transzkripciók (gitignore-olva)
├── transcribe_audio.py   # Fő script
├── requirements.txt      # Python függőségek
├── template.xlsx         # Példa Excel fájl
├── .env.example          # API kulcs példa
├── .env                  # API kulcs (ne commitold!)
├── .gitignore           # Git kizárások
└── README.md            # Ez a fájl
```

## Megjegyzések

- A script automatikusan átugorja a már letöltött és transzkribált fájlokat
- A fájlnevek automatikusan megtisztítódnak az érvénytelen karakterektől
- A transzkripció magyar nyelven történik (ElevenLabs Whisper modell, `hu` nyelv)
- Kisebb késleltetés van a kérések között a rate limiting elkerülése érdekében

## Licenc

MIT
