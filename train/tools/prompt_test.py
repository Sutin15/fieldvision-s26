import csv,os,collections
from ultralytics import YOLOWorld
tags={r['file']:r['tag'] for r in csv.DictReader(open('data/commons/attribution.csv',encoding='utf-8'))}
groups=collections.defaultdict(list)
for f,t in tags.items():
    if t in('excavator','dump_truck','bulldozer','wheel_loader') and os.path.exists('data/commons/images/'+f):groups[t].append('data/commons/images/'+f)
site_doz=['data/site/images/site_075.jpg','data/site/images/site_076.jpg','data/site/images/site_078.jpg']
SETS={
 'A_current':[('excavator',0),('hydraulic excavator',0),('dump truck',1),('mining haul truck',1),('tipper truck',1),('bulldozer',2),('crawler dozer',2),('wheel loader',3),('front end loader',3)],
 'B_simple':[('excavator',0),('dump truck',1),('bulldozer',2),('wheel loader',3)],
 'C_descr':[('hydraulic excavator with long boom arm and bucket',0),('dump truck with tipping cargo bed',1),('crawler bulldozer with flat front blade',2),('wheel loader with large front bucket',3)],
 'D_mix':[('excavator',0),('backhoe digger',0),('dump truck',1),('bulldozer',2),('dozer blade',2),('wheel loader',3)],
}
m=YOLOWorld('yolov8x-worldv2.pt')
for nm,P in SETS.items():
    m.set_classes([p for p,_ in P]);res={}
    for t,fs in list(groups.items())+[('bulldozer_site',site_doz)]:
        want={'excavator':0,'dump_truck':1,'bulldozer':2,'wheel_loader':3,'bulldozer_site':2}[t];hit=tot=0
        for r in m.predict(fs[:40],conf=0.15,iou=0.5,agnostic_nms=True,imgsz=960,verbose=False,device=0):
            if not len(r.boxes):continue
            b=max(zip(r.boxes.xywh.tolist(),r.boxes.cls.tolist()),key=lambda z:z[0][2]*z[0][3])
            tot+=1;hit+=P[int(b[1])][1]==want
        res[t]=f'{hit}/{tot}'
    print(nm,res)
