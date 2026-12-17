import numpy as np, pickle, json, re, collections
R = pickle.load(open('tulokset.pkl','rb'))
files=[l.strip()[6:-4] for l in open('lista.txt')]
K=8; NB=17
N=['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']
P={k:np.array([r['piirteet'][k] for r in R]) for k in R[0]['piirteet']}
def z(x): return (x-np.median(x))/(np.percentile(x,84)-np.percentile(x,16)+1e-9)*2
leap=np.array([ (lambda h: 1-h[K-1:K+2].sum()/max(1,h.sum()))(r['mel'][0]) if r['mel'] else 0.5 for r in R])
vaikeus = z(np.log(P['vps'])) + 0.7*z(P['poly']) + 0.7*z(P['krom']) + 0.5*z(P['p95']-P['p5']) + 0.5*z(P['span95']) + 0.5*z(leap) + 0.7*z(P['nopea'])
q=np.searchsorted(np.percentile(vaikeus,[20,40,60,80]), vaikeus)
print('piirteiden mediaanit tasoittain (1 helpoin):')
for g in range(5):
    m=q==g
    print(g+1, f"n={m.sum()} viipaletta/s {np.median(P['vps'][m]):.1f} poly {np.median(P['poly'][m]):.2f} krom {np.median(P['krom'][m])*100:.0f}% ala {np.median((P['p95']-P['p5'])[m]):.0f} span95 {np.median(P['span95'][m]):.0f} hyppyjä {np.median(leap[m])*100:.0f}%")
order=np.argsort(vaikeus)
print('\nHELPOIMMAT:'); [print('  ',files[R[i]['fid']][:80]) for i in order[:25]]
print('VAIKEIMMAT:'); [print('  ',files[R[i]['fid']][:80]) for i in order[-12:]]
def comp(n):
    o=n.split(', '); return o[0]+', '+o[1] if len(o)>2 else o[0]
cv=collections.defaultdict(list)
for i,r in enumerate(R): cv[comp(files[r['fid']])].append(vaikeus[i])
cs=sorted((np.median(v),k,len(v)) for k,v in cv.items() if len(v)>=15)
print('\nSäveltäjät helpoimmasta (≥15 kpl):'); print([ (k,round(float(m),1)) for m,k,n in cs[:15]]); print('...vaikeimmat', [(k,round(float(m),1)) for m,k,n in cs[-10:]])
# sävellajit
kc=collections.Counter((N[r['tonic']]+('m' if r['mode'] else '')) for r in R)
print('\nSävellajit:', kc.most_common(24))
kc1=collections.Counter((N[r['tonic']]+('m' if r['mode'] else '')) for i,r in enumerate(R) if q[i]==0)
print('Helpoimman viidenneksen sävellajit:', kc1.most_common(10))
# askeltilastot
def summa(nimi, idx, mask=None):
    out=None
    for i,r in enumerate(R):
        if mask is not None and not mask[i]: continue
        if r[nimi] is None: continue
        x=r[nimi][idx].astype(np.int64)
        out = x.copy() if out is None else out+x
    return out
nimet={0:'toisto',1:'sekunti',2:'terssi',3:'kvartti',4:'kvintti',5:'seksti',6:'septimi',7:'oktaavi',8:'nooni'}
for nimi,otsikko in (('mel','MELODIA (ylin ääni)'),('bas','BASSO (alin ääni)')):
    h=summa(nimi,0).astype(float); h/=h.sum()
    print(f'\n{otsikko}: diatoninen liike')
    for s in range(0,9):
        if s==0: print(f'  {nimet[s]:8} {h[K]*100:5.1f}%')
        else: print(f'  {nimet[s]:8} ylös {h[K+s]*100:5.1f}%  alas {h[K-s]*100:5.1f}%')
    for g in (0,4):
        hg=summa(nimi,0,q==g).astype(float); hg/=hg.sum()
        print(f'   taso {g+1}: toisto {hg[K]*100:.0f}% sekunti {(hg[K-1]+hg[K+1])*100:.0f}% terssi {(hg[K-2]+hg[K+2])*100:.0f}% kvartti+ {(1-hg[K-2:K+3].sum())*100:.0f}%')
    tr=summa(nimi,1).reshape(NB,NB).astype(float)
    print('  mitä seuraa (ehdollinen todennäköisyys):')
    for prev in (1,-1,2,-2,3,-3,4,-4,7,-7):
        row=tr[prev+K]/tr[prev+K].sum(); top=np.argsort(-row)[:4]
        print(f'   edellinen {prev:+d}: '+', '.join(f'{t-K:+d} {row[t]*100:.0f}%' for t in top), f'| suunta vaihtuu {row[:K].sum()*100 if prev>0 else row[K+1:].sum()*100:.0f}%')
    ng=summa(nimi,2); tot=ng.sum(); top=np.argsort(-ng)[:30]
    print('  yleisimmät 4 nuotin kuviot (askeleet):')
    print('   '+'  '.join(f'[{t//(NB*NB)-K:+d}{(t//NB)%NB-K:+d}{t%NB-K:+d}] {ng[t]/tot*100:.1f}%' for t in top))
    print('   30 yleisintä kattaa', f'{ng[top].sum()/tot*100:.0f}%', ' 100 yleisintä', f'{np.sort(ng)[::-1][:100].sum()/tot*100:.0f}%', ' 300:', f'{np.sort(ng)[::-1][:300].sum()/tot*100:.0f}%')
pickle.dump(dict(vaikeus=vaikeus,q=q),open('tasot.pkl','wb'))
