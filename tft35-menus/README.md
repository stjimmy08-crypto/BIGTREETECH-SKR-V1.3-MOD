# Menús de la TFT35-E3 V3.0 (firmware 27)

Simulador navegable de los menús del modo táctil, reconstruido a partir del código fuente
del firmware BIGTREETECH-TouchScreenFirmware (versión 27) y de los iconos del tema
"Unified Menu Material theme". Abrir `index.html` en el navegador. Estilo HUD: fondo #0B0E17, cian #1CC8FF, azul petróleo #0A3847, blanco azulado #D8F6FF y ámbar #FF9E00.

Los valores de temperatura, porcentajes y el archivo en impresión son de ejemplo.

## Regenerar

```bash
FW=/ruta/a/bigtreetech-touchscreenfirmware-mod
T="$FW/Copy to SD Card root directory to update/THEME_Unified Menu Material theme/TFT35/bmp"
python3 tools/parse_menus.py "$FW" menus.json
python3 tools/conv.py "$T" menus.json icons
python3 tools/hudify.py icons icons-hud      # iconos en estilo HUD
python3 tools/build_data.py menus.json icons data.json
python3 -c "t=open('tools/template.html').read();dr=open('tools/drawblock.js').read();d=open('data.json').read().replace('</','<\\/');open('index.html','w').write(t.replace('__DRAW__',dr).replace('__DATA__',d))"
```
