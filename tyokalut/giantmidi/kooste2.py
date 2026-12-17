import numpy as np, pickle, collections
R = pickle.load(open('tulokset.pkl','rb')); T=pickle.load(open('tasot.pkl','rb')); q=T['q']
def S(k, mask=None): return sum(r[k] for i,r in enumerate(R) if k in r and (mask is None or mask[i]))
# IOI-suhteet
h=S('ioir').astype(float); h/=h.sum(); x=np.linspace(-3,3,61)
nimet={-2:'1:4',-1.6:'1:3',-1:'1:2 (nopeutuu 2x)',-0.6:'2:3',0:'1:1 (sama)',0.6:'3:2',1:'2:1 (hidastuu 2x)',1.6:'3:1',2:'4:1'}
print('RYTMI: peräkkäisten nuottivälien suhde (melodia)')
for c,n in nimet.items():
    m=np.abs(x-c)<=0.25; print(f'  {n:22} {h[m].sum()*100:5.1f}%')
for g in (0,4):
    hg=S('ioir',q==g).astype(float); hg/=hg.sum(); print(f'   taso {g+1}: sama {hg[np.abs(x)<=0.25].sum()*100:.0f}%  2x {hg[np.abs(np.abs(x)-1)<=0.25].sum()*100:.0f}%  3x {hg[np.abs(np.abs(x)-1.6)<=0.25].sum()*100:.0f}% 4x {hg[np.abs(np.abs(x)-2)<=0.25].sum()*100:.0f}%')
print('  histogrammi:', ' '.join(f'{v*100:.1f}' for v in h[10:51]))
# tasaisuus
cv=S('cv').astype(float); c=np.cumsum(cv)/cv.sum(); xs=np.arange(40)*0.01+0.01
print('\nTASAISUUS juoksutuksissa (IOI:n vaihtelukerroin, 8 nuotin ikkunat), n=',int(cv.sum()))
for p in (0.1,0.25,0.5,0.75,0.9): print(f'  {int(p*100)}. prosenttipiste: {xs[np.searchsorted(c,p)]*100:.0f}%')
vs=S('velsd').astype(float); c=np.cumsum(vs)/vs.sum()
print('  velocityn hajonta samoissa ikkunoissa: mediaani', np.searchsorted(c,.5)+1, ' 25–75 %:', np.searchsorted(c,.25)+1, np.searchsorted(c,.75)+1)
hj=S('hajonta').astype(float); c=np.cumsum(hj)/hj.sum()
print('\nSOINNUN ÄÄNTEN HAJONTA (≥3 nuottia, ms):', {int(p*100): int((np.searchsorted(c,p)+1)*5) for p in (.5,.75,.9,.95,.99)})
ar=S('artik').astype(float); c=np.cumsum(ar)/ar.sum()
print('ARTIKULAATIO kesto/IOI: ', {int(p*100): round((np.searchsorted(c,p)+1)*0.05,2) for p in (.1,.25,.5,.75,.9)}, ' legato-päällekkäisyys (>1.0):', f'{ar[20:].sum()/ar.sum()*100:.0f}%')
# soinnut
tot=np.zeros(4*12*32768, dtype=np.int64)
for r in R:
    if 'soinnut' in r: np.add.at(tot, r['soinnut'][0], r['soinnut'][1])
tot=tot.reshape(2,2,12,32768)   # käsi, moodi, alin aste (pc), muoto
def muoto(m): return tuple(i for i in range(1,15) if m>>i&1)
NIM={(4,7):'duuri perusm.',(3,7):'molli perusm.',(3,8):'duuri 1. käänn.',(4,9):'molli 1. käänn.',(5,9):'duuri 2. käänn.',(5,8):'molli 2. käänn.',
     (3,6):'vähennetty',(4,8):'ylinouseva',(4,7,10):'dom7',(4,7,11):'maj7',(3,7,10):'m7',(3,6,9):'dim7',(4,7,12):'duuri+okt',(3,7,12):'molli+okt',(7,12):'kvintti+okt',
     (12,):'oktaavi',(7,):'kvintti',(4,):'suuri terssi',(3,):'pieni terssi',(8,):'pieni seksti',(9,):'suuri seksti',(5,):'kvartti',(2,):'suuri sekunti',(1,):'pieni sekunti',(6,):'tritonus',(10,):'pieni septimi',(11,):'suuri septimi',
     (3,5,8):'dom7 1.k (ilman?)',(4,10):'dom7 ilman kvinttiä',(2,6,9):'dom7 3. käänn.',(3,6,8):'dom7 1. käänn.',(3,5,9):'dom7 2. käänn.',(5,12):'kvartti+okt',(4,12):'terssi+okt',(3,12):'p.terssi+okt',(8,12):'seksti+okt',(9,12):'s.seksti+okt'}
for kasi,kn in ((0,'OIKEA KÄSI'),(1,'VASEN KÄSI')):
    m=tot[kasi].sum((0,1)); pop=np.array([bin(x).count('1')-1 for x in range(32768)])
    for koko,ot in ((1,'kaksi ääntä'),(2,'kolme ääntä'),(3,'neljä ääntä')):
        mm=np.where(pop==koko, m, 0); s=mm.sum(); top=np.argsort(-mm)[:10]
        print(f'\n{kn}, {ot} (yht. {s/1e6:.2f} milj., {s/m.sum()*100:.0f}% käden otteista):')
        print('  '+', '.join(f'{NIM.get(muoto(t), muoto(t))} {mm[t]/s*100:.0f}%' for t in top))
# kolmisointujen asteet duurissa: perusmuoto ja käännökset -> pohjasävelen aste
ROM={0:'I',2:'ii',4:'iii',5:'IV',7:'V',9:'vi',11:'vii°'}
juuri={(4,7):0,(3,7):0,(3,8):8,(4,9):9,(5,9):5,(5,8):5,(3,6):0}
c=collections.Counter()
for kasi in (0,1):
    for low in range(12):
        for sh,off in juuri.items():
            mk=sum(1<<i for i in sh)|1
            n=tot[kasi,0,low,mk]
            root=(low+off)%12
            laatu='M' if sh in ((4,7),(3,8),(5,9)) else ('dim' if sh==(3,6) else 'm')
            c[(root,laatu)]+=n
s=sum(c.values())
print('\nKOLMISOINNUT DUURISSA asteittain (kaikki käännökset):')
print('  '+', '.join(f"{ROM.get(r,'b'+str(r))}{'' if (l=='M')==(r in (0,5,7)) or l=='dim' else '('+l+')'} {n/s*100:.0f}%" for (r,l),n in c.most_common(12)))
inv=collections.Counter()
for sh in juuri:
    mk=sum(1<<i for i in sh)|1; inv[NIM[sh]]+=tot[:,:,:,mk].sum()
s=sum(inv.values()); print('  muodot:', ', '.join(f'{k} {v/s*100:.0f}%' for k,v in inv.most_common()))
pit=S('pitch'); c=np.cumsum(pit)/pit.sum()
print('\nSÄVELALA: 1–99 %:', np.searchsorted(c,.01), np.searchsorted(c,.99), ' 10–90 %:', np.searchsorted(c,.1), np.searchsorted(c,.9), ' diskanttiviivaston (64–77) osuus', f'{pit[64:78].sum()/pit.sum()*100:.0f}%', 'bassoviivaston (43–57)', f'{pit[43:58].sum()/pit.sum()*100:.0f}%', 'välissä 58–63', f'{pit[58:64].sum()/pit.sum()*100:.0f}%')
