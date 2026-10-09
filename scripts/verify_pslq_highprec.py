#!/usr/bin/env python3
import json
from pathlib import Path
import mpmath as mp
import phase2_investigation1_lis_pslq as pslq_mod


def main():
    mp.dps = 10000
    res = json.loads(Path('results/pslq_targeted_top3_extended.json').read_text())
    indices = [1, 2]
    for idx in indices:
        entry = res[idx]
        coeffs = entry['pslq_coeffs']
        params = tuple(entry['params'])
        pattern = lambda k,a1,b1,a2,b2,a3,b3,a4,b4: (a1/(10*k+b1) - a2/(10*k+b2) - a3/(10*k+b3) - a4/(10*k+b4))
        print(f"\nCandidate {idx}: params={params}\nRecomputing series at precision {mp.dps}")
        val = pslq_mod.series_evaluate(pattern, params, n_terms=20000, prec=mp.dps+200)
        basis = [mp.pi, mp.pi**2, mp.log(2), mp.log(3), mp.zeta(3), mp.zeta(5), mp.euler, mp.sqrt(2), mp.mpf(1)]
        v = [val] + basis
        comb = mp.mpf(0)
        for c, vi in zip(coeffs, v):
            comb += mp.mpf(c) * vi
        res_abs = abs(comb)
        print('residual_abs =', mp.nstr(res_abs,50))
        if res_abs == 0:
            print('residual exactly 0 (within mp arithmetic)')
        else:
            try:
                mag = mp.log(res_abs,10)
                print('residual log10 =', mp.nstr(mag,10))
            except Exception as e:
                print('could not compute log10 of residual:', e)


if __name__ == '__main__':
    main()
