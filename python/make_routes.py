import random

DURATION = 1800                  # vehicles arrive for 30 minutes
SEED = 42
RATES = {                        # vehicles per hour on each approach
    "light":  dict(N=200, S=200, E=200, W=200),
    "heavy":  dict(N=700, S=700, E=525, W=525),
    "uneven": dict(N=150, S=150, E=600, W=600),
}
ROUTE = {"N": "NS", "S": "SN", "E": "EW", "W": "WE"}
EDGES = {"NS": "N2C C2S", "SN": "S2C C2N", "EW": "E2C C2W", "WE": "W2C C2E"}
CAP = {"N": 900, "S": 900, "E": 675, "W": 675}   # from Step 2: 1800 x green / cycle

print(f"{'scenario':8s} {'approach':8s} {'veh/h':>6s} {'capacity':>8s} {'X':>5s}")
for name, rates in RATES.items():
    rng = random.Random(SEED)
    cars = []
    for a, vph in rates.items():
        t = rng.expovariate(vph / 3600)          # random gaps between arrivals
        while t < DURATION:
            cars.append((round(t, 1), a))
            t += rng.expovariate(vph / 3600)
    cars.sort()
    with open(f"sumo/{name}.rou.xml", "w") as f:
        f.write("<routes>\n")
        f.write('  <vType id="car" length="4.5" width="1.8" accel="2.6" decel="4.5" sigma="0.5"/>\n')
        for r, e in EDGES.items():
            f.write(f'  <route id="{r}" edges="{e}"/>\n')
        for i, (t, a) in enumerate(cars):
            f.write(f'  <vehicle id="v{i}" type="car" route="{ROUTE[a]}" depart="{t}" departSpeed="max"/>\n')
        f.write("</routes>\n")
    for a, vph in rates.items():
        print(f"{name:8s} {a:8s} {vph:6d} {CAP[a]:8d} {vph / CAP[a]:5.2f}")
    print(f"{name:8s} total vehicles generated: {len(cars)}\n")
