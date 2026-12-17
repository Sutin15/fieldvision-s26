"""Build YOLO dataset: commons (teacher labels + query-tag prior) + site photos (teacher + manual fixes).
Site photos split 70/30 so validation measures the real mine; ~10% commons also in val.
usage: python build_dataset.py   (run from train/)
"""
import os,csv,random,shutil
random.seed(26)
CLASSES=['excavator','dump_truck','bulldozer','wheel_loader','person','car'];TAG={c:i for i,c in enumerate(CLASSES)}
OUT='data/ds';shutil.rmtree(OUT,ignore_errors=True)
for s in ('train','val'):
    os.makedirs(f'{OUT}/images/{s}');os.makedirs(f'{OUT}/labels/{s}')
def put(img,lab_lines,split):
    b=os.path.basename(img);shutil.copy(img,f'{OUT}/images/{split}/{b}')
    open(f'{OUT}/labels/{split}/{os.path.splitext(b)[0]}.txt','w').write('\n'.join(lab_lines))
n={'train':0,'val':0};fixed=0
# commons
tags={r['file']:r['tag'] for r in csv.DictReader(open('data/commons/attribution.csv',encoding='utf-8'))}
for f,tag in sorted(tags.items()):
    img=f'data/commons/images/{f}';lab=f'data/commons/labels/{os.path.splitext(f)[0]}.txt'
    if not os.path.exists(img) or not os.path.exists(lab):continue
    L=[l.split() for l in open(lab).read().split('\n') if l.strip()]
    mach=[l for l in L if int(l[0])<=3]
    if tag in ('bulldozer','wheel_loader'):           # teacher cannot tell these apart -> trust the search term
        for l in mach:
            if int(l[0])!=TAG[tag]:l[0]=str(TAG[tag]);fixed+=1
    elif tag in TAG and mach:                          # excavator / dump_truck: largest machine box follows the search term
        big=max(mach,key=lambda l:float(l[3])*float(l[4]))
        if int(big[0])!=TAG[tag]:big[0]=str(TAG[tag]);fixed+=1
    if not L:continue                       # skip unlabeled web images (may contain unlabeled machines)
    s='val' if random.random()<0.1 else 'train';put(img,[' '.join(l) for l in L],s);n[s]+=1
# site
site=sorted(f for f in os.listdir('data/site/images'));random.shuffle(site)
for k,f in enumerate(site):
    lab=f'data/site/labels/{os.path.splitext(f)[0]}.txt'
    L=[l for l in open(lab).read().split('\n') if l.strip()]
    s='val' if k<int(len(site)*0.3) else 'train';put(f'data/site/images/{f}',L,s);n[s]+=1
open(f'{OUT}/data.yaml','w').write(f"path: {os.path.abspath(OUT)}\ntrain: images/train\nval: images/val\nnames:\n"+''.join(f"  {i}: {c}\n" for i,c in enumerate(CLASSES)))
cnt=[0]*6
for s in ('train','val'):
    for f in os.listdir(f'{OUT}/labels/{s}'):
        for l in open(f'{OUT}/labels/{s}/{f}'):
            if l.strip():cnt[int(l.split()[0])]+=1
print(n,'tag-prior fixes',fixed,dict(zip(CLASSES,cnt)))
