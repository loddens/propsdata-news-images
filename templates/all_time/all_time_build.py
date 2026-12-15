import csv,json,re,collections,datetime
def norm(n):
    n=n.replace('&','and').replace(' FC','').replace('AFC ','').strip()
    n=re.sub(r'\s+',' ',n)
    alias={'Brighton and Hove Albion':'Brighton','Wolverhampton Wanderers':'Wolves','Tottenham Hotspur':'Tottenham',
     'Manchester United':'Man United','Manchester City':'Man City','Newcastle United':'Newcastle','West Ham United':'West Ham',
     'Nottingham Forest':'Nottingham Forest','Leeds United':'Leeds','Leicester City':'Leicester','Norwich City':'Norwich',
     'Queens Park Rangers':'QPR','Sheffield Wednesday':'Sheffield Wednesday','Sheffield United':'Sheffield United',
     'Ipswich Town':'Ipswich','Coventry City':'Coventry','Hull City':'Hull','Swansea City':'Swansea','Cardiff City':'Cardiff',
     'Stoke City':'Stoke','Birmingham City':'Birmingham','Bolton Wanderers':'Bolton','Blackburn Rovers':'Blackburn',
     'Wigan Athletic':'Wigan','West Bromwich Albion':'West Brom','Charlton Athletic':'Charlton','Derby County':'Derby',
     'Oldham Athletic':'Oldham','Bradford City':'Bradford','Swindon Town':'Swindon','Huddersfield Town':'Huddersfield',
     'Luton Town':'Luton','Bournemouth':'Bournemouth','AFC Bournemouth':'Bournemouth','Brighton':'Brighton','Brentford':'Brentford',
     'Wimbledon':'Wimbledon','Coventry':'Coventry'}
    return alias.get(n,n)
games=[]
for r in csv.DictReader(open('e.csv')):
    if r['tier']=='1' and int(r['Season'])>=1992:
        games.append((r['Date'],int(r['Season']),norm(r['home']),norm(r['visitor']),int(r['hgoal']),int(r['vgoal'])))
for yr,f in [(2022,'pl_2022-23.txt.json'),(2025,'pl_2025-26.txt.json')]:
  for g in json.load(open(f)):
    games.append((g['date'],yr,norm(g['home']),norm(g['away']),g['hg'],g['ag']))
cm=json.load(open('cm.json'))
for g in cm:
    if g['season']=='2026/27' and g['hg'] is not None:
        games.append((g['d'],2026,norm(g['h']),norm(g['a']),g['hg'],g['ag']))
ded={(1996,'Middlesbrough'):-3,(2009,'Portsmouth'):-9,(2023,'Everton'):-8,(2023,'Nottingham Forest'):-4}
per=collections.Counter(s for _,s,*a in games)
print({k:per[k] for k in sorted(per)})
pts=collections.Counter();gd=collections.Counter()
for d,s,h,a,hg,ag in games:
    pts[h]+= 3 if hg>ag else (1 if hg==ag else 0); pts[a]+= 3 if ag>hg else (1 if hg==ag else 0)
for (s,t),v in ded.items(): pts[t]+=v
for i,(t,p) in enumerate(pts.most_common(25),1): print(i,t,p)
json.dump([list(g) for g in games],open('games.json','w'))
print(sorted(set(t for g in games for t in g[2:4])))
