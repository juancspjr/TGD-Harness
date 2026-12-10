
import sys, os, time, json
sys.path.insert(0, "C:/Users/juancarlos/TGD/taller/01_Motor_SSoT")
import tgd_battery_f16 as F
orig = F._correr
def traced(cmd, cwd):
    print("F16_CALL", time.strftime("%H:%M:%S"), " ".join(map(str,cmd))[:180], flush=True)
    t=time.time()
    r=orig(cmd,cwd)
    print("F16_DONE", round(time.time()-t,2), " ".join(map(str,cmd))[:90], flush=True)
    return r
F._correr = traced
sys.argv = ["tgd_battery_f16.py", "--json"]
F.main()
