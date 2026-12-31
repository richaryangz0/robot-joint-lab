"""Read-only checks for the shipped WK3510_R5C3 project. Python 3.10+.

These rules intentionally accept only this project's unrotated, unmirrored
schematic symbols with one separate labelled stub per connected pin. Fail on
unsupported wiring. Native DRC results are checked from the saved run records.
"""
import csv
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

REVIEW = Path(__file__).resolve().parent
BOARD = REVIEW.parent / "WK3510_R5C3"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def data(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def records(path):
    """List the effective records, respecting replacements and tombstones."""
    decoder = json.JSONDecoder()
    section = doc = None
    active = {}
    for lineno, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.startswith("{"):
            continue
        desc, n = decoder.raw_decode(line)
        require(line[n:n+2] == "||", (path.name, lineno))
        kind = desc["type"]
        key = desc.get("id", "")
        if line[n+2:] == "|":
            active.pop((section, doc, kind, key), None)
            continue
        item, _ = decoder.raw_decode(line, n+2)
        if kind == "DOCHEAD":
            section, doc = item["docType"], item["uuid"]
        active[section, doc, kind, key] = item
    for record, entry in active.items():
        yield (*record, entry)


def schematic(path):
    attributes = defaultdict(dict)
    lines, components = [], {}
    pins = defaultdict(list)
    for section, doc, kind, key, record in records(path):
        if section == "SYMBOL":
            if kind == "PIN":
                pins[doc].append((key, record))
            elif kind == "ATTR":
                attributes[(doc, record["parentId"])][record["key"]] = record["value"]
        elif section == "SCH_PAGE":
            if kind == "COMPONENT":
                require(not record["rotation"] and not record["isMirror"], (path, key))
                components[key] = record
            elif kind == "ATTR":
                attributes[record.get("parentId", key)][record["key"]] = record["value"]
            elif kind == "LINE":
                lines.append(record)

    coords = defaultdict(list)
    for line in lines:
        name = attributes[line["lineGroup"]]["NET"]
        for end in ("start", "end"):
            coords[(line[end+"X"], line[end+"Y"])].append(name)
    contacts = []
    entries = []
    for key, component in components.items():
        attr = attributes[key]
        ref, symbol = attr["Designator"], attr["Symbol"]
        require(pins[symbol], ("symbol missing", ref))
        for pin_id, pin in pins[symbol]:
            point = component["x"]+pin["x"], component["y"]+pin["y"]
            labels = coords.get(point, [])
            require(len(labels) <= 1, ("ambiguous", path.name, point))
            contacts.append(point)
            desc = attributes[(symbol, pin_id)]
            num, net = desc["Pin Number"], labels[0] if labels else ""
            if ref == "J5" and num in ("1", "2", "3"):
                letter = "WVU"[int(num)-1]
                require((desc["Pin Name"], net) == (letter, "MOTOR_"+letter), (ref, num))
            entries.append((ref, num, net, attr["Footprint"], attr["Unique ID"]))

    require(sum(bool(row[2]) for row in entries) == len(lines), path.name)
    spans = []
    for line in lines:
        x1, x2 = sorted((line["startX"], line["endX"]))
        y1, y2 = sorted((line["startY"], line["endY"]))
        require((x1 == x2) != (y1 == y2), ("unsupported line", path.name))
        require(sum(x1 <= x <= x2 and y1 <= y <= y2 for x,y in contacts) == 1, path.name)
        for u1, u2, v1, v2 in spans:
            require(x2 < u1 or x1 > u2 or y2 < v1 or y1 > v2, ("intersection", path.name))
        spans.append((x1,x2,y1,y2))
    return entries


def pcb(path):
    attributes = defaultdict(dict)
    pads, components = [], {}
    for section, _, kind, key, item in records(path):
        if section != "PCB":
            continue
        if kind == "COMPONENT":
            components[key] = item
        elif kind == "ATTR":
            attributes[item["parentId"]][item["key"]] = item["value"]
        elif kind == "PAD_NET":
            _, component, number, _ = json.loads(key)
            pads.append((component, number, item["padNet"]))
    return Counter((attributes[k]["Designator"], no, net, attributes[k]["Footprint"],
                    components[k]["attrs"]["Unique ID"]) for k,no,net in pads)


def check_library(root):
    """The editor can load a symbol from either schematic or PCB first."""
    definitions, devices = {}, {}
    seen = Counter()
    pages = sorted(root.glob("sch/*/*.esch2"))
    boards = sorted(root.glob("pcb/*.epcb2"))
    require((len(pages), len(boards)) == (9, 2), "expected nine sheets and two boards")
    for path in pages + boards:
        pins = defaultdict(dict)
        attrs = defaultdict(dict)
        loaded = defaultdict(set)
        refinfo = defaultdict(dict)
        parts = set()
        local_devices = {}
        padnets = {}
        for section, uid, kind, key, item in records(path):
            if section == "SYMBOL":
                if kind == "PIN":
                    loaded[uid].add(key)
                if kind == "ATTR" and item["key"] in ("Pin Number", "Pin Name"):
                    attrs[uid, item["parentId"]][item["key"]] = str(item["value"])
            if section == "DEVICE" and kind == "META":
                meta = item.get("attributes", {})
                local_devices[uid] = meta.get("Symbol"), meta.get("Footprint")
                require(devices.setdefault(uid, local_devices[uid]) == local_devices[uid],
                        ("inconsistent device", path.name, uid))
            if section in ("SCH_PAGE", "PCB"):
                if kind == "COMPONENT":
                    parts.add(key)
                if kind == "ATTR":
                    refinfo[item.get("parentId", "")][item["key"]] = item.get("value")
                if kind == "PAD_NET":
                    _, comp, num, _ = json.loads(key)
                    padnets[comp, str(num)] = item["padNet"]
        for uid, pin_keys in loaded.items():
            for key in pin_keys:
                pin = attrs[uid, key]
                pins[uid][key] = pin.get("Pin Number", ""), pin.get("Pin Name", "")
            values = sorted(pins[uid].values())
            require(definitions.setdefault(uid, values) == values,
                    ("pin names differ between files", uid, path.name))
        for key in parts:
            info = refinfo[key]
            if info.get("Designator") != "J5":
                continue
            symbol, footprint = local_devices[info["Device"]]
            require(symbol == info.get("Symbol", symbol) and footprint == info["Footprint"],
                    ("J5 symbol/footprint mismatch", path.name))
            table = dict(pins[symbol].values())
            require(table == {"1": "W", "2": "V", "3": "U", "4": "TAB1", "5": "TAB2"},
                    ("J5 pin labels", path.name, table))
            if path.suffix == ".epcb2":
                require([padnets[key, n] for n in "123"] == ["MOTOR_W", "MOTOR_V", "MOTOR_U"],
                        ("J5 PCB pads", path.name))
            seen[path.suffix] += 1
    require(seen == Counter({".esch2": 1, ".epcb2": 1}), ("J5 missing", seen))
    print("J5 W/V/U and embedded library OK.", len(definitions), "symbols,", len(devices), "devices")


def audit():
    check_library(BOARD)
    reports = data(REVIEW/"两板核查结果.json")
    manifest = data(REVIEW/"工程校验.json")
    require({f.relative_to(BOARD).as_posix() for f in BOARD.rglob("*")
             if f.is_file() and f.suffix in (".esch2", ".epcb2", ".eprj3", ".ecfg")}
            == set(manifest), "project contents")
    for rel, digest in manifest.items():
        require(hashlib.sha256((BOARD/rel).read_bytes()).hexdigest() == digest,
                ("changed since review", rel))
    flat = {}
    with (REVIEW/"两板引脚逐点核对.csv").open(encoding="utf-8-sig",newline="") as stream:
        header, *rows = csv.reader(stream)
    require(len(rows) == 532, "pin report")
    for name, group, count, pads, pages in (("Main","Drive",135,493,8),
                                             ("Output","Output",7,39,1)):
        stamp = reports[name]
        project = BOARD/"pcb"/("WK3510_"+name+".epcb2")
        require(hashlib.sha256(project.read_bytes()).hexdigest() == stamp["sha256"],
                ("changed since native DRC",name))
        routes = {key: (kind, item) for section, doc, kind, key, item in records(project)
                  if section == "PCB" and kind in ("LINE", "VIA")}
        with (REVIEW/(name+"_铜线与过孔来源.csv")).open(encoding="utf-8-sig", newline="") as stream:
            _, *segments = csv.reader(stream)
        require(len(segments) == len(routes) and {row[0] for row in segments} == set(routes),
                ("route ID coverage", name))
        for key, source, kind, net, level, sx, sy, ex, ey, width, drill in segments:
            actual, obj = routes[key]
            require(kind == actual and obj["netName"] == net and bool(source), (name, key))
            if kind == "LINE":
                cols, fields = (sx, sy, ex, ey, width), ("startX", "startY", "endX", "endY", "width")
                require(int(level) == obj["layerId"], (name, "layer", key))
            else:
                cols, fields = (sx, sy, width, drill), ("centerX", "centerY", "viaDiameter", "holeDiameter")
            require(all(abs(float(v) - obj[k] * 0.0254) < 0.00001 for v,k in zip(cols, fields)),
                    ("geometry", name, key))
        require(sum(item[0] == "VIA" for item in routes.values()) == stamp["board_vias"], name)
        require(sum(item[0] == "LINE" for item in routes.values()) == stamp["layout_scan"]["total_lines"], name)
        sources = sorted((BOARD/"sch"/group).glob("*.esch2"))
        require(len(sources)==pages, ("page count",group))
        expected = [entry for path in sources for entry in schematic(path)]
        extra = [("U4","e"+str(n),"GND") for n in range(96,104)] if name=="Main" else []
        thermal = Counter((ref,num,net,fp,uid) for ref,num,net in extra
                          for part,pin,_,fp,uid in expected if part==ref and pin=="29")
        require(sum(thermal.values())==len(extra), "thermal pad mapping")
        require(pcb(project)==Counter(expected)+thermal, ("net/footprint/UID mismatch",name))
        require(len(expected)==pads and len(set(x[0] for x in expected))==count, name)
        require(Counter(row[:3] for row in expected) ==
                Counter(tuple(line[1:4]) for line in rows if line[0]==name), ("report", name))
        for ref,num,net,_,_ in expected:
            require((ref,num) not in flat, ("duplicate",ref,num))
            flat[ref,num] = net
        for run in ("strict","verify"):
            result = data(REVIEW/("WK3510_"+name+"_"+run+".json"))
            require(result["ok"] and result["value"]["passed"], (name,run))
            rat = result["value"]["rat"]
            require(rat["total"] == rat["returned"] == 0 and not rat["more"], (name,run,"rats"))
            require(result["value"]["components"] == count, (name, run, "parts"))
            j5 = data(REVIEW/("J5_"+run+".json"))["value"]
            require(j5["pins"][:3] == [["1","W"],["2","V"],["3","U"]], "J5 pin names")
            require([j5["net"][k]["net"] for k in ("1","2","3")] ==
                    ["MOTOR_W","MOTOR_V","MOTOR_U"], "J5 net names")
        print(name, count, "components,", pads, "matched pins,", len(extra), "thermal vias")
    for ref, expected in {
        "C31":["S_3V3","S_GND"],
        "C41":["BUCK5","GND"],
        "C44":["BUCK5","GND"],
        "R50":["BUCK5","FB5"],
        "U13":["GND","BUCK_SW","VM","FB5","","BST"],
        "U14":["GND","5V_SYS","BUCK5","PRI","BUCK5","VBUS_PC","5V_SYS",""],
        "U5":["GND","GND","PERMIT","CLEAR_OK","3V3","nFAULT"],
        "U6":["ARM_BUF","RUN_Q","GND","BR_EN","3V3"],
        "U18":["ARM_BUF","3V3","","GND","RUN_Q","CLEAR_OK","3V3","3V3"],
        "U19":["","ARM","GND","ARM_BUF","3V3"],
        "J6":["GND","IU_MON","IV_MON","PERMIT"],
        "H1":["3V3","SWDIO","SWCLK","GND"],
        "H2":["CAN_H","CAN_L","GND"],
        "H3":["CAN_H","CAN_L","GND"],
        "J5":["MOTOR_W","MOTOR_V","MOTOR_U"],
        "SW3":["CAN_H","TERM"],
    }.items():
        for i, net in enumerate(expected,1):
            require(flat[ref,str(i)]==net, (ref,i,net))
    for pin in ("22","24","26"):
        require(flat["U4",pin]=="BR_EN",("enable",pin))
    for pin,net in {"17":"ARM","22":"nFAULT","25":"PERMIT","26":"CAN_RX","27":"CAN_TX","45":"BOOT0"}.items():
        require(flat["U1",pin]==net,("U1",pin,net))
    cable={"3V3":"S_3V3","GND":"S_GND","F_CLK":"S_CLK","F_CS":"S_CS",
           "O_MISO":"S_MISO","F_MOSI":"S_MOSI"}
    for n in range(1,11):
        require(cable[flat["J8",str(n)]]==flat["J9",str(11-n)],("FPC",n))
    print("R5C3 pin audit OK. Native DRC reports verified, not re-run.")


if __name__=="__main__":
    audit()
