# all_time_race – historiska lopp (bild + video)

Format för t.ex. "Premier League all-time table månad för månad 1992/93 → i dag" (lärdom #84). Ungefär en gång i månaden, varierat ämne.

Data (PL):
- 1992/93–2024/25 utom 2022/23: engsoccerdata `https://raw.githubusercontent.com/jalapic/engsoccerdata/master/data-raw/england.csv` (tier 1, Season = startår).
- 2022/23 och 2025/26: openfootball `https://raw.githubusercontent.com/openfootball/england/master/<säsong>/1-premierleague.txt` (parse_openfootball.py).
- Pågående säsong: club-model fixtures/results, league_id 1 (bara finished, superseded_by is null; dubbletter finns i 2025/26 – använd openfootball där).
- Poängavdrag: Middlesbrough 96/97 −3, Portsmouth 09/10 −9, Everton 23/24 −8, Forest 23/24 −4 (lägg till nya).
- Kontroll 15 dec: totalerna efter 2025/26 stämmer exakt med publicerade all-time-tabeller (Man United 2614, Arsenal 2473, Liverpool 2402, Chelsea 2366). Kontrollera alltid mot en webbkälla före publicering.

Kör: all_time_build.py → games.json; all_time_race.py frames (+ proj.json = nuvarande + exp_points − points ur svepet) → ffmpeg -framerate 30 -i frames/f%05d.png -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -movflags +faststart ut.mp4
Publicering: lägg mp4 i <datum>/<id>.mp4 i repot och hämta med news_fetch_image som för bilder; x-post laddar upp .mp4 som video automatiskt.
Vår edge: sista bilden/sekvensen visar modellens projektion (lila) till säsongens slut.
