import sys, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import box, Point
import check_layout as C
from designs import DESIGNS
def poly(ax, g, **kw):
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        x, y = p.exterior.xy; ax.fill(x, y, **kw)
        for i in p.interiors: x, y = i.xy; ax.fill(x, y, color='white')
YL = None
if sys.argv[-1].startswith('y'): YL = tuple(map(int, sys.argv.pop()[1:].split(':')))
ids = sys.argv[1:] or list(DESIGNS)
fig, axs = plt.subplots(1, len(ids), figsize=(6 * len(ids), 7))
axs = [axs] if len(ids) == 1 else axs
for ax, k in zip(axs, ids):
    d = DESIGNS[k]; obs = C.obstacles(d, False)
    LW, LD = d['site']['lot']; lot = box(150, 150, LW - 150, LD - 150); free = lot.difference(C.obstacles(d).buffer(C.R, join_style=2))
    comps = list(getattr(free, 'geoms', [free])); main = min(comps, key=lambda g: g.distance(Point(8500, 300)))
    poly(ax, main, color='#bfe3bf'); [poly(ax, c, color='#f3b0a8') for c in comps if c is not main]
    poly(ax, obs, color='#333')
    for f in d['furn']:
        ax.add_patch(plt.Rectangle((f['x'], f['y']), f['w'], f['d'], fc='#8fb0d8' if f['k'] != 'shower' else 'none', ec='#1c3d6e', lw=.6))
        fx, fy = C.FV[f.get('face') or 's']; cx, cy = f['x'] + f['w'] / 2, f['y'] + f['d'] / 2
        ax.annotate('', (cx + fx * 250, cy + fy * 250), (cx, cy), arrowprops=dict(arrowstyle='->', lw=.6))
        ax.text(cx, cy, f['k'][:5], fontsize=4.5, ha='center')
    for _, tag, p in C.door_swings(d): poly(ax, p, color='#ffd24a', alpha=.55)
    ax.set_xlim(0, LW); ax.set_ylim(YL[0], YL[1]) if YL else ax.set_ylim(0, LD); ax.set_aspect('equal'); ax.set_title(k); ax.set_xticks(range(0, LW + 1, 1000)); ax.grid(lw=.3)
plt.tight_layout(); plt.savefig('/tmp/layout.png', dpi=110)
