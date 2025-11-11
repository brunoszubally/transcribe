# Audio Transcription Tool 🎵

Magyar nyelvű hanganyagok automatikus átírása ElevenLabs API segítségével - Webes alkalmazás

## Funkciók

- 🌐 Böngészőből használható webes felület
- 📤 Drag & drop Excel fájl feltöltés
- 📊 Excel fájl beolvasása hanganyag névvel és URL-lel
- ⬇️ MP3 fájlok automatikus letöltése
- 🎙️ Magyar nyelvű transzkripció ElevenLabs API-val
- 📈 Valós idejű progress tracking
- 💾 Transzkripciók letöltése ZIP fájlban
- ✅ Duplikáció elkerülés (már letöltött/transzkribált fájlok átugrása)
- 🎨 Modern, reszponzív UI

## Screenshots

A webes felület tartalmaz:
- Excel fájl feltöltő felület drag & drop támogatással
- Valós idejű progress bar
- Részletes státusz információk (aktuális fájl, lépés, sikeres/sikertelen)
- Összesítő statisztikák
- ZIP letöltés az összes transzkripciós fájllal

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

## Használat (Webes alkalmazás)

### 1. Szerver indítása

```bash
python app.py
```

A szerver elindul a `http://localhost:5000` címen.

### 2. Böngészőben megnyitás

Nyisd meg a böngészőt és navigálj a következő címre:

```
http://localhost:5000
```

### 3. Excel fájl feltöltése

Az Excel fájlnak két oszlopot kell tartalmaznia:

| name | url |
|------|-----|
| Hanganyag_1 | https://example.com/audio1.mp3 |
| Hanganyag_2 | https://example.com/audio2.mp3 |
| Podcast_Epizód_5 | https://example.com/podcast5.mp3 |

Használd a `template.xlsx` példa fájlt!

### 4. Feldolgozás

1. Tölts fel egy Excel fájlt (drag & drop vagy kattintással)
2. Kattints a "Feltöltés és Feldolgozás" gombra
3. Kövesd a valós idejű progress bar-t
4. Amikor kész, töltsd le a ZIP fájlt az összes transzkripciós szöveggel

### API Endpoints

A backend a következő API endpointokat biztosítja:

- `POST /api/upload` - Excel fájl feltöltése
- `GET /api/status/<job_id>` - Feldolgozás státusza
- `GET /api/download/<job_id>` - Transzkripciók letöltése ZIP-ben
- `GET /api/health` - Szerver health check

## CLI használat (Alternatíva)

Ha szeretnéd command line-ból használni:

```bash
python transcribe_audio.py your_audio_list.xlsx
```

A kimenet:
- `audio_files/` - Letöltött MP3 fájlok
- `transcriptions/` - Magyar nyelvű transzkripciók (.txt fájlok)

## Projekt struktúra

```
transcribe/
├── static/                # Frontend assets
│   ├── style.css         # Modern CSS styling
│   └── app.js            # JavaScript logic
├── templates/            # HTML templates
│   └── index.html        # Main page
├── uploads/              # Feltöltött Excel fájlok (gitignore-olva)
├── audio_files/          # Letöltött MP3 fájlok (gitignore-olva)
├── transcriptions/       # Transzkripciók (gitignore-olva)
├── app.py                # Flask backend API
├── transcribe_audio.py   # CLI script (opcionális)
├── requirements.txt      # Python függőségek
├── template.xlsx         # Példa Excel fájl
├── .env.example          # API kulcs példa
├── .env                  # API kulcs (ne commitold!)
├── .gitignore           # Git kizárások
└── README.md            # Ez a fájl
```

## Technológiák

### Backend
- **Flask** - Python web framework
- **Flask-CORS** - Cross-origin resource sharing
- **Pandas** - Excel fájl kezelés
- **ElevenLabs API** - Audio transzkripció
- **Requests** - HTTP letöltések

### Frontend
- **HTML5** - Struktura
- **CSS3** - Modern, responsive design (gradientek, animációk)
- **Vanilla JavaScript** - Logika (fetch API, DOM manipuláció)
- **Drag & Drop API** - Fájl feltöltés

## Funkciók részletesen

### Webes felület
- ✅ Drag & drop fájl feltöltés
- ✅ Valós idejű progress tracking (1 másodpercenként frissül)
- ✅ Részletes státusz információk
- ✅ Hibaüzenetek megjelenítése
- ✅ ZIP letöltés az összes transzkripciós fájllal
- ✅ Reszponzív design (mobil támogatás)
- ✅ Modern gradient UI

### Backend
- ✅ Multi-threading (háttérben fut a feldolgozás)
- ✅ In-memory job tracking
- ✅ API key validáció
- ✅ Biztonságos fájlnév kezelés
- ✅ Rate limiting védelem

## Hibaelhárítás

### API kulcs hiba

Ha a webes felületen hibaüzenetet látsz:
```
ElevenLabs API kulcs nincs beállítva
```

**Megoldás**: Ellenőrizd, hogy létrehoztad-e a `.env` fájlt és beállítottad az API kulcsot.

### Szerver nem indul

```bash
# Ellenőrizd a portot (5000 már használatban van?)
lsof -i :5000

# Vagy használj másik portot
flask run --port 5001
```

### Excel oszlopok hiányoznak

**Megoldás**: Győződj meg róla, hogy az Excel fájl tartalmazza a `name` és `url` oszlopokat.

### Letöltési hiba

**Megoldás**:
- Ellenőrizd az URL-t
- Győződj meg róla, hogy az URL elérhető és valódi MP3 fájlra mutat
- Ellenőrizd a hálózati kapcsolatot

## Biztonság

- API kulcsok `.env` fájlban tárolva (nem kerül git-be)
- CORS beállítva
- Fájlnév sanitizálás
- Max file size limit (16MB)
- Csak `.xlsx` és `.xls` fájlok engedélyezettek

## Teljesítmény

- Háttérben fut a feldolgozás (nem blokkolja a UI-t)
- Valós idejű státusz frissítések
- ZIP fájl in-memory generálás
- Rate limiting védelem (0.5s delay fájlok között)

## Megjegyzések

- A feldolgozás háttérben fut, nem blokkolja a böngészőt
- A fájlnevek automatikusan megtisztítódnak az érvénytelen karakterektől
- A transzkripció magyar nyelven történik (ElevenLabs Whisper modell, `hu` nyelv)
- A már letöltött/transzkribált fájlok automatikusan átugrásra kerülnek
- A ZIP fájl tartalmazza az összes sikeres transzkripciós szöveget

## Fejlesztési lehetőségek

- [ ] WebSocket support (még gyorsabb real-time update)
- [ ] Több nyelv támogatása
- [ ] Batch processing több Excel fájlhoz
- [ ] Audio file preview
- [ ] History/logs megtekintés
- [ ] Export különböző formátumokban (PDF, DOCX)

## Licenc

MIT

---

**Készítve ❤️-tel | Powered by ElevenLabs API**
