# Täglicher Lauf – Ablaufplan für die geplante Session

Dieser Plan wird jeden Morgen von einer frischen Cloud-Session ausgeführt. `PIPELINE.md` enthält die Details zu Agenten, Regeln, Stimme und Upload-Zielen und ist bindend.

## 0. Setup
1. `add_repo` mit owner `judakaiser-dev`, repo `liqradar-content`, access `push`. Danach nach `/home/user/liqradar-content` klonen und dort arbeiten.
2. Prüfen, ob `ffmpeg` und `python3 -c "import PIL"` funktionieren. Falls nicht: `apt-get install -y ffmpeg` bzw. `pip install pillow`.
3. Higgsfield-`balance` abfragen. **Unter 10 Credits:** nicht vertonen, sondern dem Nutzer melden und abbrechen.

## 1. Daten (immer aktuell)
- `python3 liq_snapshot.py > snapshot.json` ausführen (dauert ca. 60 s; OKX und Hyperliquid, Bybit und Binance sind gesperrt).
- Per Websuche die Nachrichten des Tages holen: Fed/CPI-Termine, ETF-Flows, große Krypto-News der letzten 24 h.
- **Termin-Kalender pflegen:** Marktbewegende Termine der nächsten 7 Tage in `events.json` eintragen, mit Uhrzeit in UTC. Gemeint sind: Fed-Zinsentscheid, US-Inflation (CPI), US-Arbeitsmarkt (NFP), EZB-Zinsentscheid, große ETF-Fristen. Format: `{"id": "cpi-2026-12-15", "name": "US-Inflation (CPI)", "time_utc": "2026-12-15T13:30:00Z", "covered": false}`. Vorhandene Einträge nicht doppeln, vergangene löschen. Der stündliche News-Radar (RADAR.md) erstellt 25–95 Minuten nach dem Termin das Eil-Video.

## 2. Idee → Skript → Viralität (Agenten 1–3)
- **1 Video pro Tag.** Das stärkste Thema aus Snapshot und News wählen. Bevorzugt: die größte Liquidation, extreme Long/Short-Verhältnisse, Top-Mover oder ein anstehendes Event.
- **Call-to-Action:** Richtet sich nach dem Abschnitt „App-Status“ in PIPELINE.md.
  - `LINK_IN_BIO: ja`: Am Ende „…live auf LiqRadar. Link in Bio. Keine Anlageberatung.“ und Overlay „LINK IN BIO“.
  - `LINK_IN_BIO: nein`: Am Ende „Alles live auf LiqRadar, die Adresse steht unten. Keine Anlageberatung.“ und Overlay „liqradar.netlify.app“ groß im letzten Bild. Die Adresse kommt auch in die Caption.
- Skript mit 30–45 s Sprechzeit. Hook in den ersten 2 s. Die Figur spricht in der Ich-Form; sie ist der Nutzer als Comic-Held („Captain Liq“).
- Zahlen von OKX immer mit „auf OKX“ kennzeichnen. Marktweite Zahlen nur mit Quelle verwenden, die Quelle wird eingeblendet.
- **XRP ist Pflicht-Coin:** Jedes Morgen-Video enthält einen kurzen **XRP-Check**, eine Szene mit 24-h-Kurs, OKX-Liquidationen und Funding aus `snapshot.json`. Das entfällt nur, wenn XRP ohnehin das Hauptthema ist. Bei großer XRP-Bewegung (±5 % in 24 h) oder XRP- bzw. Ripple-News wird XRP das Hauptthema.
- **Bei Ereignissen** (Zinsentscheid, CPI, ETF-News, Börsen-Crash) immer einen Teil „Was heißt das?“ einbauen: 2–3 Sätze in einfacher Sprache, was das Ereignis für Geld, Kredite und Krypto bedeutet und warum Hebel dann besonders riskant ist. Nur einordnen, keine Kursprognose, keine Kauf- oder Verkaufsempfehlung.
- Den Viralitäts-Check so lange wiederholen, bis Score ≥ 8 (max. 4 Runden).
- Ausgabe:
  - `posts/JJJJ-MM-TT.md` mit Skript, Quellen, Score und Caption mit Hashtags und „Keine Anlageberatung“.
  - `posts/JJJJ-MM-TT_scenes.json` im Format von `posts/2026-12-09_post2_scenes.json`: Felder `say`, `tts` (Zahlen ausgeschrieben), `pose` aus `poses/`, `side`, `overlays`, optional `image` und `pose_y`.
  - Overlays nie über den Kopf legen (y < 520 oder > 1550). Keine Emojis in Overlays.

## 3. Stimme (Agent 4)
- `generate_audio` mit Modell `seed_audio`, voice_id `7ee0a303-d775-4f09-96b5-e066982901c9`, voice_type `element`, speech_rate 10, format mp3, sample_rate 44100.
- Prompt ist der Text aller `tts`-Felder, mit Leerzeichen verbunden.
- Das Ergebnis herunterladen und Pausen kürzen. Der ffmpeg-Befehl steht in PIPELINE.md unter „Stimme“. Ausgabe: `out/JJJJ-MM-TT_voice.mp3`.

## 4. Schnitt (Agent 6)
`python3 render.py posts/JJJJ-MM-TT_scenes.json out/JJJJ-MM-TT_voice.mp3 out/JJJJ-MM-TT.mp4`

## 5. QM (Agenten 7 und 8)
- Bei 6–8 Zeitpunkten Einzelbilder extrahieren und ansehen. Gegen die QM-Checkliste in PIPELINE.md prüfen: nichts verdeckt das Gesicht, kein Text läuft über den Rand, Zahlen stimmen mit `snapshot.json` überein, Labels „KI-generiert“ und „Keine Anlageberatung“ vorhanden.
- Mängel an den zuständigen Agenten zurückgeben, max. 3 Runden. Danach `out/JJJJ-MM-TT_qm.md` schreiben.

## 6. Sichern
`python3 radar_check.py --record --morning` ausführen; das Morgen-Video zählt zum Tageslimit von 3 Videos.
`git add -A && git commit` mit den Commit-Trailern aus der Session. Dann `git push`. Das mp4 bleibt per `.gitignore` außen vor.

## 7. Freigabe und Upload
- Das Video mit `SendUserFile` schicken, dazu die Caption als kopierbaren Text.
- **Download-Link fürs Handy:** Das mp4 mit `media_upload`, PUT und `media_confirm` zu Higgsfield hochladen und die zurückgegebene `url` (cloudfront) als Link in die Nachricht schreiben.
- **Das TikTok-Formular (`tiktok_prepare_publish`) erscheint in Code-Sessions nicht.** Deshalb nicht aufrufen, sondern dem Nutzer diese Schritte schicken:
  1. Download-Link auf dem Handy öffnen und Video speichern.
  2. TikTok-App als **@liqradar** → „+“ → Hochladen → Video wählen → Caption einfügen.
  3. Weitere Optionen: „KI-generierter Inhalt“ an, „Inhalte offenlegen“ → „Deine Marke“.
  4. Posten. Profil: https://www.tiktok.com/@liqradar
- Ziel-Account ist **nur** TikTok @liqradar. Niemals den Privat-Account (Connector `54dc9a07…`).
- Sagt der Nutzer „gepostet“, eine Zeile in `uploads.log` eintragen (Datum, Titel, „manuell in der App“) und pushen.
