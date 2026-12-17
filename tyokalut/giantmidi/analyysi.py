"""GiantMIDI-Piano -analyysi Pimputinta varten. Aja: python3 -I analyysi.py"""
import numpy as np, json, pickle, sys
from multiprocessing import Pool
DT = np.dtype([('f','<i4'),('on','<f4'),('dur','<f4'),('p','u1'),('v','u1'),('pad','<u2')])
MAJ = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
MIN = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
DEG_MAJ = np.array([0,-1,1,-1,2,3,-1,4,-1,5,-1,6])
DEG_MIN = np.array([0,-1,1,2,-1,3,-1,4,5,5,6,6])     # 9 ja 11 = korotetut 6. ja 7. aste
K = 8            # askeleet -8..8
NB = 2*K+1

def avain(pc):
    best = (-9, 0, 0)
    for t in range(12):
        for m, prof in ((0, MAJ), (1, MIN)):
            c = np.corrcoef(pc, np.roll(prof, t))[0, 1]
            if c > best[0]: best = (c, t, m)
    return best

def diat(p, tonic, mode):
    rel = (p.astype(np.int32) - tonic)
    d = (DEG_MIN if mode else DEG_MAJ)[rel % 12]
    return np.where(d >= 0, (rel // 12) * 7 + d, -10**6), d >= 0

def linja(on, p, tonic, mode):
    """Peräkkäisten nuottien diatoniset askeleet; katko, jos tauko > 1 s tai kromaattinen sävel."""
    di, ok = diat(p, tonic, mode)
    ioi = np.diff(on)
    st = np.diff(di)
    kelpo = ok[1:] & ok[:-1] & (ioi < 1.0) & (np.abs(st) <= K)
    return st, kelpo, ioi

def tilastot(st, kelpo):
    s = st + K
    h = np.bincount(s[kelpo], minlength=NB)[:NB]
    k2 = kelpo[1:] & kelpo[:-1]
    tr = np.bincount((s[:-1] * NB + s[1:])[k2], minlength=NB*NB)[:NB*NB]
    k3 = k2[1:] & kelpo[:-2]
    ng = np.bincount((s[:-2] * NB * NB + s[1:-1] * NB + s[2:])[k3], minlength=NB**3)[:NB**3]
    return h, tr, np.minimum(ng, 65535).astype(np.uint16)

def yksi(args):
    fid, lo, hi = args
    a = np.memmap('nuotit.bin', dtype=DT, mode='r')[lo:hi]
    if len(a) < 50: return None
    o = np.argsort(a['on'], kind='stable')
    on, dur, p, v = a['on'][o].astype(np.float64), a['dur'][o].astype(np.float64), a['p'][o], a['v'][o]
    pituus = float((on + dur).max())
    pc = np.bincount(p % 12, weights=np.minimum(dur, 2.0), minlength=12)
    corr, tonic, mode = avain(pc)
    # viipaleet: samanaikaisina alkavat nuotit (ketjutus 30 ms)
    uusi = np.r_[True, np.diff(on) > 0.03]
    sid = np.cumsum(uusi) - 1
    alku = np.nonzero(uusi)[0]
    ns = len(alku)
    koko = np.diff(np.r_[alku, len(on)])
    son = on[alku]
    ylin = np.maximum.reduceat(p, alku); alin = np.minimum.reduceat(p, alku)
    hajonta = np.maximum.reduceat(on, alku) - son
    # käsien raja: viipaleiden keskikorkeuden liukuva mediaani, rajattu välille 52..68
    keski = np.add.reduceat(p.astype(np.float64), alku) / koko
    from scipy.ndimage import median_filter
    raja = np.clip(median_filter(keski, size=41, mode='nearest'), 52, 68)
    rajan = raja[sid]
    oik = p >= rajan
    # melodia = ylin sävel viipaleissa, joissa on oikean käden nuotti; basso = alin vasemman
    mk = ylin >= raja; bk = alin < raja
    res = {'fid': fid, 'n': len(on), 'pituus': pituus, 'tonic': tonic, 'mode': mode, 'corr': corr}
    for nimi, mask, pp in (('mel', mk, ylin), ('bas', bk, alin)):
        st, kelpo, ioi = linja(son[mask], pp[mask], tonic, mode)
        if len(st) < 5:
            res[nimi] = None; continue
        h, tr, ng = tilastot(st, kelpo)
        semi = np.abs(np.diff(pp[mask].astype(np.int32)))[ioi < 1.0]
        res[nimi] = (h, tr, ng)
        res[nimi + '_semi'] = float(semi.mean()) if len(semi) else 0.0
        if nimi == 'mel':
            # IOI-suhteet (rytmi ilman tempoa)
            k = (ioi[:-1] > 0.05) & (ioi[:-1] < 2) & (ioi[1:] > 0.05) & (ioi[1:] < 2)
            r = np.log2(ioi[1:][k] / ioi[:-1][k])
            res['ioir'] = np.histogram(r, bins=61, range=(-3.05, 3.05))[0]
            # artikulaatio: kesto / IOI
            md = dur[alku][mask][:-1]
            ka = (ioi > 0.05) & (ioi < 1.0)
            res['artik'] = np.histogram(md[ka] / ioi[ka], bins=40, range=(0, 2))[0]
            # tasaisuus: 8 nuotin ikkunat nopeissa juoksutuksissa
            mv = v[alku][mask].astype(np.float64)
            m8 = (len(ioi) // 8) * 8
            if m8:
                w = ioi[:m8].reshape(-1, 8); wv = mv[:m8].reshape(-1, 8)
                kw = (w.max(1) < 0.3) & (w.min(1) > 0.05) & (w.max(1) / w.min(1) < 1.6)
                res['cv'] = np.histogram(w[kw].std(1) / w[kw].mean(1), bins=40, range=(0, 0.4))[0]
                res['velsd'] = np.histogram(wv[kw].std(1), bins=40, range=(0, 40))[0]
            else:
                res['cv'] = np.zeros(40, int); res['velsd'] = np.zeros(40, int)
    # soinnut käsittäin: muoto bittimaskina alimmasta sävelestä
    koodit = []
    for kasi, km in ((0, oik), (1, ~oik)):
        ps, ss = p[km].astype(np.int64), sid[km]
        if len(ps) < 3: continue
        o2 = np.lexsort((ps, ss)); ps, ss = ps[o2], ss[o2]
        a2 = np.nonzero(np.r_[True, np.diff(ss) > 0])[0]
        low = np.minimum.reduceat(ps, a2)
        rel = ps - np.repeat(low, np.diff(np.r_[a2, len(ps)]))
        ok = rel <= 14
        bits = np.where(ok, 1 << np.minimum(rel, 14), 0)
        m = np.bitwise_or.reduceat(bits, a2)
        allok = np.minimum.reduceat(ok.astype(np.int8), a2) == 1
        pop = np.array([bin(x).count('1') for x in range(1 << 15)], dtype=np.int8)[m]
        k = allok & (pop >= 2)
        koodit.append(((kasi * 2 + mode) * 12 + (low[k] - tonic) % 12) * 32768 + m[k])
    if koodit:
        u, c = np.unique(np.concatenate(koodit), return_counts=True)
        res['soinnut'] = (u, c)
    # soinnun alkujen hajonta (≥3 nuottia)
    res['hajonta'] = np.histogram(hajonta[koko >= 3], bins=40, range=(0, 0.2))[0]
    # vaikeuspiirteet
    di, okd = diat(p, tonic, mode)
    span = (np.maximum.reduceat(np.where(oik, p, 0), alku).astype(int) -
            np.minimum.reduceat(np.where(oik, p, 127), alku).astype(int))
    span = span[span >= 0]
    res['piirteet'] = dict(
        nps=len(on) / pituus, vps=ns / pituus, poly=float(koko.mean()),
        p5=float(np.percentile(p, 5)), p95=float(np.percentile(p, 95)),
        krom=float(1 - okd.mean()), vel=float(v.mean()), velsd=float(v.std()),
        span95=float(np.percentile(span, 95)) if len(span) else 0.0,
        nopea=float((np.diff(son) < 0.12).mean()))
    res['pcs'] = pc
    res['pitch'] = np.bincount(p, minlength=128)
    return res

if __name__ == '__main__':
    a = np.memmap('nuotit.bin', dtype=DT, mode='r')
    f = np.asarray(a['f'])
    rajat = np.searchsorted(f, np.arange(f.max() + 2))
    tehtavat = [(i, int(rajat[i]), int(rajat[i + 1])) for i in range(len(rajat) - 1)]
    with Pool(2) as pool:
        tulokset = [r for r in pool.imap(yksi, tehtavat, chunksize=40) if r]
    pickle.dump(tulokset, open('tulokset.pkl', 'wb'), protocol=4)
    print('valmis', len(tulokset))
