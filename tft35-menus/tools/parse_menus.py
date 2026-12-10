import re, os, json, sys
ROOT = sys.argv[1]; OUT = sys.argv[2]
U = os.path.join(ROOT, "TFT/src/User")

def read(p): return open(p, encoding="utf-8", errors="replace").read()

# ---- defines from the config used by TFT35 E3 V3.0
defines = {}
for f in ["Configuration.h", "Variants/pin_TFT35_V3_0.h", "Variants/pin_TFT35_E3_V3_0.h"]:
    for m in re.finditer(r'^\s*#define\s+(\w+)(?:[ \t]+([^\n/]*))?', read(os.path.join(U, f)), re.M):
        defines[m.group(1)] = (m.group(2) or "1").strip()
defines.update({"TFT35_V3_0": "1", "TFT35_E3_V3_0": "1"})

def ev(expr):
    e = re.sub(r'defined\s*\(\s*(\w+)\s*\)', lambda m: "1" if m.group(1) in defines else "0", expr)
    e = re.sub(r'defined\s+(\w+)', lambda m: "1" if m.group(1) in defines else "0", e)
    e = e.replace("&&", " and ").replace("||", " or ").replace("!", " not ").replace(" not =", "!=")
    e = re.sub(r'\b([A-Za-z_]\w*)\b', lambda m: m.group(1) if m.group(1) in ("and","or","not") else
               (defines.get(m.group(1), "0") if re.fullmatch(r'-?\d+', defines.get(m.group(1), "0") or "0") else "1"), e)
    try: return bool(eval(e))
    except Exception: return True

def preprocess(src):
    out, stack = [], []  # stack of [active_now, any_taken, parent_active]
    active = True
    for line in src.split("\n"):
        s = line.strip()
        m = re.match(r'#\s*(ifdef|ifndef|if|elif|else|endif)\b(.*)', s)
        if m:
            d, rest = m.group(1), m.group(2).strip()
            rest = rest.split("//")[0].strip()
            if d in ("ifdef", "ifndef", "if"):
                c = (rest in defines) if d == "ifdef" else (rest not in defines) if d == "ifndef" else ev(rest)
                stack.append([active and c, c, active]); active = active and c
            elif d == "elif":
                top = stack[-1]; c = (not top[1]) and ev(rest)
                top[0] = top[2] and c; top[1] = top[1] or c; active = top[0]
            elif d == "else":
                top = stack[-1]; c = not top[1]; top[0] = top[2] and c; top[1] = True; active = top[0]
            elif d == "endif":
                top = stack.pop(); active = top[2]
            continue
        if active: out.append(line)
    return "\n".join(out)

def block(src, start):
    i = src.index("{", start); depth = 0
    for j in range(i, len(src)):
        if src[j] == "{": depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0: return src[i:j+1], j+1
    return src[i:], len(src)

# ---- labels
def strings(lang):
    d = {}
    for m in re.finditer(r'#define\s+STRING_(\w+)\s+"((?:[^"\\]|\\.)*)"', read(os.path.join(U, f"API/Language/language_{lang}.h"))):
        d[m.group(1)] = m.group(2).replace('\\"', '"')
    return d
EN, ES = strings("en"), strings("es")
def lab(l):
    k = l.replace("LABEL_", "")
    if k in ("BACKGROUND", "NULL"): return {"en": "", "es": ""}
    return {"en": EN.get(k, k), "es": ES.get(k, EN.get(k, k))}

menus, lists, used_icons = {}, {}, set()
for fn in sorted(os.listdir(os.path.join(U, "Menu"))):
    if not fn.endswith(".c"): continue
    src = preprocess(read(os.path.join(U, "Menu", fn)))
    src_nc = re.sub(r'//[^\n]*', '', src)
    enums = {}
    for em in re.finditer(r'\benum\s*\w*\s*\{([^}]*)\}', src_nc):
        v = -1
        for part in em.group(1).split(","):
            part = part.strip()
            if not part: continue
            mm = re.match(r'(\w+)\s*(?:=\s*(\d+))?', part)
            if not mm: continue
            v = int(mm.group(2)) if mm.group(2) else v + 1
            enums[mm.group(1)] = v
    def idx(t):
        mk = re.fullmatch(r'KEY_ICON_(\d)', t)
        if mk: return int(mk.group(1))
        if t.isdigit(): return int(t)
        return enums.get(t)
    # named MENUITEMS / LISTITEMS / LISTITEM arrays anywhere in the file
    named = {}
    for m in re.finditer(r'\b(MENUITEMS|LISTITEMS|LISTITEM)\s+(\w+)\s*(\[[^\]]*\])?\s*=', src_nc):
        body, _ = block(src_nc, m.end())
        named[m.group(2)] = (m.group(1), body)
    # functions
    for m in re.finditer(r'\bvoid\s+(menu\w+)\s*\(\s*void\s*\)\s*\{', src_nc):
        name = m.group(1)
        body, _ = block(src_nc, m.end() - 1)
        # which MENUITEMS does it draw?
        drawn = re.findall(r'menuDrawPage\s*\(\s*&\s*(\w+)', body)
        ldrawn = re.findall(r'menuDrawListPage\s*\(\s*&\s*(\w+)', body)
        # navigation
        nav = {}
        for cm in re.finditer(r'case\s+(KEY_\w+)\s*:(.*?)(?=case\s+KEY_|default\s*:|\Z)', body, re.S):
            ki = idx(cm.group(1))
            if ki is None: continue
            seg = cm.group(2)
            t = re.search(r'infoMenu\.menu\[\s*\+\+infoMenu\.cur\s*\]\s*=\s*(menu\w+)', seg) or \
                re.search(r'infoMenu\.menu\[\s*infoMenu\.cur\s*\]\s*=\s*(menu\w+)', seg)
            if t: nav[ki] = t.group(1)
            elif re.search(r'infoMenu\.cur--', seg): nav[ki] = "__back"
            else:
                g = re.search(r'(?:storeCmd|mustStoreCmd|mustStoreScript|Serial_Puts)\s*\(([^;]*)\)', seg)
                if g:
                    lits = re.findall(r'"((?:[^"\\]|\\.)*)"', g.group(1))
                    if lits: nav[ki] = "__cmd:" + lits[-1].replace("\\n", " ").strip()
        if drawn and drawn[0] in named and named[drawn[0]][0] == "MENUITEMS":
            b = named[drawn[0]][1]
            title = re.search(r'(LABEL_\w+)', b).group(1)
            items = re.findall(r'\{\s*(ICON_\w+)\s*,\s*(LABEL_\w+)\s*\}', b)[:8]
            its = []
            for i, (ic, lb) in enumerate(items):
                icon = ic.replace("ICON_", "").lower()
                if icon not in ("background", "null"): used_icons.add(icon)
                else: icon = None
                its.append({"icon": icon, "label": lab(lb), "to": nav.get(i)})
            for am in re.finditer(r'\w+\.items\[(\w+)\]\.icon\s*=\s*(ICON_\w+)', body):
                k = idx(am.group(1))
                if k is None or k >= len(its) or its[k]["icon"]: continue
                ic = am.group(2).replace("ICON_", "").lower()
                if ic in ("background", "null"): continue
                its[k]["icon"] = ic; used_icons.add(ic)
                lm = re.search(r'\w+\.items\[' + am.group(1) + r'\]\.label\.index\s*=\s*(LABEL_\w+)', body[am.end():am.end()+300])
                if lm and not its[k]["label"]["en"]: its[k]["label"] = lab(lm.group(1))
            menus[name] = {"file": fn, "title": lab(title), "items": its}
        elif ldrawn or "LISTITEMS" in body or any(n in body for n, v in named.items() if v[0] == "LISTITEM"):
            # list screen: title + rows from LISTITEM arrays / LISTITEMS used here
            cand = [n for n, v in named.items() if v[0] in ("LISTITEM", "LISTITEMS") and re.search(r'\b' + n + r'\b', body)]
            title, rows = None, []
            for n in cand:
                k, b = named[n]
                if k == "LISTITEMS" and not title:
                    t = re.search(r'(LABEL_\w+)', b); title = t.group(1) if t else None
                for r in re.findall(r'\{\s*(ICONCHAR_\w+)\s*,\s*(LIST_\w+)\s*,\s*(LABEL_\w+)\s*,\s*(LABEL_\w+)\s*\}', b):
                    if r[2] not in ("LABEL_BACKGROUND",):
                        rows.append({"type": r[1], "label": lab(r[2])})
            # also inline LISTITEMS declared in body
            for lm in re.finditer(r'LISTITEMS\s+\w+\s*=', body):
                b, _ = block(body, lm.end())
                t = re.search(r'(LABEL_\w+)', b)
                if t and not title: title = t.group(1)
                for r in re.findall(r'\{\s*(ICONCHAR_\w+)\s*,\s*(LIST_\w+)\s*,\s*(LABEL_\w+)\s*,\s*(LABEL_\w+)\s*\}', b):
                    if r[2] != "LABEL_BACKGROUND": rows.append({"type": r[1], "label": lab(r[2])})
            if not rows:
                for n, (k, b) in named.items():
                    if k == "LISTITEM":
                        for r in re.findall(r'\{\s*(ICONCHAR_\w+)\s*,\s*(LIST_\w+)\s*,\s*(LABEL_\w+)\s*,\s*(LABEL_\w+)\s*\}', b):
                            if r[2] != "LABEL_BACKGROUND": rows.append({"type": r[1], "label": lab(r[2])})
            seen = set(); rows = [r for r in rows if not (r["label"]["en"] in seen or seen.add(r["label"]["en"]))]
            rows = [r for r in rows if r["label"]["en"] != "DYNAMIC"]
            if title and rows and title != "LABEL_DYNAMIC":
                lists[name] = {"file": fn, "title": lab(title), "rows": rows}
if "menuMain" in menus:
    menus["menuMain"]["items"][5]["to"] = "menuCustom"
    menus["menuMain"]["items"][7]["to"] = "__back"
json.dump({"menus": menus, "lists": lists, "icons": sorted(used_icons)}, open(OUT, "w"), ensure_ascii=False, indent=1)
print(len(menus), "icon menus;", len(lists), "list menus;", len(used_icons), "icons")
