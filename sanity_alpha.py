import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dataclasses import replace
import die_with_zero_annuity as ann, num_validation as nv
if __name__ == "__main__":
    p = replace(nv.base(), gamma=2.0)
    r = ann.simulate_ann(p, ann.AnnuityPolicy(p, 0.0, "a"), seed=100)
    print(len(r["alpha"]), r["alive65"].mean(), r["alpha"].mean(), "(修正前 65歲存活者平均 0.315、全體 0.277)")
