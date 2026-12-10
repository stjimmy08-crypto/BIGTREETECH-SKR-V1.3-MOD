import json, os, sys
from PIL import Image
src, menus, out = sys.argv[1], sys.argv[2], sys.argv[3]
d = json.load(open(menus))
need = set(d["icons"]) | {"printing_nozzle","printing_bed","printing_fan","printing_speed","printing_timer","printing_zlayer",
  "status_nozzle","status_bed","status_fan","status_speed","mainmenu","infobox","print","pause","babystep","more","stop","logo",
  "page_up","page_down","back","ontft_sd","u_disk","file","folder"}
files = {f[:-4].lower(): f for f in os.listdir(src) if f.lower().endswith(".bmp")}
done, total = [], 0
for n in sorted(need):
    if n not in files: print("skip", n); continue
    im = Image.open(os.path.join(src, files[n])).convert("RGB")
    p = os.path.join(out, n + ".png"); im.save(p, optimize=True)
    total += os.path.getsize(p); done.append(n)
print(len(done), "icons,", round(total/1024), "KB")
