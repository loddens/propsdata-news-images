-- club-model (read-only). Data for race_timeline.py. Params: :league, :market_key (top_1, top_4, bottom_3 ...)
-- Top teams by today's model_prob, with every snapshot since the season started. Series is on-pitch (no City sanction, checked 8 Dec). Replace the last point with today's pos_final from outright_sweep_table.
with top as (
  select team from v_outright_backtest_series
  where league = :league and market_key = :market_key and variant = 'standard'
    and snap_date = (select max(snap_date) from v_outright_backtest_series where league = :league)
  order by model_prob::numeric desc limit 6)
select team, snap_date, model_prob::numeric as p
from v_outright_backtest_series
where league = :league and market_key = :market_key and variant = 'standard' and team in (select team from top)
order by team, snap_date;
