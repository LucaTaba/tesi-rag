"""Genera i diagrammi BPMN (file .bpmn con coordinate) e un PDF che li disegna con la notazione BPMN."""
import html
from reportlab.lib.pagesizes import landscape, A3
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, black, white

SIZE = {"start": (36, 36), "end": (36, 36), "task": (130, 70), "xor": (50, 50)}

def box(e):
    w, h = SIZE[e["t"]]
    return e["x"] - w / 2, e["y"] - h / 2, w, h

def port(e, side):
    x, y, w, h = box(e)
    return {"r": (x + w, y + h / 2), "l": (x, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h)}[side]

def route(f, E):
    s, t = E[f["s"]], E[f["t"]]
    if "wp" in f:
        return f["wp"]
    if "sides" in f:
        a, b = f["sides"]
        p, q = port(s, a), port(t, b)
        if a in "rl" and b in "rl":
            mx = (p[0] + q[0]) / 2
            return [p, (mx, p[1]), (mx, q[1]), q] if p[1] != q[1] else [p, q]
        if a in "tb" and b in "rl":
            return [p, (p[0], q[1]), q]
        if a in "rl" and b in "tb":
            return [p, (q[0], p[1]), q]
        return [p, (p[0], (p[1] + q[1]) / 2), (q[0], (p[1] + q[1]) / 2), q]
    p, q = port(s, "r"), port(t, "l")
    if abs(p[1] - q[1]) < 1:
        return [p, q]
    mx = (p[0] + q[0]) / 2
    return [p, (mx, p[1]), (mx, q[1]), q]

# ----------------------------------------------------------------- BPMN XML
TAG = {"start": "startEvent", "end": "endEvent", "task": "task", "xor": "exclusiveGateway"}

def to_bpmn(proc):
    E = {e["id"]: e for e in proc["elements"]}
    pid, pool = proc["id"], proc["pool"]
    X0, Y0, W = pool["x"], pool["y"], pool["w"]
    lanes = proc["lanes"]
    H = sum(l["h"] for l in lanes)
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" '
           'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
           'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" id="Defs_' + pid + '" targetNamespace="http://tesi-rag">',
           f'  <bpmn:collaboration id="Collab_{pid}"><bpmn:participant id="Pool_{pid}" name="{html.escape(pool["name"])}" processRef="{pid}"/></bpmn:collaboration>',
           f'  <bpmn:process id="{pid}" name="{html.escape(proc["name"])}" isExecutable="false">',
           f'    <bpmn:laneSet id="LS_{pid}">']
    for l in lanes:
        out.append(f'      <bpmn:lane id="{l["id"]}" name="{html.escape(l["name"])}">')
        out += [f'        <bpmn:flowNodeRef>{e["id"]}</bpmn:flowNodeRef>' for e in proc["elements"] if e["lane"] == l["id"]]
        out.append('      </bpmn:lane>')
    out.append('    </bpmn:laneSet>')
    for e in proc["elements"]:
        ins = [f["id"] for f in proc["flows"] if f["t"] == e["id"]]
        outs = [f["id"] for f in proc["flows"] if f["s"] == e["id"]]
        tag = TAG[e["t"]]
        out.append(f'    <bpmn:{tag} id="{e["id"]}" name="{html.escape(e["label"].replace(chr(10), " "))}">')
        out += [f'      <bpmn:incoming>{i}</bpmn:incoming>' for i in ins]
        out += [f'      <bpmn:outgoing>{o}</bpmn:outgoing>' for o in outs]
        if e.get("loop"):
            out.append('      <bpmn:standardLoopCharacteristics/>')
        out.append(f'    </bpmn:{tag}>')
    for f in proc["flows"]:
        nm = f' name="{html.escape(f["label"])}"' if f.get("label") else ""
        out.append(f'    <bpmn:sequenceFlow id="{f["id"]}"{nm} sourceRef="{f["s"]}" targetRef="{f["t"]}"/>')
    for a in proc.get("notes", []):
        out.append(f'    <bpmn:textAnnotation id="{a["id"]}"><bpmn:text>{html.escape(a["text"])}</bpmn:text></bpmn:textAnnotation>')
        out.append(f'    <bpmn:association id="As_{a["id"]}" sourceRef="{a["ref"]}" targetRef="{a["id"]}"/>')
    out.append('  </bpmn:process>')
    out.append(f'  <bpmndi:BPMNDiagram id="Dia_{pid}"><bpmndi:BPMNPlane id="Plane_{pid}" bpmnElement="Collab_{pid}">')
    out.append(f'    <bpmndi:BPMNShape id="Pool_{pid}_di" bpmnElement="Pool_{pid}" isHorizontal="true"><dc:Bounds x="{X0}" y="{Y0}" width="{W}" height="{H}"/></bpmndi:BPMNShape>')
    y = Y0
    for l in lanes:
        out.append(f'    <bpmndi:BPMNShape id="{l["id"]}_di" bpmnElement="{l["id"]}" isHorizontal="true"><dc:Bounds x="{X0+30}" y="{y}" width="{W-30}" height="{l["h"]}"/></bpmndi:BPMNShape>')
        y += l["h"]
    for e in proc["elements"]:
        x, yy, w, h = box(e)
        extra = ' isMarkerVisible="true"' if e["t"] == "xor" else ""
        out.append(f'    <bpmndi:BPMNShape id="{e["id"]}_di" bpmnElement="{e["id"]}"{extra}><dc:Bounds x="{x:.0f}" y="{yy:.0f}" width="{w}" height="{h}"/></bpmndi:BPMNShape>')
    for f in proc["flows"]:
        pts = "".join(f'<di:waypoint x="{px:.0f}" y="{py:.0f}"/>' for px, py in route(f, E))
        out.append(f'    <bpmndi:BPMNEdge id="{f["id"]}_di" bpmnElement="{f["id"]}">{pts}</bpmndi:BPMNEdge>')
    for a in proc.get("notes", []):
        out.append(f'    <bpmndi:BPMNShape id="{a["id"]}_di" bpmnElement="{a["id"]}"><dc:Bounds x="{a["x"]}" y="{a["y"]}" width="{a["w"]}" height="{a["h"]}"/></bpmndi:BPMNShape>')
        e = E[a["ref"]]
        bx_, by_, bw_, bh_ = box(e); left = a["x"] < e["x"]
        sx = bx_ if left else bx_ + bw_; nx = a["x"] + a["w"] if left else a["x"]
        out.append(f'    <bpmndi:BPMNEdge id="As_{a["id"]}_di" bpmnElement="As_{a["id"]}"><di:waypoint x="{sx:.0f}" y="{e["y"]:.0f}"/><di:waypoint x="{nx:.0f}" y="{a["y"]+a["h"]/2:.0f}"/></bpmndi:BPMNEdge>')
    out.append('  </bpmndi:BPMNPlane></bpmndi:BPMNDiagram>')
    out.append('</bpmn:definitions>')
    return "\n".join(out)

# ----------------------------------------------------------------- PDF
def wrap(c, text, width, font, size):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if c.stringWidth(t, font, size) <= width:
                cur = t
            else:
                lines.append(cur); cur = w
        lines.append(cur)
    return lines

def draw(c, proc, page_h, scale, ox, oy, legend):
    E = {e["id"]: e for e in proc["elements"]}
    T = lambda x, y: (ox + x * scale, page_h - (oy + y * scale))
    pool = proc["pool"]; X0, Y0, W = pool["x"], pool["y"], pool["w"]
    H = sum(l["h"] for l in proc["lanes"])
    c.setFont("Helvetica-Bold", 16); c.setFillColor(black)
    c.drawString(*T(X0, Y0 - 40), proc["name"])
    c.setFont("Helvetica", 9.5); c.setFillColor(HexColor("#444444"))
    for i, line in enumerate(proc["subtitle"]):
        c.drawString(*T(X0, Y0 - 22 + i * 12), line)
    c.setStrokeColor(black); c.setLineWidth(1.2)
    x, y = T(X0, Y0 + H); c.rect(x, y, W * scale, H * scale)
    # nome pool verticale
    c.saveState(); c.translate(*T(X0 + 18, Y0 + H / 2)); c.rotate(90); c.setFont("Helvetica-Bold", 10); c.setFillColor(black)
    c.drawCentredString(0, 0, pool["name"]); c.restoreState()
    c.line(*T(X0 + 30, Y0), *T(X0 + 30, Y0 + H))
    yy = Y0
    for i, l in enumerate(proc["lanes"]):
        c.setFillColor(HexColor(l.get("color", "#ffffff")))
        x, y = T(X0 + 30, yy + l["h"]); c.rect(x, y, (W - 30) * scale, l["h"] * scale, stroke=1, fill=1)
        c.saveState(); c.translate(*T(X0 + 46, yy + l["h"] / 2)); c.rotate(90); c.setFont("Helvetica", 9.5); c.setFillColor(black)
        c.drawCentredString(0, 0, l["name"]); c.restoreState()
        c.line(*T(X0 + 60, yy), *T(X0 + 60, yy + l["h"]))
        yy += l["h"]
    # flussi
    for f in proc["flows"]:
        pts = [T(*p) for p in route(f, E)]
        c.setStrokeColor(black); c.setLineWidth(1)
        p = c.beginPath(); p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        c.drawPath(p, stroke=1, fill=0)
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        import math
        a = math.atan2(y2 - y1, x2 - x1); L = 7
        c.setFillColor(black)
        ar = c.beginPath(); ar.moveTo(x2, y2)
        ar.lineTo(x2 - L * math.cos(a - 0.4), y2 - L * math.sin(a - 0.4))
        ar.lineTo(x2 - L * math.cos(a + 0.4), y2 - L * math.sin(a + 0.4)); ar.close()
        c.drawPath(ar, stroke=0, fill=1)
        if f.get("label"):
            lx, ly = f.get("lpos", None) or route(f, E)[0]
            dx, dy = f.get("loff", (6, -6))
            c.setFont("Helvetica-Oblique", 8.5); c.setFillColor(HexColor("#222222"))
            c.drawString(*T(lx + dx, ly + dy), f["label"])
    # elementi
    for e in proc["elements"]:
        bx, by, w, h = box(e)
        if e["t"] in ("start", "end"):
            cx, cy = T(e["x"], e["y"]); r = w / 2 * scale
            c.setFillColor(white); c.setStrokeColor(black); c.setLineWidth(1.2 if e["t"] == "start" else 3)
            c.circle(cx, cy, r, stroke=1, fill=1)
            lines = wrap(c, e["label"], 110 * scale, "Helvetica", 8.5)
            c.setFont("Helvetica", 8.5); c.setFillColor(black)
            for i, ln in enumerate(lines):
                c.drawCentredString(cx, cy - r - 11 - i * 10, ln)
        elif e["t"] == "task":
            x, y = T(bx, by + h)
            c.setFillColor(HexColor(e.get("fill", "#ffffff"))); c.setStrokeColor(black); c.setLineWidth(1.1)
            c.roundRect(x, y, w * scale, h * scale, 8 * scale, stroke=1, fill=1)
            lines = wrap(c, e["label"], (w - 12) * scale, "Helvetica", 8.5)
            c.setFont("Helvetica", 8.5); c.setFillColor(black)
            cx, cy = T(e["x"], e["y"])
            start = cy + (len(lines) - 1) * 5 - 3
            for i, ln in enumerate(lines):
                c.drawCentredString(cx, start - i * 10, ln)
            if e.get("loop"):
                lx, ly = T(e["x"], by + h - 9)
                c.setLineWidth(1); c.arc(lx - 5, ly - 5, lx + 5, ly + 5, 120, 300)
        elif e["t"] == "xor":
            cx, cy = T(e["x"], e["y"]); r = w / 2 * scale
            c.setFillColor(white); c.setStrokeColor(black); c.setLineWidth(1.2)
            d = c.beginPath(); d.moveTo(cx, cy + r); d.lineTo(cx + r, cy); d.lineTo(cx, cy - r); d.lineTo(cx - r, cy); d.close()
            c.drawPath(d, stroke=1, fill=1)
            c.setLineWidth(2.2); k = r * 0.38
            c.line(cx - k, cy - k, cx + k, cy + k); c.line(cx - k, cy + k, cx + k, cy - k)
            if e["label"]:
                c.setFont("Helvetica-Bold", 8.5); c.setFillColor(black)
                pos = e.get("lpos", "top")
                lines = wrap(c, e["label"], 120 * scale, "Helvetica-Bold", 8.5)
                for i, ln in enumerate(lines):
                    if pos == "top":
                        c.drawCentredString(cx, cy + r + 6 + (len(lines) - 1 - i) * 10, ln)
                    else:
                        c.drawCentredString(cx, cy - r - 12 - i * 10, ln)
    for a in proc.get("notes", []):
        e = E[a["ref"]]
        bx_, by_, bw_, bh_ = box(e)
        left = a["x"] < e["x"]
        sx = bx_ if left else bx_ + bw_
        nx = a["x"] + a["w"] if left else a["x"]
        c.setStrokeColor(HexColor("#666666")); c.setDash(2, 2); c.setLineWidth(0.8)
        c.line(*T(sx, e["y"]), *T(nx, a["y"] + a["h"] / 2)); c.setDash()
        c.setLineWidth(1)
        c.line(*T(a["x"] + 12, a["y"]), *T(a["x"], a["y"])); c.line(*T(a["x"], a["y"]), *T(a["x"], a["y"] + a["h"]))
        c.line(*T(a["x"], a["y"] + a["h"]), *T(a["x"] + 12, a["y"] + a["h"]))
        c.setFont("Helvetica", 8.2); c.setFillColor(HexColor("#222222"))
        for i, ln in enumerate(wrap(c, a["text"], (a["w"] - 10) * scale, "Helvetica", 8.2)):
            c.drawString(*T(a["x"] + 6, a["y"] + 13 + i * 10.5), ln)
    if legend:
        lx, ly = legend
        c.setFont("Helvetica", 8.5); c.setFillColor(HexColor("#333333"))
        for i, ln in enumerate(proc.get("legend", [])):
            c.drawString(*T(lx, ly + i * 12), ln)

# ----------------------------------------------------------------- modello 1: risposta a una domanda
P1 = {
 "id": "Processo_Risposta", "name": "Processo 1 - Risposta a una domanda (configurazioni A e B)",
 "subtitle": ["Prototipo RAG per i regolamenti UniPD. A = RAG di riferimento (baseline); B = RAG con controllo esplicito della sufficienza delle evidenze.",
              "Le due configurazioni condividono recupero e generazione: B aggiunge solo il controllo (attività evidenziata in arancione)."],
 "pool": {"name": "Assistente RAG regolamenti UniPD", "x": 0, "y": 60, "w": 1720},
 "lanes": [{"id": "L_utente", "name": "Studente", "h": 150, "color": "#f7f7f7"},
           {"id": "L_sistema", "name": "Prototipo RAG", "h": 230, "color": "#ffffff"},
           {"id": "L_llm", "name": "Claude (LLM)", "h": 150, "color": "#f2f6fb"}],
 "elements": [
  {"id": "S1", "t": "start", "lane": "L_utente", "x": 115, "y": 135, "label": "Domanda dello studente"},
  {"id": "T1", "t": "task", "lane": "L_sistema", "x": 215, "y": 325, "label": "Recupera i passaggi pertinenti (BM25)"},
  {"id": "T2", "t": "task", "lane": "L_sistema", "x": 375, "y": 325, "label": "Sostituisce i passaggi con gli articoli interi (max 5)"},
  {"id": "G1", "t": "xor", "lane": "L_sistema", "x": 505, "y": 325, "label": "Configurazione?", "lpos": "top"},
  {"id": "T3", "t": "task", "lane": "L_llm", "x": 625, "y": 515, "label": "Valuta se le evidenze sono sufficienti (output strutturato)", "fill": "#fde9d2"},
  {"id": "G2", "t": "xor", "lane": "L_sistema", "x": 755, "y": 375, "label": "Verdetto?", "lpos": "bottom"},
  {"id": "T4", "t": "task", "lane": "L_llm", "x": 925, "y": 515, "label": "Genera la risposta citando i passaggi [P1]..."},
  {"id": "T5", "t": "task", "lane": "L_sistema", "x": 925, "y": 250, "label": "Prepara il messaggio di astensione"},
  {"id": "T6", "t": "task", "lane": "L_sistema", "x": 925, "y": 333, "label": "Prepara la domanda di chiarimento"},
  {"id": "T7", "t": "task", "lane": "L_sistema", "x": 1085, "y": 405, "label": "Estrae citazioni; se inizia con [NON_RISPONDO] = astensione"},
  {"id": "G3", "t": "xor", "lane": "L_sistema", "x": 1215, "y": 333, "label": "", "lpos": "top"},
  {"id": "T8", "t": "task", "lane": "L_sistema", "x": 1335, "y": 333, "label": "Registra il log (passaggi, verdetto, risposta, token, tempi)"},
  {"id": "T9", "t": "task", "lane": "L_utente", "x": 1495, "y": 135, "label": "Riceve risposta, astensione o richiesta di chiarimento"},
  {"id": "E1", "t": "end", "lane": "L_utente", "x": 1640, "y": 135, "label": "Esito ricevuto"},
 ],
 "flows": [
  {"id": "F1", "s": "S1", "t": "T1", "sides": ("r", "t")},
  {"id": "F2", "s": "T1", "t": "T2"},
  {"id": "F3", "s": "T2", "t": "G1"},
  {"id": "F4", "s": "G1", "t": "T3", "label": "B: controllo evidenze", "sides": ("b", "l"), "lpos": (505, 350), "loff": (-118, 40)},
  {"id": "F5", "s": "G1", "t": "T4", "label": "A: baseline", "wp": [(530, 325), (560, 325), (560, 460), (925, 460), (925, 480)], "lpos": (560, 460), "loff": (8, -5)},
  {"id": "F6", "s": "T3", "t": "G2", "wp": [(690, 515), (705, 515), (705, 375), (730, 375)]},
  {"id": "F7", "s": "G2", "t": "T4", "label": "sufficiente", "wp": [(755, 400), (755, 500), (860, 500)], "lpos": (755, 500), "loff": (6, -5)},
  {"id": "F8", "s": "G2", "t": "T5", "label": "insufficiente", "wp": [(755, 350), (755, 250), (860, 250)], "lpos": (755, 250), "loff": (6, -5)},
  {"id": "F9", "s": "G2", "t": "T6", "label": "ambigua", "wp": [(780, 375), (805, 375), (805, 333), (860, 333)], "lpos": (805, 333), "loff": (6, -5)},
  {"id": "F10", "s": "T4", "t": "T7", "sides": ("r", "b")},
  {"id": "F11", "s": "T5", "t": "G3", "wp": [(990, 250), (1215, 250), (1215, 308)]},
  {"id": "F12", "s": "T6", "t": "G3", "wp": [(990, 333), (1190, 333)]},
  {"id": "F13", "s": "T7", "t": "G3", "wp": [(1150, 405), (1215, 405), (1215, 358)]},
  {"id": "F14", "s": "G3", "t": "T8"},
  {"id": "F15", "s": "T8", "t": "T9", "sides": ("r", "b")},
  {"id": "F16", "s": "T9", "t": "E1"},
 ],
 "notes": [{"id": "N1", "ref": "T4", "x": 1180, "y": 490, "w": 250, "h": 52,
            "text": "Stesso prompt di generazione in A e B: usa solo i passaggi, cita le fonti, non inventa."},
           {"id": "N2", "ref": "T3", "x": 200, "y": 478, "w": 230, "h": 64,
            "text": "Verdetto: sufficient / insufficient / ambiguous, con motivazione, passaggi utili, informazione mancante."}],
 "legend": ["Simboli: cerchio sottile = inizio; cerchio spesso = fine; rettangolo = attività; rombo con X = scelta esclusiva (gateway XOR)."],
}

# ----------------------------------------------------------------- modello 2: esperimento
P2 = {
 "id": "Processo_Esperimento", "name": "Processo 2 - Esperimento di valutazione",
 "subtitle": ["Dalla preparazione del corpus all'analisi degli errori. Il ciclo si ripete finché i risultati non sono adeguati (es. dataset v2 dopo il primo esperimento).",
              "Comandi del prototipo: ingest, run, evaluate."],
 "pool": {"name": "Tesi: valutazione dell'assistente RAG", "x": 0, "y": 60, "w": 1720},
 "lanes": [{"id": "L_ric", "name": "Studente / ricercatore", "h": 230, "color": "#f7f7f7"},
           {"id": "L_proto", "name": "Prototipo RAG", "h": 170, "color": "#ffffff"}],
 "elements": [
  {"id": "S1", "t": "start", "lane": "L_ric", "x": 115, "y": 210, "label": "Inizio"},
  {"id": "A1", "t": "task", "lane": "L_ric", "x": 225, "y": 210, "label": "Scarica i regolamenti UniPD (PDF)"},
  {"id": "A2", "t": "task", "lane": "L_proto", "x": 385, "y": 375, "label": "ingest: divide i regolamenti in passaggi per articolo"},
  {"id": "A3", "t": "task", "lane": "L_ric", "x": 545, "y": 210, "label": "Scrive il dataset: risolvibili, non risolvibili, ambigue"},
  {"id": "A4", "t": "task", "lane": "L_proto", "x": 705, "y": 375, "label": "run: esegue A e B su ogni domanda (Processo 1)", "loop": True},
  {"id": "A5", "t": "task", "lane": "L_proto", "x": 865, "y": 375, "label": "evaluate: metriche automatiche e foglio di annotazione"},
  {"id": "A6", "t": "task", "lane": "L_ric", "x": 1025, "y": 210, "label": "Annota a mano: corretta, completa, supportata"},
  {"id": "A7", "t": "task", "lane": "L_ric", "x": 1185, "y": 210, "label": "Analisi degli errori: recupero, decisione, generazione"},
  {"id": "G1", "t": "xor", "lane": "L_ric", "x": 1320, "y": 210, "label": "Risultati adeguati?", "lpos": "bottom"},
  {"id": "A8", "t": "task", "lane": "L_ric", "x": 1320, "y": 110, "label": "Migliora dataset o recupero"},
  {"id": "A9", "t": "task", "lane": "L_ric", "x": 1470, "y": 210, "label": "Scrive i risultati nella tesi"},
  {"id": "E1", "t": "end", "lane": "L_ric", "x": 1615, "y": 210, "label": "Fine"},
 ],
 "flows": [
  {"id": "F1", "s": "S1", "t": "A1"},
  {"id": "F2", "s": "A1", "t": "A2", "sides": ("b", "l")},
  {"id": "F3", "s": "A2", "t": "A3", "sides": ("r", "b")},
  {"id": "F4", "s": "A3", "t": "A4", "wp": [(610, 210), (665, 210), (665, 340)]},
  {"id": "F5", "s": "A4", "t": "A5"},
  {"id": "F6", "s": "A5", "t": "A6", "sides": ("r", "b")},
  {"id": "F7", "s": "A6", "t": "A7"},
  {"id": "F8", "s": "A7", "t": "G1"},
  {"id": "F9", "s": "G1", "t": "A9", "label": "sì", "lpos": (1345, 210), "loff": (6, -6)},
  {"id": "F10", "s": "G1", "t": "A8", "label": "no", "wp": [(1320, 185), (1320, 145)], "lpos": (1320, 165), "loff": (6, 0)},
  {"id": "F11", "s": "A8", "t": "A4", "wp": [(1255, 110), (745, 110), (745, 340)]},
  {"id": "F12", "s": "A9", "t": "E1"},
 ],
 "legend": ["Il cerchio nell'attività run indica che viene ripetuta per ogni domanda (e per ogni ripetizione, opzione --repeats)."],
}

if __name__ == "__main__":
    import sys
    outdir = sys.argv[1]
    for P, fn in [(P1, "1_risposta_domanda.bpmn"), (P2, "2_esperimento.bpmn")]:
        open(f"{outdir}/{fn}", "w", encoding="utf-8").write(to_bpmn(P))
    c = canvas.Canvas(f"{outdir}/BPMN_prototipo_RAG.pdf")
    c.setTitle("BPMN - Prototipo RAG regolamenti UniPD")
    for P, extra in [(P1, 580), (P2, 420)]:
        scale = 1.0
        pw = 1780; ph = P["pool"]["y"] + sum(l["h"] for l in P["lanes"]) + 110
        c.setPageSize((pw, ph))
        draw(c, P, ph, scale, 30, 40, legend=(0, P["pool"]["y"] + sum(l["h"] for l in P["lanes"]) + 25))
        c.showPage()
    c.save()
