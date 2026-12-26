from PIL import Image; import numpy as np, cv2
a=np.asarray(Image.open('/tmp/f_nor.png').convert('RGB')).copy(); n=a/127.5-1; ruim=(n[...,2]<.35)|(abs(np.linalg.norm(n,axis=2)-1)>.12); print('ruins',ruim.mean())
ok=(~ruim).astype(np.float32); b=a.astype(np.float32)*ok[...,None]; bl=cv2.GaussianBlur(b,(0,0),4); w=cv2.GaussianBlur(ok,(0,0),4); f=np.where(w[...,None]>1e-3,bl/np.maximum(w,1e-3)[...,None],np.array([127.5,127.5,255.])); a[ruim]=f[ruim].clip(0,255)
Image.fromarray(a).save('../cena/t/f_n.webp',quality=88,method=5); Image.open('/tmp/f_ao.png').convert('L').save('../cena/t/f_ao.webp',quality=80)
