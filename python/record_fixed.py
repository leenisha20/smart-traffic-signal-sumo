import os, shutil, sys
home = os.environ.get("SUMO_HOME") or os.path.dirname(os.path.dirname(shutil.which("sumo")))
sys.path.append(os.path.join(home, "tools"))
import traci
from recorder import Recorder

NAMES = {0: "North-South GREEN", 1: "yellow", 2: "all red",
         3: "East-West GREEN", 4: "yellow", 5: "all red"}

traci.start(["sumo-gui", "-c", "sumo/cross.sumocfg", "--start", "--window-size", "900,700", "--no-warnings"])
cx, cy = traci.junction.getPosition("C")        # where the intersection really is
rec = Recorder(traci, bounds=(cx - 110, cy - 110, cx + 110, cy + 110))
for step in range(240):                         # 240 s = 3 full cycles
    traci.simulationStep()
    phase = traci.trafficlight.getPhase("C")
    rec.snap(step, f"t = {step + 1:3d} s    {NAMES[phase]}")
traci.simulationStep()                          # one more step so the last frame gets written
rec.save("results/fixed_time.gif")
traci.close()
