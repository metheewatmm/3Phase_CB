"""Generate the review diagrams as diagram-design HTML (default skin, system fonts)."""
import math, sys, os
from html import escape

PAPER = "#f5f5f5"; INK = "#2d3142"; MUTED = "#4f5d75"; SOFT = "#5a6580"
ACCENT = "#bf4520"; LINK = "#2e5aa8"
SANS = "'Geist', system-ui, sans-serif"
MONO = "'Geist Mono', ui-monospace, monospace"
SERIF = "'Instrument Serif', serif"

KINDS = {
    "focal":    dict(fill="rgba(191,69,32,0.08)", stroke=ACCENT, tag=ACCENT, tagstroke="rgba(191,69,32,0.50)", dash=None),
    "backend":  dict(fill="#ffffff", stroke=INK, tag=INK, tagstroke="rgba(45,49,66,0.40)", dash=None),
    "store":    dict(fill="rgba(45,49,66,0.05)", stroke=MUTED, tag=MUTED, tagstroke="rgba(79,93,117,0.50)", dash=None),
    "external": dict(fill="rgba(45,49,66,0.03)", stroke="rgba(45,49,66,0.30)", tag=SOFT, tagstroke="rgba(45,49,66,0.22)", dash=None),
    "input":    dict(fill="rgba(79,93,117,0.10)", stroke=SOFT, tag=SOFT, tagstroke="rgba(90,101,128,0.40)", dash=None),
    "optional": dict(fill="rgba(45,49,66,0.02)", stroke="rgba(45,49,66,0.20)", tag=SOFT, tagstroke="rgba(45,49,66,0.22)", dash="4,3"),
}
ARROW = {"muted": (MUTED, "arrow", 1.2), "accent": (ACCENT, "arrow-accent", 1.4), "link": (LINK, "arrow-link", 1.2)}


def r4(v):
    return int(math.ceil(v / 4.0) * 4)


class Fig:
    def __init__(self, slug, w, h, title, desc):
        self.slug, self.w, self.h, self.title, self.desc = slug, w, h, title, desc
        self.zones, self.arrows, self.labels, self.nodes, self.extra = [], [], [], [], []

    def zone(self, x, y, w, h, label, security=False):
        if security:
            self.zones.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="rgba(191,69,32,0.05)" '
                              f'stroke="rgba(191,69,32,0.50)" stroke-width="1" stroke-dasharray="4,4"/>')
            col = ACCENT
        else:
            self.zones.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="rgba(45,49,66,0.02)" '
                              f'stroke="rgba(45,49,66,0.10)" stroke-width="0.8"/>')
            col = SOFT
        lw = r4(len(label) * 7 * 0.76 + 12)
        self.zones.append(f'<rect x="{x + 12}" y="{y + 4}" width="{lw}" height="12" rx="2" fill="{PAPER}"/>')
        self.zones.append(f'<text x="{x + 12 + lw / 2}" y="{y + 13}" fill="{col}" font-size="7" font-family="{MONO}" '
                          f'text-anchor="middle" letter-spacing="0.14em">{escape(label)}</text>')

    def arrow(self, d, style="muted", dashed=False):
        col, mk, sw = ARROW[style]
        da = ' stroke-dasharray="4,3"' if dashed else ""
        if dashed:
            sw = 1
        self.arrows.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"{da} marker-end="url(#{mk})"/>')

    def label(self, cx, y, text, style="muted"):
        """Arrow label; y = top of the 12px mask."""
        col = {"muted": MUTED, "accent": ACCENT, "link": LINK}[style]
        w = r4(len(text) * 8 * 0.68 + 10)
        self.labels.append(f'<rect x="{cx - w / 2}" y="{y}" width="{w}" height="12" rx="2" fill="{PAPER}"/>')
        self.labels.append(f'<text x="{cx}" y="{y + 9}" fill="{col}" font-size="8" font-family="{MONO}" '
                           f'text-anchor="middle" letter-spacing="0.06em">{escape(text)}</text>')

    def side_label(self, x, cy, text, style="muted", anchor="start"):
        """Label beside a vertical segment; x = mask edge nearest the line."""
        col = {"muted": MUTED, "accent": ACCENT, "link": LINK}[style]
        w = r4(len(text) * 8 * 0.68 + 10)
        rx = x if anchor == "start" else x - w
        self.labels.append(f'<rect x="{rx}" y="{cy - 6}" width="{w}" height="12" rx="2" fill="{PAPER}"/>')
        self.labels.append(f'<text x="{rx + w / 2}" y="{cy + 3}" fill="{col}" font-size="8" font-family="{MONO}" '
                           f'text-anchor="middle" letter-spacing="0.06em">{escape(text)}</text>')

    def node(self, x, y, w, h, kind, tag, name, subs=()):
        k = KINDS[kind]
        da = f' stroke-dasharray="{k["dash"]}"' if k["dash"] else ""
        n = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>',
             f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{k["fill"]}" stroke="{k["stroke"]}" stroke-width="1"{da}/>']
        tw = r4(len(tag) * 7 * 0.70 + 8)
        n.append(f'<rect x="{x + 8}" y="{y + 6}" width="{tw}" height="12" rx="2" fill="transparent" stroke="{k["tagstroke"]}" stroke-width="0.8"/>')
        n.append(f'<text x="{x + 8 + tw / 2}" y="{y + 15}" fill="{k["tag"]}" font-size="7" font-family="{MONO}" '
                 f'text-anchor="middle" letter-spacing="0.08em">{escape(tag)}</text>')
        cx = x + w / 2
        lines = len(subs)
        top = y + 22
        body = h - 22
        block = 14 + 13 * lines
        ny = top + (body - block) / 2 + 11
        n.append(f'<text x="{cx}" y="{ny}" fill="{INK}" font-size="12" font-weight="600" font-family="{SANS}" '
                 f'text-anchor="middle">{escape(name)}</text>')
        for i, s in enumerate(subs):
            n.append(f'<text x="{cx}" y="{ny + 15 + 13 * i}" fill="{MUTED}" font-size="9" font-family="{MONO}" '
                     f'text-anchor="middle">{escape(s)}</text>')
        # width budget check
        need = max([len(name) * 12 * 0.60] + [len(s) * 9 * 0.62 for s in subs]) + 16
        if need > w:
            print(f"WARN {self.slug}: '{name}' needs {need:.0f}px > {w}", file=sys.stderr)
        self.nodes.append("\n".join(n))

    def callout(self, x, y, text, leader=None, anchor="start", accent=False):
        col = ACCENT if accent else INK
        lc = "rgba(191,69,32,0.50)" if accent else "rgba(45,49,66,0.40)"
        s = f'<text x="{x}" y="{y}" fill="{col}" font-size="14" font-style="italic" font-family="{SERIF}" text-anchor="{anchor}">{escape(text)}</text>'
        if leader:
            d, (dx, dy) = leader
            s += f'\n<path d="{d}" fill="none" stroke="{lc}" stroke-width="1" stroke-dasharray="4,3"/>'
            s += f'\n<circle cx="{dx}" cy="{dy}" r="2" fill="{col}"/>'
        self.extra.append(s)

    def legend(self, y, items):
        out = [f'<line x1="40" y1="{y - 8}" x2="{self.w - 40}" y2="{y - 8}" stroke="rgba(45,49,66,0.10)" stroke-width="0.8"/>',
               f'<text x="40" y="{y + 8}" fill="{MUTED}" font-size="8" font-family="{MONO}" letter-spacing="0.18em">LEGEND</text>']
        x = 40
        yy = y + 24
        for kind, text in items:
            if kind in KINDS:
                k = KINDS[kind]
                da = f' stroke-dasharray="{k["dash"]}"' if k["dash"] else ""
                out.append(f'<rect x="{x}" y="{yy}" width="14" height="10" rx="2" fill="{k["fill"]}" stroke="{k["stroke"]}" stroke-width="1"{da}/>')
                tx = x + 20
            elif kind == "security":
                out.append(f'<rect x="{x}" y="{yy}" width="14" height="10" rx="2" fill="rgba(191,69,32,0.05)" stroke="rgba(191,69,32,0.50)" stroke-width="1" stroke-dasharray="4,4"/>')
                tx = x + 20
            else:
                style, dashed = kind.split(":") if ":" in kind else (kind, "")
                col, mk, sw = ARROW[style]
                da = ' stroke-dasharray="4,3"' if dashed else ""
                out.append(f'<line x1="{x}" y1="{yy + 5}" x2="{x + 28}" y2="{yy + 5}" stroke="{col}" stroke-width="{sw}"{da} marker-end="url(#{mk})"/>')
                tx = x + 36
            out.append(f'<text x="{tx}" y="{yy + 8}" fill="{MUTED}" font-size="8.5" font-family="{SANS}">{escape(text)}</text>')
            x = tx + r4(len(text) * 8.5 * 0.56) + 28
        self.extra.append("\n".join(out))

    def html(self, eyebrow, h1):
        s = self.slug
        svg = f'''<svg viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{s}-title {s}-desc">
<title id="{s}-title">{escape(self.title)}</title>
<desc id="{s}-desc">{escape(self.desc)}</desc>
<defs>
<marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{MUTED}"/></marker>
<marker id="arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{ACCENT}"/></marker>
<marker id="arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{LINK}"/></marker>
</defs>
<rect width="100%" height="100%" fill="{PAPER}"/>
<!-- zones -->
{chr(10).join(self.zones)}
<!-- arrows -->
{chr(10).join(self.arrows)}
<!-- arrow labels -->
{chr(10).join(self.labels)}
<!-- nodes -->
{chr(10).join(self.nodes)}
<!-- callouts and legend -->
{chr(10).join(self.extra)}
</svg>'''
        return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(self.title)}</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{
      --color-paper: {PAPER}; --color-ink: {INK}; --color-muted: {MUTED}; --color-accent: {ACCENT};
      --font-sans: 'Geist', system-ui, sans-serif;
      --font-serif: 'Instrument Serif', serif;
      --font-mono: 'Geist Mono', ui-monospace, monospace;
    }}
    body {{ font-family: var(--font-sans); background: var(--color-paper); color: var(--color-ink);
           min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 3rem 2rem; }}
    .frame {{ max-width: {self.w + 40}px; width: 100%; }}
    .diagram-container {{ width: 100%; overflow-x: auto; }}
    .eyebrow {{ font-family: var(--font-mono); font-size: 0.66rem; font-weight: 500; letter-spacing: 0.18em;
               text-transform: uppercase; color: var(--color-muted); margin-bottom: 0.5rem; }}
    h1 {{ font-family: var(--font-serif); font-size: clamp(1.5rem, 2.4vw + 0.75rem, 2rem); font-weight: 400;
         letter-spacing: -0.02em; line-height: 1.15; color: var(--color-ink); margin-bottom: 1.5rem; }}
    svg {{ width: 100%; min-width: {self.w}px; display: block; }}
    @media print {{ .diagram-container {{ overflow-x: visible; }} svg {{ min-width: 0; }} }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">{escape(eyebrow)}</p>
    <h1>{escape(h1)}</h1>
    <div class="diagram-container">
{svg}
    </div>
  </div>
</body>
</html>
'''


def power_tree():
    f = Fig("power-tree", 1280, 584, "BreakerPCB power tree",
            "Power tree: PoE through the isolated flyback and USB VBUS are ORed onto the +5 V rail, which feeds the actuator and a 3.3 V buck that in turn feeds the logic loads and the ESP32-P4 core DC-DC.")
    # arrows (behind nodes)
    f.arrow("M 192,160 H 264", "muted")                                  # RJ45 -> PD
    f.arrow("M 464,160 H 612 Q 620,160 620,168 V 240", "accent")         # PD -> ORing (top)
    f.arrow("M 192,272 H 536", "muted")                                  # USB -> ORing (left)
    f.arrow("M 704,272 H 776", "muted")                                  # ORing -> buck
    f.arrow("M 620,304 V 384", "muted", dashed=True)                     # ORing -> actuator
    f.arrow("M 944,272 H 1016", "muted")                                 # buck -> 3.3V loads
    f.arrow("M 860,304 V 384", "muted")                                  # buck -> core dcdc
    f.arrow("M 944,416 H 1016", "muted")                                 # core dcdc -> core
    # labels
    f.label(538, 140, "VOUT ≈ 5 V", "accent")
    f.label(228, 140, "44–57 V")
    f.label(364, 252, "USB0/1_5V")
    f.label(740, 252, "+5V")
    f.side_label(628, 344, "+5V")
    f.label(980, 252, "3V3")
    f.side_label(868, 344, "3.3 V IN")
    f.label(980, 396, "≈1.1 V")
    # nodes
    f.node(40, 128, 152, 64, "external", "RJ45", "RJ45 magjack", ["RJ1 · 802.3at PoE+"])
    f.node(264, 120, 200, 80, "focal", "POE", "PD + isolated flyback", ["TPS23731 · Class 4", "≈22 W · 1500 V barrier"])
    f.node(40, 240, 152, 64, "input", "USB", "USB-C J1 · J2", ["VBUS 5 V (debug)"])
    f.node(536, 240, 168, 64, "backend", "OR", "5 V ideal-diode OR", ["PNP mirror + PMOS ×3"])
    f.node(536, 384, 168, 64, "optional", "OUT", "Breaker actuator", ["out of scope"])
    f.node(776, 240, 168, 64, "backend", "BUCK", "3.3 V buck", ["TPS62933 · 3 A"])
    f.node(1016, 232, 208, 80, "store", "LOAD", "3.3 V loads", ["P4 I/O · flash · PHY", "AMC3330 ×3 · ADE9430", "CH343P"])
    f.node(776, 384, 168, 64, "backend", "DCDC", "Core DC-DC", ["TLV62569 · EN/FB by P4"])
    f.node(1016, 384, 208, 64, "store", "LOAD", "ESP32-P4 core", ["ESP_VDD_HP 0.99–1.3 V"])
    f.callout(1224, 488, "MCU-01: today this rail is wired to 3.3 V", leader=("M 1120,476 V 452", (1120, 452)), anchor="end", accent=True)
    f.legend(528, [("focal", "Main source (PoE)"), ("backend", "Converter / switch"), ("store", "Load"),
                   ("external", "Connector"), ("input", "Debug input"), ("optional", "Out of scope"),
                   ("accent", "PoE power path"), ("muted", "Power rail")])
    return f


def data_path():
    f = Fig("signal-path", 1280, 568, "BreakerPCB signal and data path",
            "Signal path: mains voltage through three AMC3330 isolated amplifiers and four CTs feed the ADE9430, which the ESP32-P4 reads over SPI and serves over Ethernet (Modbus-TCP) through the IP101GRI PHY and the shared PoE magjack; USB-C provides debug.")
    f.zone(24, 92, 340, 124, "MAINS SIDE · HAZARDOUS", security=True)
    # arrows
    f.arrow("M 192,160 H 264")                                           # mains -> AMC
    f.arrow("M 464,160 H 612 Q 620,160 620,168 V 272")                   # AMC -> ADE top
    f.arrow("M 192,304 H 536")                                           # CT -> ADE
    f.arrow("M 704,304 H 776", "accent")                                 # ADE -> P4
    f.arrow("M 868,272 V 192", "accent")                                 # P4 -> PHY
    f.arrow("M 960,160 H 1032", "link")                                  # PHY -> RJ45
    f.arrow("M 1116,192 V 272", "link")                                  # RJ45 -> network
    f.arrow("M 868,416 V 336")                                           # USB -> P4
    # labels
    f.label(228, 140, "230 V AC")
    f.label(540, 140, "VA..VC ×3")
    f.label(364, 284, "IA..IC, IN ×4")
    f.label(740, 284, "SPI + IRQ", "accent")
    f.side_label(876, 232, "RMII", "accent")
    f.label(996, 140, "MDI", "link")
    f.side_label(1124, 232, "ETH + POE", "link")
    f.side_label(876, 376, "UART0 · JTAG")
    # nodes
    f.node(40, 128, 152, 64, "input", "AC", "Mains L–N inputs", ["phases A, B, C"])
    f.node(264, 120, 200, 80, "backend", "ISO", "AMC3330 ×3", ["isolated amp · gain 2", "4250 Vrms reinforced"])
    f.node(40, 272, 152, 64, "input", "CT", "CT inputs", ["A, B, C, N ×4"])
    f.node(536, 272, 168, 64, "backend", "PQ", "ADE9430", ["7-ch PQ metering"])
    f.node(776, 272, 184, 64, "focal", "MCU", "ESP32-P4", ["firmware · Modbus-TCP"])
    f.node(776, 128, 184, 64, "backend", "PHY", "IP101GRI PHY", ["10/100 · RMII"])
    f.node(1032, 128, 168, 64, "external", "RJ45", "RJ45 magjack", ["RJ1 · data + PoE"])
    f.node(1032, 272, 168, 64, "external", "NET", "PoE switch / SCADA", ["Modbus-TCP client"])
    f.node(776, 416, 184, 64, "input", "USB", "USB-C debug", ["J1 CH343P · J2 native"])
    f.legend(512, [("focal", "Controller"), ("backend", "On-board IC"), ("input", "Field / debug input"),
                   ("external", "Connector / network"), ("security", "Mains (hazardous) side"),
                   ("accent", "Measurement data"), ("link", "Ethernet"), ("muted", "Analog / debug")])
    return f


def afe_chain():
    f = Fig("afe-chain", 1280, 480, "AFE signal chain, phase A",
            "Phase A analog chain: the line voltage passes a resistive divider, the AMC3330 isolated amplifier, AC coupling and an anti-alias filter into the ADE9430, while the CT current passes a split burden and a matched anti-alias filter into the same chip.")
    f.zone(24, 88, 524, 124, "MAINS SIDE · ISOLATION BARRIER AT AMC3330", security=True)
    # V row y=160 ; nodes x: 40, 256, 472, 688, 904 (w=152, gap 64); ADE x=1120 w=120
    f.arrow("M 192,160 H 256")
    f.arrow("M 408,160 H 472")
    f.arrow("M 624,160 H 688", "accent")
    f.arrow("M 840,160 H 904", "accent")
    f.arrow("M 1056,160 H 1120", "accent")
    # I row y=304
    f.arrow("M 192,304 H 256")
    f.arrow("M 408,304 H 904")
    f.arrow("M 1056,304 H 1120")
    # labels (mask top = y - 20)
    f.label(224, 140, "230 V AC")
    f.label(440, 140, "0.246 Vpk")
    f.label(656, 140, "1.44 V CM", "accent")
    f.label(872, 140, "±0.25 V", "accent")
    f.label(1088, 140, "VAP/VAN", "accent")
    f.label(224, 284, "80 mA FS")
    f.label(656, 284, "±0.5 V/PIN FS")
    f.label(1088, 284, "IAP/IAN")
    # nodes
    f.node(40, 124, 152, 72, "input", "IN", "Line input", ["AC_AP / AC_AN", "no terminal (AFE-01)"])
    f.node(256, 124, 152, 72, "backend", "DIV", "Divider + Rsns", ["3 × 220 k per leg", "Rsns 1 k (AFE-02)"])
    f.node(472, 124, 152, 72, "focal", "ISO", "AMC3330", ["gain 2 · isolated", "in: 2.2 k / 4.7 nF"])
    f.node(688, 124, 152, 72, "optional", "AC", "AC coupling", ["C120 + R134", "values TBD (PQM-01)"])
    f.node(904, 124, 152, 72, "backend", "LPF", "Anti-alias", ["1 k + 22 nF", "≈ 7.2 kHz"])
    f.node(40, 268, 152, 72, "input", "CT", "CT secondary", ["CT_AP / CT_AN", "ratio TBD (AFE-06)"])
    f.node(256, 268, 152, 72, "backend", "BUR", "Split burden", ["2 × 4.435 Ω", "midpoint = GND"])
    f.node(904, 268, 152, 72, "backend", "LPF", "Anti-alias", ["1 k + 22 nF", "≈ 7.2 kHz"])
    f.node(1120, 124, 120, 216, "store", "ADC", "ADE9430", ["±1 V full scale", "±0.6 V per pin"])
    f.callout(656, 372, "same 1 k / 22 nF pole on V and I keeps phase matched", anchor="middle")
    f.legend(420, [("focal", "Isolation amplifier"), ("backend", "Passive network"), ("store", "ADC"),
                   ("input", "Field input"), ("optional", "Not yet specified"), ("security", "Mains side"),
                   ("accent", "Isolated voltage output"), ("muted", "Signal")])
    return f


def patch_svg_size(path):
    """Give an exported SVG explicit width/height so Markdown viewers size the <img> from the viewBox."""
    import re
    s = open(path, encoding="utf-8").read()
    m = re.search(r'<svg\b[^>]*>', s)
    tag = m.group(0)
    if " width=" not in tag:
        _, _, w, h = re.search(r'viewBox="([^"]+)"', tag).group(1).split()
        s = s.replace(tag, tag.replace("<svg ", f'<svg width="{w}" height="{h}" ', 1), 1)
        open(path, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    # Usage: python generate_diagrams.py <dir>            -> write the .html sources
    #        (export each with diagram-design's export_svg.py --system-fonts)
    #        python generate_diagrams.py <dir> --patch    -> add width/height to the exported .svg files
    out = sys.argv[1]
    if "--patch" in sys.argv:
        for name in os.listdir(out):
            if name.endswith(".svg"):
                patch_svg_size(os.path.join(out, name))
        sys.exit(0)
    os.makedirs(out, exist_ok=True)
    for fn, eb, h1 in [(power_tree, "Architecture · BreakerPCB review", "Power tree"),
                       (data_path, "Architecture · BreakerPCB review", "Signal and data path"),
                       (afe_chain, "Data flow · BreakerPCB review", "AFE signal chain (phase A)")]:
        fig = fn()
        p = os.path.join(out, fig.slug + ".html")
        open(p, "w", encoding="utf-8").write(fig.html(eb, h1))
        print("wrote", p)
