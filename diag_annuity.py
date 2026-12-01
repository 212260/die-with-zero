import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from die_with_zero_model import Params
import die_with_zero_annuity as ann
p = Params()
pol = ann.AnnuityPolicy(p, 0.0, "diag")
Wg = pol.Wg
for W0 in (3.0, 6.0, 12.0):
    print("W65 =", W0)
    for al in (0, 0.2, 0.5, 1.0):
        g = al * W0 / pol.F
        Wr = (1 - al) * W0
        Vg = [np.interp(Wr, Wg, pol.Vr[i]) for i in range(len(ann.G_GRID))]
        v = np.interp(g, ann.G_GRID, Vg)
        print(f"  alpha={al:.1f}  g={g:.3f}  value={v:.3f}")
print("alpha policy at W=3,6,12:", [float(np.interp(w, Wg, pol.alpha)) for w in (3, 6, 12)])
