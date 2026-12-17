"""Export trained weights to the web app: models/mine_yolo11n.onnx + .json, and check ONNX == PyTorch on site photos.
usage: python export_app.py WEIGHTS.pt [metrics-json-string]"""
import sys,os,json,shutil,glob,datetime
import numpy as np,onnxruntime as ort
from PIL import Image
from ultralytics import YOLO
W=sys.argv[1];N=416;APP=os.path.abspath('../models');os.makedirs(APP,exist_ok=True)
m=YOLO(W);onnx=m.export(format='onnx',imgsz=N,nms=True,simplify=True,opset=17,dynamic=False)
names=[m.names[i] for i in range(len(m.names))]
s=ort.InferenceSession(onnx)
def lb(im):  # same letterbox as the web app (centered, gray 114)
    w,h=im.size;k=min(N/w,N/h);c=Image.new('RGB',(N,N),(114,114,114))
    c.paste(im.resize((round(w*k),round(h*k)),Image.BILINEAR),(round((N-w*k)/2),round((N-h*k)/2)));return c,k,(N-w*k)/2,(N-h*k)/2
agree=tot=0
for f in sorted(glob.glob('data/site/images/*.jpg'))[::4]:
    im=Image.open(f).convert('RGB');c,k,px,py=lb(im)
    x=np.asarray(c,dtype=np.float32).transpose(2,0,1)[None]/255
    o=s.run(None,{s.get_inputs()[0].name:x})[0][0];o=o[o[:,4]>=0.4]
    p=m.predict(f,imgsz=N,conf=0.4,verbose=False)[0]
    a=sorted(names[int(c)] for c in o[:,5]);b=sorted(names[int(c)] for c in p.boxes.cls.tolist())
    tot+=1;agree+=a==b
print(f'onnx vs torch class lists agree {agree}/{tot}')
shutil.copy(onnx,os.path.join(APP,'mine_yolo11n.onnx'))
meta={'file':'mine_yolo11n.onnx','imgsz':N,'names':names,'trained':datetime.date.today().isoformat(),
      'base':'Ultralytics YOLO11n (AGPL-3.0)','data':'Zone 3 site photos + Wikimedia Commons (see models/ATTRIBUTION.csv)'}
if len(sys.argv)>2:meta['metrics']=json.loads(sys.argv[2])
json.dump(meta,open(os.path.join(APP,'mine_yolo11n.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('app model',os.path.getsize(os.path.join(APP,'mine_yolo11n.onnx'))//1024,'KB',names)
