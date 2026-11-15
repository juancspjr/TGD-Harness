import subprocess, sys, pathlib, hashlib
R = pathlib.Path(r"C:\Users\juancarlos\TGD\taller")
outs = []
for i in (1, 2):
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py"],
                       cwd=R, capture_output=True, text=True)
    outs.append(r.stdout)
    ver = [l for l in r.stdout.splitlines() if l.startswith("VEREDICTO")]
    print(f"corrida {i}: exit={r.returncode} · {ver[0] if ver else '(sin veredicto)'}")
print("A==B:", outs[0] == outs[1])
print("sha c1:", hashlib.sha256(outs[0].encode()).hexdigest()[:16])
print("sha c2:", hashlib.sha256(outs[1].encode()).hexdigest()[:16])
pathlib.Path(r"C:\Users\juancarlos\TGD\estado\C2_G4_VALIDATE_X2.txt").write_text(outs[0], encoding="utf-8")