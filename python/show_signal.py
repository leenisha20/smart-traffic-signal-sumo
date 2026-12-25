import xml.etree.ElementTree as ET

NET = "sumo/cross.net.xml"
GREENS = [40, 30]            # North-South 40 s, East-West 30 s (the survey's example)

tree = ET.parse(NET)
k = 0
for tl in tree.getroot().iter("tlLogic"):
    for ph in tl.iter("phase"):
        if "G" in ph.get("state") or "g" in ph.get("state"):
            ph.set("duration", str(GREENS[k % len(GREENS)]))
            k += 1
tree.write(NET, encoding="utf-8", xml_declaration=True)

for tl in ET.parse(NET).getroot().iter("tlLogic"):
    print(f"signal {tl.get('id')}, type {tl.get('type')}")
    total = 0
    for i, ph in enumerate(tl.iter("phase")):
        d = float(ph.get("duration"))
        total += d
        print(f"  phase {i}: {d:3.0f} s   {ph.get('state')}")
    print(f"  cycle time = {total:.0f} s")
