"""从 WK3510 R5 主板导出正反面器件原点和局部走线示意图。"""
import collections
import json
from html import escape
from pathlib import Path


def read_board(path):
    """封装库与主板共用文件，仅读取最后一份 PCB 文档。空记录表示对象已删除。"""
    board = collections.defaultdict(dict)
    active = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if "||" not in line:
            continue
        raw, body = line.split("||", 1)
        header = json.loads(raw)
        body = body.rstrip("|")
        kind = header["type"]
        if kind == "DOCHEAD":
            active = json.loads(body).get("docType") == "PCB"
            if active:
                board.clear()
            continue
        if not active:
            continue
        key = header.get("id", 0)
        if not body or body == "null":
            board[kind].pop(key, None)
        else:
            board[kind][key] = json.loads(body)
    return board


m = read_board(Path(__file__).resolve().parent / "pcb/WK3510_Main.epcb2")
output = Path(__file__).resolve().parent / 'board.svg'
tags = {a['parentId']: a['value'] for a in m['ATTR'].values() if a.get('key') == 'Designator'}
# 仅支持这版快照，改板后先重新核对位号、板框、铜层与走线再更新图注。
assert len(tags) == len(m['COMPONENT']) == 133
assert [sum((v.get('layerId') == s for v in m['COMPONENT'].values())) for s in [1, 2]] == [95, 38]
assert len(m['LINE']) == 427 and len(m['VIA']) == 58
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="854" viewBox="0 0 1500 854" font-family="Arial, sans-serif">', '<title>WK3510 R5 | Component origins and partial routing</title>', '<rect width="1500" height="854" fill="#f5f8fc"/>']



def write(x, y, s, size=22, color='#122e4a', weight=400, anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(s)}</text>')



def circle(x, y, r, fill, border='none', w=1):
    svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{border}" stroke-width="{w}"/>')
write(44, 57, 'WK3510   /   R5', 32, '#14324c', 700)
write(1454, 54, 'Ø56 mm     /     4 layers     /     133 components', 24, '#375570', 500, 'end')
svg.append('<path d="M44 84 H1455" stroke="#c9d6df" stroke-width="2"/>')
# 所有坐标和线宽按 mil 读取。底面翻转 X，屏幕坐标翻转 Y。
R = 301
S = R / 1102.3622
for side, cx, title in [(1, 390, 'TOP   /   95'), (2, 1110, 'BOTTOM   /   38')]:
    cy = 449

    def xy(x, y):
        return (cx + S * x * (1 if side == 1 else -1), cy - y * S)
    write(cx, 127, title, 23, '#145874', 700, 'middle')
    circle(cx, cy, R, '#0c2d43', '#569bb4', 3)
    for r in [100, 200]:
        circle(cx, cy, r, 'none', '#20455d', 1)
    svg.append(f'<path d="M{cx - R} {cy} H{cx + R} M{cx} {cy - R} V{cy + R}" stroke="#295169" stroke-dasharray="5 5"/>')
    for v in m['PAD'].values():
        circle(*xy(v['centerX'], v['centerY']), v['hole']['width'] * 0.5 * S, '#f5f8fc', '#658b9c', 2)
    for v in m['LINE'].values():
        if v['layerId'] != side:
            continue
        x, y = xy(v['startX'], v['startY'])
        x1, y1 = xy(v['endX'], v['endY'])
        svg.append(f'''<path d="M{x:.2f} {y:.2f} L{x1:.2f} {y1:.2f}" stroke="#34778b" stroke-width="{S * v['width']:.2f}" stroke-linecap="round" />''')
    for uid, part in m['COMPONENT'].items():
        if part['layerId'] != side:
            continue
        x, y = xy(part['x'], part['y'])
        tag = tags[uid]
        important = tag.startswith(('U', 'J', 'H', 'Y'))
        circle(x, y, 6.2 if important else 3.6, '#ffbd67' if important else '#9ce4db', '#0c2d43', 1)
    for tag, part in [(tags[uid], p) for uid, p in m['COMPONENT'].items() if p['layerId'] == side]:
        if tag not in ('U4', 'U7', 'U8', 'U15', 'U13', 'J4', 'J7', 'J5', 'U1', 'U3', 'U9', 'J8', 'H1', 'H2', 'H3'):
            continue
        x, y = xy(part['x'], part['y'])
        x = round(x)
        y = round(y)
        if tag == 'U4':
            y += 47
        if tag == 'U13':
            x -= 12
        if tag == 'J5':
            y += 47
        if tag in ('H2', 'H3'):
            x -= 24
        if tag == 'J7':
            x += 22
        if tag == 'H1':
            x += 22
        svg.append(f'<rect x="{x - 25}" y="{y - 36}" width="50" height="24" rx="4" fill="#112335"/>')
        write(x, y - 17, tag, 18, '#ffcc82', 700, 'middle')
write(750, 797, 'Component origins only    /    Outer-layer traces in progress    /    Bottom viewed from below', 21, '#284a65', 500, 'middle')
write(750, 830, 'U4  DRV8313        U7, U8, U15  INA240        U1  STM32G474        U9  AS5047P        U3  TCAN332', 18, '#47677b', 400, 'middle')
output.write_text('\n'.join(svg + ['</svg>']) + '\n', encoding='utf-8')
