-- club-model (read-only). Series for model_check.py. Params: :league, :market_key, :team
-- book = average of the bookmakers' margin-free probabilities (book_fair_prob is jsonb per book).
-- truth = answer key from Pinnacle closing odds of matches played after the snapshot; trust only when n >= 20.
select snap_date as date, model_prob::numeric as model,
  (select avg(v::text::numeric) from jsonb_each(book_fair_prob) e(k,v)) as book,
  correct_prob::numeric as truth, n_matches_closing as n,
  best_price as price, best_book as bookie
from v_outright_backtest_series
where league = :league and market_key = :market_key and team = :team and variant = 'standard'
order by snap_date;
