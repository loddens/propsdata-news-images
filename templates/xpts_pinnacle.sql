-- Poäng mot förväntade poäng (xP) från Pinnacles stängningsodds. Kör i club-model.
-- Byt :league_id och :from_date. xP per match = 3*p(vinst) + p(oavgjort), marginal borträknad proportionellt.
with fx as (
 select f.id, f.home_team_id, f.away_team_id, r.home_goals hg, r.away_goals ag
 from fixtures f join results r on r.fixture_id=f.id
 where f.league_id=:league_id and f.kickoff >= :from_date and f.superseded_by is null),
pr as (
 select fixture_id,
  max(price) filter (where side='home') oh, max(price) filter (where side='draw') od, max(price) filter (where side='away') oa
 from odds where bookmaker='pinnacle' and market='1x2' and snapshot='closing' and period='match'
   and fixture_id in (select id from fx) group by 1),
p as (select fixture_id, (1/oh)/(1/oh+1/od+1/oa) ph, (1/od)/(1/oh+1/od+1/oa) pd, (1/oa)/(1/oh+1/od+1/oa) pa from pr),
rows as (
 select fx.home_team_id team, case when hg>ag then 3 when hg=ag then 1 else 0 end pts, 3*ph+pd xp, p.fixture_id is not null has
 from fx left join p on p.fixture_id=fx.id
 union all
 select fx.away_team_id, case when ag>hg then 3 when hg=ag then 1 else 0 end, 3*pa+pd, p.fixture_id is not null
 from fx left join p on p.fixture_id=fx.id)
select t.canonical_name team, count(*) gp, count(*) filter (where has) with_odds, sum(pts) pts,
  round(sum(xp)::numeric,1) xp, round((sum(pts)-sum(xp))::numeric,1) diff
from rows join teams t on t.id=rows.team group by 1 order by diff desc;
