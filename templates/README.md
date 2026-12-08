# Mallar för PropsData News

Kopia av `news_code` i Supabase (projekt vufmgewmrgpteztlgejk). `news_code` är originalet; varje ändring där pushas också hit.

- `brand.py` – ramen enligt designsystemet PropsData Posters. Alla bildmallar bygger på `frame()` härifrån.
- Bildmallar: `change_card.py`, `dc_x.py` (Data Center, X-format), `dc_card.py`, `form_strip.py`, `leaderboard.py`, `projection_table.py`, `race_timeline.py`, `model_check.py`, `table_chart.py` (`xpts_chart.py` används inte).
- `logo_wordmark.png`, `logo_icon.png` – originalloggorna (samma som `.b64` i `news_code`).
- `flags/` – landsflaggor från `news_flags`. Klubbmärken ligger i `../logos/`.
- `MANIFEST.md5` – md5 per fil, samma som `md5(content)` i `news_code`. Körningarna jämför för att se att kopian är aktuell.

Användning: kopiera mappen till arbetskatalogen (`cp -r templates/* .` och `cp -r logos .`) och kör t.ex. `python3 change_card.py spec.json ut.png`.
