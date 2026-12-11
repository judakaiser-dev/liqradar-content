# LIQRADAR Content-Fabrik – Pipeline

Nach dem Vorbild „Sind KI Shorts ein Moneyglitch?“, aber Nische Krypto-Liquidationen mit
liqradar als Datenquelle und als beworbenes Produkt.

```
07:00  [1 Ideen-Agent] ──► DU: Ideen freigeben
              │
              ▼
       [2 Skript-Agent] ⇄ [3 Viralitäts-Experte]  (Loop bis Score ≥ 8/10)
              │
              ▼
       DU: Skript abnehmen
              │
              ▼
       [4 Voice] + [5 Animation (Higgsfield)] + [6 Schnitt]
              │
              ▼
       [7 Prüfer] ──► [8 QM-Agent] ──► Upload TikTok / Instagram
                          │  ▲
                          ▼  │  (Mängel → zurück an den zuständigen Agenten,
                    Agent 1–7   danach erneute QM-Prüfung, max. 3 Runden)
```

## 1 · Ideen-Agent (Creative Director) – täglich 07:00 Berlin
- Daten: `python3 liq_snapshot.py` (OKX-Liquidationen 24 h, Funding, Open Interest via
  Hyperliquid, Top-Mover) + Websuche: Krypto-News (DE + EN), r/CryptoCurrency,
  r/wallstreetbets, Makro-Termine (Fed, CPI).
- Ausgabe: 5–10 Ideen, jede mit Hook, Kern-Zahl, Quelle, Resonanz-Begründung,
  Format (News / Erklärer / Serie). Mindestens 2 Ideen zeigen liqradar im Bild
  (Screen-Recording: Dashboard, Heatmap, Tages-Einschätzung).
- Ruhiger Tag → Erklär-Videos („Was ist eine Liquidation?“, „Was ist Funding?“, „Hebel“).
- Wartet auf Freigabe durch dich.

## 2 · Skript-Agent
- Shorts 30–45 s, ~90–110 Wörter, Deutsch, Du-Ansprache.
- Aufbau: Hook (≤ 2 s, Zahl oder Konflikt) → Kontext → Wendung („Jetzt wird es seltsam“)
  → Einordnung → Pointe des Maskottchens → CTA „Live-Daten: liqradar – Link in Bio“
  → „Keine Anlageberatung.“
- Jede Zahl mit Quelle; keine Kursziele, keine Kauf-/Verkaufsempfehlungen.

## 3 · Viralitäts-Experte (unabhängiger Prüfer)
- Bewertet: Hook-Stärke, Tempo (kein verschenktes Wort), Neugier-Lücke, Klarheit,
  Wiedererkennung (Maskottchen-Pointe), CTA.
- Gibt konkrete Änderungen zurück → Skript-Agent überarbeitet → Loop, max. 4 Runden.
- Endet mit Viralitäts-Score 1–10. Ab ≥ 8 → dir zur Abnahme.
- Später verbessern: deine bisherigen Videos + Insights (Views, Watchtime) einspielen.

## 4 · Voice-Agent
- Feste Stimme (in Higgsfield auswählen), leicht beschleunigt (~1,1×), nicht robotisch.
- Mit J-Cuts: Ton der nächsten Szene startet vor dem Bildwechsel.

## 5 · Animations-Agent (Google Veo über Gemini-API)
- Fester Charakter: du als Comic-Superheld (assets/character_liqradar.png) –
  Navy/Gold-Anzug, blaue Maske, kurzes Haar, Bart. Wird bei jeder Szene als Referenzbild
  mitgegeben, damit er immer gleich aussieht. Brust-Logo: liqradar-Radar (Higgsfield-Job cfeb88df).
- Video-Szenen: Veo über Gemini-API (Schlüssel als Network Secret, Header x-goog-api-key).
- Fallback ohne Gemini-Schlüssel: Standbilder + Zoom/Schwenk-Animation lokal (ffmpeg).
- Stil-Guideline: Low-Poly-Videogame-Look (Trend), dunkles Neon-Farbschema
  passend zu liqradar (Cyan/Rot/Grün auf Navy).
- Alle 1–2 s eine Einblendung (Zahl, Chart, Logo, liqradar-Screenshot).

## 6 · Schnitt-Agent
- 9:16, 1080×1920, Untertitel groß, J-Cuts, Musikbett leise.

## 7 · Prüfer
- Prüft Frames, Untertitel ↔ Ton, Zahlen ↔ Skript, Schreibfehler, Disclaimer.
- Legt `JJJJ-MM-TT_titel.mp4` + Caption + Hashtags in den Ausgabe-Ordner.

## 8 · Qualitätsmanagement-Agent (letzte Instanz vor dem Upload)
Schaut sich das fertige Paket komplett an (Skript, Daten, MP4, Caption) und prüft mit einer Checkliste.
Jeder Mangel wird dem verantwortlichen Agenten zugeordnet und mit konkreter Anweisung zurückgeschickt:

| Prüfpunkt | Zuständig bei Mangel |
|---|---|
| Zahl weicht > 10 % vom frischen Snapshot ab / Quelle fehlt | 1 Ideen-Agent (Daten) → 2 Skript |
| Hook > 2 s, Füllwörter, kein Twist, CTA fehlt | 2 Skript-Agent + 3 Viralitäts-Experte |
| Anlageberatung, Kursziel, „gesamter Markt“ statt „auf OKX“ | 2 Skript-Agent |
| Aussprache, Lautstärke, robotisch, Ton ≠ Untertitel | 4 Voice-Agent |
| Maskottchen sieht anders aus als im Character Sheet, Stil-Bruch, Artefakte | 5 Animations-Agent |
| Schwarze Frames, Einblendung > 2 s Lücke, falsches Format, Untertitel abgeschnitten | 6 Schnitt-Agent |
| Disclaimer / KI-Kennzeichnung / Hashtags fehlen | 7 Prüfer |

- Nach jeder Korrektur prüft der QM-Agent das **ganze** Paket erneut (nicht nur die Stelle).
- Max. 3 Runden. Danach kein Upload, sondern Meldung an dich mit QM-Protokoll.
- Ergebnis: `qm_report.md` je Video (Runde, Befund, zuständiger Agent, Status).
- Nur bei „QM: freigegeben“ geht das Video an den Upload. In der Startphase (erste 3–5 Videos)
  zusätzlich deine Freigabe.

## Regeln
- **Immer aktuell:** Jeder Agent lädt `liq_snapshot.py` und die News neu, bevor er arbeitet.
  Der Prüfer gleicht vor der Ausgabe jede Zahl erneut ab. Weicht sie um mehr als 10 % ab,
  geht das Skript zurück zum Skript-Agenten. Termin-Posts (Fed, CPI, Earnings) werden in
  Varianten vorbereitet und erst nach dem Ereignis fertiggestellt.
- „Keine Anlageberatung“ in jedem Video und in der Caption.
- liqradar-Liquidationen = OKX-Ausschnitt; im Video „u. a. auf OKX“ sagen, nicht „gesamter Markt“.
- Higgsfield verbraucht Credits → Budget pro Video festlegen.

## Upload-Ziele
- **TikTok @liqradar (Deutsch)**: Higgsfield-Connector `tiktok-liqradar`, connector_id `49c9cb7a-8154-4f48-9955-cd93dc7e8bf2`. NUR diesen Account verwenden.
- Der Connector `tiktok` (54dc9a07…) ist der private Account des Nutzers: NIE dorthin hochladen.
- Weitere Sprachen später als eigene Accounts (z. B. @liqradar.en), jeweils eigener Connector.

## Stimme (Agent 4)
- **Geklonte Stimme des Nutzers**: Higgsfield-Element „Captain Liq (liqradar)“, voice_id `7ee0a303-d775-4f09-96b5-e066982901c9`, voice_type `element`, Modell `seed_audio`, speech_rate 10, mp3 44,1 kHz.
- Referenzaufnahme: `assets/voice/stimme_referenz.mp3` (45 s).
- Nachbearbeitung (lokal, kostenlos): Pausen auf max. 0,25 s kürzen, Tempo 1,06:
  `ffmpeg -i roh.mp3 -af "silenceremove=stop_periods=-1:stop_duration=0.3:stop_threshold=-38dB:stop_silence=0.25,atempo=1.06" voice.mp3`
- Die Preset-Stimme „Marcus“ wurde vom Nutzer abgelehnt und darf nicht mehr verwendet werden.

## App-Status
APP_ONLINE: ja, https://liqradar.netlify.app (Netlify-Projekt „liqradar“, live seit 9.12.2026)
LINK_IN_BIO: nein. Das TikTok-Konto ist privat und hat noch kein Link-Feld. Umstellen auf „ja“, sobald der Nutzer Business-Konto und Website-Link eingerichtet hat.

## Nachrichten an den Nutzer
- **Immer die passenden Links mitschicken**, zu jedem Schritt, den der Nutzer selbst machen soll, und zu jedem Ergebnis:
  - Routinen bearbeiten: https://claude.ai/code/routines
  - Connectoren (z. B. Higgsfield): https://claude.ai/settings/connectors
  - Repo: https://github.com/judakaiser-dev/liqradar-content
  - App: https://liqradar.netlify.app · Netlify: https://app.netlify.com/projects/liqradar
  - TikTok-Profil: https://www.tiktok.com/@liqradar
