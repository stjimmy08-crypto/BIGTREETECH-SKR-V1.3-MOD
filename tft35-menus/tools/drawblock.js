const COL = [20, 135, 250, 365], ROW = [50, 185];
const name = id => id === 'boot' ? u().boot : (tx(S[id].name) || tx(S[id].title) || id);
const img = (n, x, y, w, h) => n && SZ[n] ? `<image href="icons-hud/${esc(n)}.png" x="${x}" y="${y}" width="${w ?? SZ[n][0]}" height="${h ?? SZ[n][1]}"/>` : '';
const label = (s, cx, y, max = 112, size = 17) => {
  if (!s) return '';
  const est = s.length * size * .52, fit = est > max ? ` textLength="${max}" lengthAdjust="spacingAndGlyphs"` : '';
  return `<text x="${cx}" y="${y}" font-size="${size}" fill="#D8F6FF" text-anchor="middle"${fit}>${esc(s)}</text>`;
};
const hit = (i, x, y, w, h, inner) => `<g class="hit" data-i="${i}" tabindex="0" role="button">${inner}<rect class="ring" x="${x - 3}" y="${y - 3}" width="${w + 6}" height="${h + 6}" rx="8"/></g>`;
const title = s => `<rect width="480" height="40" fill="#05080F"/><line x1="0" y1="40.5" x2="480" y2="40.5" stroke="#1CC8FF" stroke-opacity=".45"/><path d="M0 0h6v40H0z" fill="#1CC8FF"/><text x="16" y="28" font-size="21" fill="#D8F6FF">${esc(s)}</text>`;
const slot = (it, i, s) => {
  if (!it || (!it.icon && !tx(it.label))) return '';
  const x = COL[i % 4], y = ROW[i >> 2];
  let g = img(it.icon, x, y, 95, 95) + label(tx(it.label), x + 47.5, y + 114);
  if (it.sub) g += `<text x="${x + 47.5}" y="${y + 88}" font-size="14" fill="#D8F6FF" text-anchor="middle" paint-order="stroke" stroke="#000" stroke-width="3">${esc(it.sub)}</text>`;
  return hit(i, x, y, 95, 118, g);
};
function draw() {
  const s = S[cur]; let h = '<rect width="480" height="320" fill="#05080F"/>';
  if (s.type === 'boot') {
    h += img('logo', 0, 0, 480, 320) + `<g class="hit" data-i="boot" tabindex="0" role="button"><rect x="0" y="0" width="480" height="320" fill="transparent"/><text x="240" y="306" font-size="15" fill="#D8F6FF" text-anchor="middle" paint-order="stroke" stroke="#000" stroke-width="4">${esc(u().tap)}</text></g>`;
  } else if (s.type === 'icons') {
    h += title(tx(s.title));
    if (s.value) h += `<rect x="135" y="50" width="210" height="95" rx="6" fill="#0A3847" stroke="#1CC8FF"/><text x="240" y="105" font-size="19" fill="#D8F6FF" text-anchor="middle" font-family="JetBrains Mono,monospace">${esc(s.value)}</text>`;
    s.items.forEach((it, i) => h += slot(it, i, s));
  } else if (s.type === 'status') {
    h += title(tx(s.title));
    s.stat.forEach((st, i) => {
      const x = COL[i], y = ROW[0], n = ['status_nozzle','status_bed','status_fan','status_speed'][i];
      h += hit(i, x, y, 95, 95, img(n, x, y, 95, 95) + `<text x="${x + 90}" y="${y + 22}" font-size="15" fill="#D8F6FF" text-anchor="end"${st[0].length > 6 ? ' textLength="46" lengthAdjust="spacingAndGlyphs"' : ''}>${esc(st[0])}</text><text x="${x + 47.5}" y="${y + 82}" font-size="16" fill="#D8F6FF" text-anchor="middle" font-family="JetBrains Mono,monospace">${esc(st[1])}</text>`);
    });
    h += slot(s.items[4], 4) + img('infobox', 135, 185, 215, 95) + `<text x="242" y="218" font-size="17" fill="#D8F6FF" text-anchor="middle">${esc(lang === 'es' ? 'Estado' : 'Status')}</text><text x="242" y="266" font-size="17" fill="#D8F6FF" text-anchor="middle">${esc(u().ready)}</text>` + slot(s.items[7], 7);
  } else if (s.type === 'printing') {
    h += title(tx(s.title));
    const xs = [15, 184, 353];
    s.picons.forEach((p, i) => {
      const x = xs[i % 3], y = i < 3 ? 52 : 106, w = SZ[p[0]] ? SZ[p[0]][0] : 121;
      h += img(p[0], x, y, Math.min(w, i % 3 === 2 ? 112 : 154), 50) + `<text x="${x + (i % 3 === 2 ? 106 : 146)}" y="${y + 32}" font-size="15" fill="#D8F6FF" text-anchor="end" font-family="JetBrains Mono,monospace">${esc(p[1])}</text>`;
    });
    h += `<rect x="15" y="164" width="450" height="12" rx="6" fill="#0A3847"/><rect x="15" y="164" width="${450 * .42}" height="12" rx="6" fill="#1CC8FF"/>`;
    [4, 5, 6, 7].forEach(i => h += slot(s.items[i], i));
  } else if (s.type === 'list' || s.type === 'files') {
    h += title(tx(s.title));
    const rows = s.type === 'files' ? s.files.map(f => ({type: 'FILE', label: {es: f, en: f}})) : s.rows;
    const pages = Math.max(1, Math.ceil(rows.length / 5)); page = Math.min(page, pages - 1);
    rows.slice(page * 5, page * 5 + 5).forEach((r, k) => {
      const y = 40 + k * 56, t = tx(r.label);
      let right = '';
      if (r.type === 'LIST_TOGGLE') right = `<rect x="318" y="${y + 17}" width="44" height="22" rx="11" fill="#1CC8FF"/><circle cx="351" cy="${y + 28}" r="8" fill="#05080F"/>`;
      else if (r.type === 'LIST_RADIO') right = `<circle cx="345" cy="${y + 28}" r="9" fill="none" stroke="#1CC8FF" stroke-width="2"/>${r.on ? `<circle cx="345" cy="${y + 28}" r="5" fill="#FF9E00"/>` : ''}`;
      else if (r.type === 'LIST_MOREBUTTON') right = `<text x="360" y="${y + 35}" font-size="22" fill="#D8F6FF" text-anchor="end">›</text>`;
      else if (r.type === 'LIST_CMD') right = `<text x="368" y="${y + 34}" font-size="14" fill="#FF9E00" text-anchor="end" font-family="JetBrains Mono,monospace">${esc(r.cmd)}</text>`;
      else if (r.type === 'LIST_CUSTOMVALUE') right = `<rect x="300" y="${y + 13}" width="70" height="30" rx="4" fill="none" stroke="#1CC8FF66"/><text x="335" y="${y + 33}" font-size="14" fill="#D8F6FF" text-anchor="middle">···</text>`;
      const ic = r.type === 'FILE' ? img('file', 8, y + 8, 40, 40) : '';
      const maxw = r.type === 'LIST_CMD' ? 220 : 270, fs = 17, est = t.length * fs * .52;
      h += `<g class="hit" data-r="${k}" tabindex="0" role="button"><rect x="2" y="${y + 2}" width="378" height="52" rx="4" fill="#0E1524" stroke="#1CC8FF" stroke-opacity=".3"/>${ic}<text x="${ic ? 56 : 12}" y="${y + 34}" font-size="${fs}" fill="#D8F6FF"${est > maxw ? ` textLength="${maxw}" lengthAdjust="spacingAndGlyphs"` : ''}>${esc(t)}</text>${right}<rect class="ring" x="0" y="${y}" width="382" height="56" rx="6"/></g>`;
    });
    const btn = (n, y, a, on) => `<g class="hit" data-a="${a}" tabindex="0" role="button" opacity="${on ? 1 : .25}">${img(n, 390, y, 85, 70)}<rect class="ring" x="387" y="${y - 3}" width="91" height="76" rx="8"/></g>`;
    h += btn('page_up', 45, 'up', page > 0) + btn('page_down', 133, 'down', page < pages - 1) + btn('back', 230, 'back', 1);
    if (pages > 1) h += `<text x="470" y="28" font-size="15" fill="#7d98a5" text-anchor="end" font-family="JetBrains Mono,monospace">${page + 1}/${pages}</text>`;
  } else if (s.type === 'info') {
    h += title(tx(s.title)) + img(s.icon, 20, 50, 95, 95);
    s.lines.forEach((l, k) => h += `<text x="135" y="${78 + k * 30}" font-size="15" fill="#D8F6FF" font-family="JetBrains Mono,monospace">${esc(l)}</text>`);
    h += slot({icon: 'back', label: {es: 'Volver', en: 'Back'}, to: '__back'}, 7);
  }
  scr.innerHTML = h;
}
