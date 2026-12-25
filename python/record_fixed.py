import os, shutil, sys
home = os.environ.get("SUMO_HOME") or os.path.dirname(os.path.dirname(shutil.which("sumo")))
sys.path.append(os.path.join(home, "tools"))
import traci
from recorder import Recorder

NAMES = {0: "North-South GREEN", 1: "yellow", 2: "all red",
         3: "East-West GREEN", 4: "yellow", 5: "all red"}

traci.start(["sumo-gui", "-c", "sumo/cross.sumocfg", "--window-size", "900,700", "--no-warnings"])
rec = Recorder(traci)
for step in range(240):                         # 240 s = 3 full cycles
    traci.simulationStep()
    phase = traci.trafficlight.getPhase("C")
    rec.snap(step, f"t = {step + 1:3d} s    {NAMES[phase]}")
rec.save("results/fixed_time.gif")
traci.close()
