# News-Radar – Ablaufplan für den stündlichen Lauf (8–23 Uhr Berlin)

Ziel: Bei großen Ereignissen schnell ein Eil-Video liefern. In ruhigen Stunden kostet der Lauf nichts.
Bindende Regeln stehen in `PIPELINE.md` und `DAILY.md`.

## 1. Schnell-Check (immer)
1. `add_repo` mit owner `judakaiser-dev`, repo `liqradar-content`, access `push`. Nach `/home/user/liqradar-content` klonen, dort arbeiten.
2. `python3 radar_check.py` ausführen. Das dauert ca. 10 s und gibt JSON mit `trigger`, `reasons` und `blocked_by` aus.
3. **Kurze Websuche** nach großen Krypto- und Makro-News der **letzten 60 Minuten**. Als Auslöser zählen z. B.:
   - Zinsentscheid oder Inflationszahlen überraschend
   - ETF-Genehmigung oder -Ablehnung
   - Börse pleite oder gehackt, Hack über 50 Mio $
   - Stablecoin verliert seine Bindung (Depeg)
   - Verbot oder große Regulierung in USA oder EU
   - **XRP/Ripple:** Gerichtsentscheid, SEC, XRP-ETF, große Bank-Partnerschaft, Ripple-Stablecoin
   - Aussage von Fed-Chef oder US-Präsident, die den Markt bewegt

   Nur **eindeutige, von mindestens 2 seriösen Quellen bestätigte** Ereignisse zählen. Gerüchte zählen nicht.
4. Entscheidung:
   - Kein Auslöser, oder `blocked_by` ist nicht leer: **sofort beenden**. Keine Credits ausgeben, nichts committen außer `radar_state.json`. Keine Nachricht an den Nutzer.
   - News-Auslöser, aber `blocked_by` nicht leer: ebenfalls beenden. Nur bei wirklich historischen Ereignissen kurz melden, dass das Tageslimit erreicht ist.

## 2. Eil-Video (nur bei Auslöser)
- Ablauf wie in DAILY.md, Schritte 1–6. Thema ist der Auslöser.
- Hook in 2 Sekunden, mit „gerade“ oder „vor einer Stunde“.
- **Immer einen Teil „Was heißt das?“** einbauen, wie in DAILY.md beschrieben.
- Länge 30–55 s. Dateinamen: `posts/JJJJ-MM-TT_HHMM_eil.md` und `_scenes.json`, `out/JJJJ-MM-TT_HHMM_eil.mp4`.
- Danach `python3 radar_check.py --record` ausführen, bei einem Termin aus events.json zusätzlich `--event=<id>`. Dann committen und pushen.
- Dem Nutzer Video und Caption mit `SendUserFile` schicken. Die erste Zeile nennt den Auslöser, z. B. „Eil-Video: BTC −4,2 % in 60 Min“. Freigabe und Upload laufen wie in DAILY.md, Schritt 7.

## Grenzen
- Höchstens 3 Videos pro Tag, Morgen-Video eingerechnet. Zwischen zwei Eil-Videos mindestens 3 Stunden. `radar_check.py` erzwingt beides.
- Höchstens 6 Higgsfield-Credits pro Eil-Video.
- Nie ohne Freigabe des Nutzers posten. Nur auf @liqradar posten (connector_id `49c9cb7a-8154-4f48-9955-cd93dc7e8bf2`).
