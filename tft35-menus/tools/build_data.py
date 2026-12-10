import json, sys, os
from PIL import Image
d = json.load(open(sys.argv[1])); icdir = sys.argv[2]; out = sys.argv[3]
L = lambda es, en=None: {"es": es, "en": en or es}
S = {}
for k, m in d["menus"].items():
    S[k] = {"type": "icons", "title": m["title"], "items": m["items"]}
for k, m in d["lists"].items():
    if k == "menuNotification": continue
    S[k] = {"type": "list", "title": m["title"], "rows": m["rows"]}
# value panels (sample values)
vals = {"menuHeat": "Punta  23 / 0 °C", "menuFan": "Ventilador  0 %", "menuExtrude": "E  0.00 mm", "menuSpeed": "Velocidad  100 %",
        "menuBabystep": "Z  0.00 mm", "menuPid": "Punta  200 °C", "menuCaseLight": "Luz  50 %", "menuMBL": "Z  0.000 mm",
        "menuZOffset": "Z  -1.50 mm", "menuTuneExtruder": "Punta  200 °C", "menuNewExtruderESteps": "E  93.00 pasos/mm",
        "menuLoadUnload": "Punta  23 / 0 °C"}
for k, v in vals.items():
    if k in S: S[k]["value"] = v
# preheat presets from config.ini
pre = [("PLA", "200 / 60"), ("PETG", "240 / 70"), ("ABS", "230 / 90"), ("WOOD", "170 / 50"), ("TPU", "220 / 50")]
for i, (n, t) in enumerate(pre):
    S["menuPreheat"]["items"][i] = {"icon": "preheat", "label": L(n), "sub": t + " °C", "to": "__cmd:M140 / M104 (" + n + ")"}
# status screen
st = S["menuStatus"]; st["type"] = "status"
nav = {0: "menuHeat", 1: "menuHeat", 2: "menuFan", 3: "menuSpeed", 4: "menuMain", 7: "menuPrint"}
for i, t in nav.items(): st["items"][i]["to"] = t
st["items"][4]["icon"] = "mainmenu"
st["stat"] = [["Punta", "23/0°"], ["Cama", "22/0°"], ["F0", "0%"], ["Velocidad", "100%"]]
# printing screen
pr = S["menuPrinting"]; pr["type"] = "printing"; pr["name"] = L("Imprimiendo", "Printing"); pr["title"] = L("chassis_m1_PETG_2h42m.gcode · 42%")
pr["items"][4] = {"icon": "pause", "label": L("Pausa", "Pause"), "to": "__cmd:M25"}
pr["items"][5]["icon"] = "babystep"; pr["items"][7]["to"] = "menuStatus"
pr["picons"] = [["printing_nozzle", "200/200°"], ["printing_bed", "60/60°"], ["printing_fan", "100%"],
                ["printing_timer", "00:42:10"], ["printing_zlayer", "1.20 mm"], ["printing_speed", "100%"]]
# info screens
def info(title, icon, lines, note):
    return {"type": "info", "title": title, "icon": icon, "lines": lines, "note": note}
S["menuTerminal"] = info(L("Terminal"), "gcode", ["> M105", "ok T:23.1 /0.0 B:22.9 /0.0 @:0 B@:0", "> G28", "ok"],
    L("Teclado en pantalla para enviar G-code a Marlin y leer sus respuestas.", "On-screen keyboard to send G-code to Marlin and read its replies."))
S["menuInfo"] = info(L("Informar", "Screen info"), "screen_info", ["Hardware: TFT35_E3_V3.0", "Firmware: 27", "Impresora: datos de M115"],
    L("Versión de la pantalla y datos que la impresora devuelve con M115.", "Screen version and the data the printer returns with M115."))
S["menuLanguage"] = {"type": "list", "title": L("Idioma", "Language"), "rows": [{"type": "LIST_LABEL", "label": L("English")}, {"type": "LIST_LABEL", "label": L("Español")}]}
S["menuBaudrate"] = {"type": "list", "title": L("BaudRate"), "rows": [{"type": "LIST_RADIO", "label": L(b), "on": b == "115200"} for b in ["2400","9600","19200","38400","57600","115200","250000","500000","1000000"]]}
cus = [("Disable steppers","M84"),("Init sd card","M21"),("Release sd card","M22"),("Restore leveling","M420 S1"),("Save to EEPROM","M500"),("Restore from EEPROM","M501"),("EEPROM defaults","M502")]
S["menuCustom"] = {"type": "list", "title": L("Personalizar", "Custom"), "rows": [{"type": "LIST_CMD", "label": L(a), "cmd": b} for a, b in cus]}
S["menuMeshEditor"] = info(L("Mesh edit"), "mesh_editor", ["0.012  -0.034   0.051", "-0.020   0.000   0.018", "0.044   0.010  -0.008"],
    L("Rejilla de la malla de nivelación; se toca un punto para cambiar su altura.", "Leveling mesh grid; tap a point to change its height."))
S["menuDisconnect"] = info(L("Desconectar", "Disconnect"), "disconnect", ["Puerto serie liberado"],
    L("Suelta el puerto serie para que otro equipo hable con la placa. Se toca para reconectar.", "Frees the serial port so another device can talk to the board. Tap to reconnect."))
S["menuPrintFromSource"] = {"type": "files", "title": L("SD TFT", "TFT SD"), "files": ["chassis_m1_PETG_2h42m.gcode"], "items": S["menuPrintFromSource"]["items"]}
S["boot"] = {"type": "boot", "title": L("Arranque", "Boot")}
# icon sizes
sizes = {f[:-4]: Image.open(os.path.join(icdir, f)).size for f in os.listdir(icdir)}
# tree via BFS
order, parent, q = [], {"boot": None}, ["boot"]
kids = {"boot": ["menuStatus"], "menuPrintFromSource": ["menuPrinting"], "menuBedLevelingLayer2": ["menuBLTouch", "menuUBLSaveLoad"], "menuTuneExtruder": ["menuNewExtruderESteps"]}
S.pop("menuPidWait", None)
while q:
    k = q.pop(0); order.append(k)
    sc = S[k]; nxt = list(kids.get(k, []))
    for it in sc.get("items", []):
        t = it.get("to")
        if t and not t.startswith("__") and t in S: nxt.append(t)
    for t in nxt:
        if t not in parent: parent[t] = k; q.append(t)
missing = [k for k in S if k not in parent]
json.dump({"screens": S, "order": order, "parent": parent, "sizes": sizes}, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
print(len(S), "screens;", len(order), "reachable; unreachable:", missing)
