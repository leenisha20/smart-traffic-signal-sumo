# Smart Traffic Signal Control in SUMO
Comparing fixed-time, vehicle-actuated and max-pressure signal control on a four-way intersection.
Based on a literature survey of smart traffic signal control.

## Questions
- Does a traffic-responsive controller reduce waiting time compared with a fixed-time signal?
- Does it do so without leaving one direction waiting too long?

## Metrics
- average waiting time
- longest waiting time
- queue length
- vehicles completed (throughput)

## Plan
| Step | Content |
|---|---|
| 1 | Repository setup |
| 2 | Four-way intersection with a fixed-time signal |
| 3 | Light, heavy and uneven traffic |
| 4 | Metrics script |
| 5 | Fixed-time baseline results |
| 6 | Vehicle-actuated controller |
| 7 | Max-pressure controller |
| 8 | Comparison and plots |
| 9 | Optional: reinforcement learning, then Verilog |

## Folders
- sumo/    : network, routes and configuration
- python/  : controllers and analysis
- results/ : tables and plots
- docs/    : notes on the maths

## Fixed-time signal demo
Four-way intersection with an 80 s cycle: North-South 40 s green, East-West 30 s green, 3 s yellow and 2 s all-red after each. Shown at 10x speed.

![Fixed-time signal](results/fixed_time.gif)

## Traffic scenarios
Vehicles arrive for 30 minutes. The arrival list is generated once with a fixed seed, so every controller sees identical traffic.

| Scenario | North and South | East and West | Purpose |
|---|---|---|---|
| light | 200 veh/h | 200 veh/h | easy traffic |
| heavy | 700 veh/h | 525 veh/h | close to fixed-time capacity |
| uneven | 150 veh/h | 600 veh/h | busy East-West, quiet North-South |

## Results
All numbers are in [results/summary.md](results/summary.md).

    python python/run_experiment.py fixed
    python python/summarise.py
