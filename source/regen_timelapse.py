s=open('/home/claude/3d_template.html').read()
t=open('/home/claude/timelapse_template.html').read()
build=s[s.index('const DID'):s.index('// ---------- UI ----------')]
def ins_before(x, marker, code):
    assert marker in x, marker; return x.replace(marker, code+'\n'+marker, 1)
def ins_after(x, marker, code):
    assert marker in x, marker; return x.replace(marker, marker+'\n'+code, 1)
build=ins_before(build,"// taman\naddBox(house, TM[0]","tagSite();")
build=ins_before(build,"// ---------- walls ----------","tagAll(8);")
build=ins_before(build,"// ---------- fences ----------","tagWalls();")
build=ins_before(build,"// kisi kayu depan KT anak","tagAll(8);")
build=ins_before(build,"// ---------- furniture (detail","tagAll(5);")
build=ins_before(build,"// ---------- roof ----------","tagAll(9);")
build=ins_before(build,"// ---------- plafon & lampu","tagAll(4);")
a=t.index('const STAGED = [];'); e='  else { o.userData.stage = 3; o.userData.grow = true; if (m === MAT.plaster) o.userData.paint = true; } } }'
helpers=t[a:t.index(e)+len(e)]
build=ins_after(build,"scene.add(house, roofG, labels, neigh);",helpers)
a=t.index('const DID') if 'const DID' in t else t.index('const D = /*DATA*/;'); b=t.index('// ================= TIMELAPSE')
t=t[:a]+build+'\n'+t[b:]
if 'const EMBED' not in t.split('const D = /*DATA*/;')[0]:
    pass
open('/home/claude/timelapse_template.html','w').write(t)
print('timelapse regenerated')
