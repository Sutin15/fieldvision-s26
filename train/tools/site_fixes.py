"""Manual corrections after reviewing teacher boxes on site photos (run after autolabel on data/site).
site_075..078 = CAT D7F bulldozer in the workshop: teacher called it a truck and missed the blade."""
import os
D='data/site/labels'
for f in ('site_075','site_076','site_077','site_078'):
    L=[l.split() for l in open(f'{D}/{f}.txt').read().split('\n') if l.strip()]
    for l in L:
        if int(l[0])<=3:l[0]='2'
    if f in('site_075','site_077'):
        m=[l for l in L if l[0]=='2']
        if m:
            b=max(m,key=lambda l:float(l[3])*float(l[4]));b[1],b[3]='0.500000','1.000000'   # include blade: full width
            L=[l for l in L if l[0]!='2' or l is b]   # one box per dozer
    open(f'{D}/{f}.txt','w').write('\n'.join(' '.join(l) for l in L));print(f,L)
