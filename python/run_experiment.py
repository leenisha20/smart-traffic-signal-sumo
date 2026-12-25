import argparse, json, os, shutil, statistics, sys
home = os.environ.get("SUMO_HOME") or os.path.dirname(os.path.dirname(shutil.which("sumo")))
sys.path.append(os.path.join(home, "tools"))
import traci
from controllers import CONTROLLERS

DEMAND = 1800                                   # vehicles arrive during the first 1800 s
LANES = ["N2C_0", "S2C_0", "E2C_0", "W2C_0"]    # the four approach lanes
KEYS = ["avg_wait", "max_wait", "avg_wait_NS", "avg_wait_EW", "avg_queue", "max_queue", "completed", "unfinished"]


def run(name, scenario, seed):
    traci.start(["sumo", "-c", "sumo/cross.sumocfg", "-r", f"sumo/{scenario}.rou.xml",
                 "--seed", str(seed), "--end", "7200", "--no-warnings", "--no-step-log"])
    ctrl = CONTROLLERS[name](traci)
    wait, route, done = {}, {}, set()
    q_sum = q_n = q_max = t = 0
    while traci.simulation.getMinExpectedNumber() > 0 and t < 7200:
        ctrl.step(t)
        traci.simulationStep()
        t += 1
        for v in traci.vehicle.getIDList():
            route.setdefault(v, traci.vehicle.getRouteID(v))
            wait[v] = wait.get(v, 0) + (traci.vehicle.getSpeed(v) < 0.1)   # 1 s step
        halting = [traci.lane.getLastStepHaltingNumber(l) for l in LANES]
        if t <= DEMAND:
            q_sum += sum(halting)
            q_n += 1
        q_max = max(q_max, max(halting))
        done.update(traci.simulation.getArrivedIDList())
    traci.close()
    ns = [w for v, w in wait.items() if route[v] in ("NS", "SN")]
    ew = [w for v, w in wait.items() if route[v] in ("EW", "WE")]
    return dict(avg_wait=statistics.mean(wait.values()), max_wait=max(wait.values()),
                avg_wait_NS=statistics.mean(ns), avg_wait_EW=statistics.mean(ew),
                avg_queue=q_sum / q_n, max_queue=q_max,
                completed=len(done), unfinished=len(wait) - len(done))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("controller", choices=list(CONTROLLERS))
    ap.add_argument("--scenarios", nargs="*", default=["light", "heavy", "uneven"])
    ap.add_argument("--seeds", type=int, default=5)
    a = ap.parse_args()
    os.makedirs("results/metrics", exist_ok=True)
    for sc in a.scenarios:
        runs = [run(a.controller, sc, s) for s in range(1, a.seeds + 1)]
        mean = {k: statistics.mean(r[k] for r in runs) for k in KEYS}
        std = {k: (statistics.stdev(r[k] for r in runs) if len(runs) > 1 else 0.0) for k in KEYS}
        json.dump(dict(controller=a.controller, scenario=sc, seeds=a.seeds, mean=mean, std=std, runs=runs),
                  open(f"results/metrics/{a.controller}_{sc}.json", "w"), indent=2)
        print(f"{a.controller:6s} {sc:7s} wait {mean['avg_wait']:5.1f} +- {std['avg_wait']:.1f} s | "
              f"longest {mean['max_wait']:4.0f} s | N-S {mean['avg_wait_NS']:5.1f} E-W {mean['avg_wait_EW']:5.1f} | "
              f"queue {mean['avg_queue']:4.1f} (max {mean['max_queue']:.0f}) | done {mean['completed']:.0f}", flush=True)
