"""Wildfire study (M4.0): what added sensor mass does to the v5 wing, stall and launch method.

Calibrated on the v5 baseline from the repo tools (weights.build_up, aero.stall):
  * structure mass ~ k^2.3 with uniform scale k (fit to weights.build_up at k = 1.0-1.2; solid XPS cores),
  * avionics + camera + wiring fixed, sensor payload p added,
  * propulsion (motor, ESC, pack) either kept (fewer ha per flight) or scaled with mass (100 ha kept),
  * design mass = as-built / 0.802 (v5 ratio, the 85 % rule plus margin),
  * stall ~ sqrt(design mass) / k (spot-checked with aero.stall: k 1.0 at 3.22 kg -> 11.34 m/s vs 11.48 here;
    k 1.2 at 2.59 kg -> 8.56 vs 8.58).
Run from the repo root: python tools/wildfire_payload_sweep.py
"""
import json
B0=dict(structure=0.643, fixed=0.12915+0.0945+0.0806, prop=0.49665)
BUILT0=sum(B0.values()); PF=B0['prop']/BUILT0; DR=1.8/BUILT0
def built(k,p,scale_prop=True):
    s=B0['structure']*k**2.3
    if scale_prop: return (s+B0['fixed']+p)/(1-PF)
    return s+B0['fixed']+p+B0['prop']
def solve(p,vs_target,scale_prop=True):
    k=1.0
    for _ in range(400):
        m=built(k,p,scale_prop)*DR
        k_new=(m/1.8)**0.5*8.58/vs_target
        if abs(k_new-k)<1e-7: break
        k=0.5*k+0.5*k_new
        if k>4: return None
    m=built(k,p,scale_prop)*DR
    return dict(k=round(k,3),span=round(1.8*k,2),area=round(0.449*k*k,3),built=round(m/DR,2),design=round(m,2),
                wl=round(m/(0.449*k*k),2))
out=[]
for p in [0,0.15,0.3,0.5,0.75,1.0,1.5]:
    r=dict(p=p)
    for lbl,sp in [('fixed_prop',False),('fixed_scaled',True)]:
        m=built(1,p,sp)*DR; r[lbl]=dict(design=round(m,2),built=round(m/DR,2),vs=round(8.58*(m/1.8)**0.5,2))
    r['hand_8p6']=solve(p,8.58); r['hand_8p6_fixedprop']=solve(p,8.58,False)
    r['cat_11p5']=solve(p,11.5); r['cat_11p5_fixedprop']=solve(p,11.5,False)
    out.append(r); print(json.dumps(r))
json.dump(out,open('docs/wildfire_payload_sweep.json','w'),indent=1)
