# liqradar-content

Automatische KI-Content-Fabrik für TikTok @liqradar. Datenquelle und beworbenes Produkt ist die App LIQRADAR.

- `PIPELINE.md`: Agenten 1–8, QM-Agent, Regeln, Upload-Ziele, Stimme
- `liq_snapshot.py`: Morgen-Snapshot (OKX-Liquidationen, Funding, Top-Mover, Hyperliquid)
- `render.py`: Schnitt-Agent (`python3 render.py scenes.json voice.mp3 out.mp4`)
- `poses/`: Posen-Bibliothek der Figur, `assets/`: Figur, App-Screenshot, Stimmreferenz
- `posts/JJJJ-MM-TT*.md|json`: Skripte und Szenenpläne pro Tag
