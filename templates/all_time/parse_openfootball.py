import re,sys,json,datetime
def parse(path):
    out=[];cur=None;year=None
    m0=re.search(r'(\d{4})/(\d{2})',open(path).read()); y1=int(m0.group(1))
    for line in open(path):
        d=re.match(r'^\s*(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\w{3}) (\d{1,2})(?: (\d{4}))?\s*$',line)
        if d:
            mon=datetime.datetime.strptime(d.group(1),'%b').month
            yr=int(d.group(3)) if d.group(3) else (y1 if mon>=7 else y1+1)
            cur=datetime.date(yr,mon,int(d.group(2))); continue
        m=re.match(r'^\s*(?:\d{1,2}[.:]\d{2}\s+)?(\S.*?)\s+(\d+)-(\d+)(?:\s+\(\d+-\d+\))?\s+(\S.*?)\s*$',line)
        if m and cur and not line.strip().startswith('('):
            out.append(dict(date=str(cur),home=m.group(1).strip(),away=m.group(4).strip(),hg=int(m.group(2)),ag=int(m.group(3))))
    return out
if __name__=='__main__':
    for p in sys.argv[1:]:
        r=parse(p); print(p,len(r)); json.dump(r,open(p+'.json','w'))
