# triângulos que o golpe estica: gira o braço direito 80° para a frente e compara arestas
import numpy as np,sys,os
D=os.environ.get('SAIDA','/home/claude/gente_saida')
for n in sys.argv[1:]:
    d=np.load(f'{D}/{n}.npz'); p=d['p'].astype(float); W=np.zeros((len(p),20)); np.add.at(W,(np.arange(len(p))[:,None],d['si']),d['sw']/255.); W/=W.sum(1)[:,None]+1e-9
    for s,b in ((-1,[4,5,6]),(1,[9,10,11])):
        o=np.array([s*.19,0,1.42]); a=np.radians(80); R=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); w=W[:,b].sum(1)[:,None]; q=(p-o)@R.T+o; q=p*(1-w)+q*w
        for nome in('tri','fio'):
            t=d[nome]; e0=np.stack([np.linalg.norm(p[t[:,i]]-p[t[:,(i+1)%3]],axis=1) for i in range(3)],1).max(1); e1=np.stack([np.linalg.norm(q[t[:,i]]-q[t[:,(i+1)%3]],axis=1) for i in range(3)],1).max(1); k=np.where(e1-e0>.07)[0]
            print(n,s,nome,len(k)); 
            for u in np.unique(d['id'][t[k][:,0]]): m=k[d['id'][t[k][:,0]]==u]; c=p[t[m]].mean(1); print('  id',u,len(m),'centro',c.mean(0).round(2),'min',c.min(0).round(2),'max',c.max(0).round(2))
