"""Teacher auto-labels: YOLO-World (open vocabulary) -> YOLO txt labels for our mining classes.
usage: python autolabel.py IMG_DIR [CONF]
writes IMG_DIR/../labels/*.txt and IMG_DIR/../preview/*.jpg
"""
import sys,os
from ultralytics import YOLOWorld
from PIL import Image,ImageDraw
CLASSES=['excavator','dump_truck','bulldozer','wheel_loader','person','car']
PROMPTS=[('hydraulic excavator with long boom arm and bucket',0),('dump truck with tipping cargo bed',1),
         ('crawler bulldozer with flat front blade',2),('wheel loader with large front bucket',3),
         ('person',4),('pickup truck',5),('car',5)]   # descriptive prompts won a tag-agreement test (tools/prompt_test.py)
COL=['#f2b705','#ff7b72','#d2a8ff','#3fb950','#58a6ff','#79c0ff']
img_dir=sys.argv[1];conf=float(sys.argv[2]) if len(sys.argv)>2 else 0.30
root=os.path.dirname(img_dir.rstrip('/\\'));lab=os.path.join(root,'labels');pv=os.path.join(root,'preview')
os.makedirs(lab,exist_ok=True);os.makedirs(pv,exist_ok=True)
m=YOLOWorld('yolov8x-worldv2.pt');m.set_classes([p for p,_ in PROMPTS])
fs=sorted(f for f in os.listdir(img_dir) if f.lower().endswith(('.jpg','.jpeg','.png')))
stats=[0]*len(CLASSES);empty=0
for k in range(0,len(fs),16):
    batch=[os.path.join(img_dir,f) for f in fs[k:k+16]]
    for path,r in zip(batch,m.predict(batch,conf=conf,iou=0.5,agnostic_nms=True,imgsz=960,verbose=False,device=0)):
        h,w=r.orig_shape;lines=[];im=Image.open(path).convert('RGB');dr=ImageDraw.Draw(im)
        for b,c,s in zip(r.boxes.xyxy.tolist(),r.boxes.cls.tolist(),r.boxes.conf.tolist()):
            cid=PROMPTS[int(c)][1];x1,y1,x2,y2=b
            if (x2-x1)*(y2-y1)<0.0005*w*h:continue        # ignore specks
            lines.append(f"{cid} {(x1+x2)/2/w:.6f} {(y1+y2)/2/h:.6f} {(x2-x1)/w:.6f} {(y2-y1)/h:.6f}");stats[cid]+=1
            dr.rectangle(b,outline=COL[cid],width=max(3,w//250));dr.text((x1+4,y1+4),f"{CLASSES[cid]} {s:.2f}",fill=COL[cid])
        if not lines:empty+=1
        stem=os.path.splitext(os.path.basename(path))[0]
        open(os.path.join(lab,stem+'.txt'),'w').write('\n'.join(lines))
        im.thumbnail((640,640));im.save(os.path.join(pv,stem+'.jpg'),quality=80)
print('images',len(fs),'no-box',empty);print({c:n for c,n in zip(CLASSES,stats)})
