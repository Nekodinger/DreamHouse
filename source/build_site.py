import json, re
d=open('/home/claude/data.json').read()
rab=json.load(open('/home/claude/rab.json'))
imp='<script type="importmap">\n{"imports":{"three":"./vendor/three.module.min.js","three/addons/controls/OrbitControls.js":"./vendor/OrbitControls.js","three/addons/objects/Water.js":"./vendor/Water.js","three/addons/environments/RoomEnvironment.js":"./vendor/RoomEnvironment.js","three/addons/geometries/RoundedBoxGeometry.js":"./vendor/RoundedBoxGeometry.js"}}\n</script>'
t=open('/home/claude/3d_template.html').read()
t=re.sub(r'<script type="importmap">.*?</script>', imp, t, flags=re.S)
open('/home/claude/dh/3d.html','w').write(t.replace('/*DATA*/',d))
tl=re.sub(r'<script type="importmap">.*?</script>', imp, open('/home/claude/timelapse_template.html').read(), flags=re.S).replace('/*DATA*/',d).replace('/*RAB*/',json.dumps(rab,ensure_ascii=False))
tot=sum(s['total'] for s in rab['stages'])
tl=tl.replace('TOTALTXT','Rp '+f"{tot/1e6:,.1f}".replace(',','X').replace('.',',').replace('X','.')+' jt')
open('/home/claude/dh/timelapse.html','w').write(tl)
json.dump(rab,open('/home/claude/dh/data/rab.json','w'),ensure_ascii=False,indent=1)
print('ok')
