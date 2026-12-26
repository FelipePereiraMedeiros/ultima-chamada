import numpy as np,sys
N=['root','hips','chest','head']+[a+s for s in 'RL' for a in ('ua','fa','ha','ul','ll')]+['cA','cB','cC','xA','xB','xC']
for n in sys.argv[1:] or 'criatura mumia dracula lobisomem sereia helsing medusa morgana noiva'.split():
    d=np.load(f'saida/{n}.npz'); p=d['p']; W=np.zeros((len(p),20)); np.add.at(W,(np.arange(len(p))[:,None],d['si']),d['sw']/255.); 
    for nome in ('tri','fio'):
        t=d[nome]; w=W[t]; df=np.max([np.abs(w[:,0]-w[:,1]).sum(1),np.abs(w[:,1]-w[:,2]).sum(1),np.abs(w[:,0]-w[:,2]).sum(1)],0); k=np.where(df>float(__import__('os').environ.get('L','1.1')))[0]; print(n,nome,len(k))
        c=p[t[k]].mean(1); seen={}
        for i,j in enumerate(k): a=N[W[t[j][0]].argmax()]+'/'+N[W[t[j][1]].argmax()]+'/'+N[W[t[j][2]].argmax()]; key=(a,d['id'][t[j][0]]); seen.setdefault(key,[]).append(c[i])
        for key,v in sorted(seen.items(),key=lambda x:-len(x[1]))[:6]: print('   ',key,len(v),np.mean(v,0).round(2))
