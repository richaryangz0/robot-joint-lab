"""Read-only checks for the shipped WK3510_R5C2 project. Python 3.10+.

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
BOARD = REVIEW.parent / "WK3510_R5C2"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def data(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def records(path):
    decoder = json.JSONDecoder()
    section = doc = None
    for lineno, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.startswith("{"):
            continue
        desc, n = decoder.raw_decode(line)
        require(line[n:n+2] == "||", (path.name, lineno))
        if line[n+2:] == "|":
            continue
        item, _ = decoder.raw_decode(line, n+2)
        kind = desc["type"]
        if kind == "DOCHEAD":
            section, doc = item["docType"], item["uuid"]
        yield section, doc, kind, desc.get("id", ""), item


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


def audit():
    reports = data(REVIEW/"两板核查结果.json")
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
        print(name, count, "components,", pads, "matched pins,", len(extra), "thermal vias")
    for ref, expected in {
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
    print("R5C2 pin audit OK. Native DRC reports verified, not re-run.")


if __name__=="__main__":
    audit()
