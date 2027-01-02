import json, re, base64, os
imp='<script type="importmap">\n{"imports":{"three":"./vendor/three.module.min.js","three/addons/controls/OrbitControls.js":"./vendor/OrbitControls.js","three/addons/objects/Water.js":"./vendor/Water.js","three/addons/environments/RoomEnvironment.js":"./vendor/RoomEnvironment.js","three/addons/geometries/RoundedBoxGeometry.js":"./vendor/RoundedBoxGeometry.js","three/addons/loaders/RGBELoader.js":"./vendor/RGBELoader.js"}}\n</script>'
t=open('/home/claude/3d_template.html').read()
t=re.sub(r'<script type="importmap">.*?</script>', imp, t, flags=re.S)
open('/home/claude/dh/3d.html','w').write(t.replace('/*DATA*/','null'))
tl=re.sub(r'<script type="importmap">.*?</script>', imp, open('/home/claude/timelapse_template.html').read(), flags=re.S)
tl=tl.replace('/*DATA*/','null').replace('/*RAB*/','null').replace('TOTALTXT','–')
open('/home/claude/dh/timelapse.html','w').write(tl)
# offline single-file 3D per desain
V='/home/claude/dh/vendor/'
mods={"three":"three.module.min.js","three/addons/controls/OrbitControls.js":"OrbitControls.js","three/addons/objects/Water.js":"Water.js",
      "three/addons/environments/RoomEnvironment.js":"RoomEnvironment.js","three/addons/geometries/RoundedBoxGeometry.js":"RoundedBoxGeometry.js","three/addons/loaders/RGBELoader.js":"RGBELoader.js"}
b64={k:'data:text/javascript;base64,'+base64.b64encode(open(V+f,'rb').read()).decode() for k,f in mods.items()}
imp2='<script type="importmap">\n'+json.dumps({"imports":b64})+'\n</script>'
os.makedirs('/home/claude/dh/downloads',exist_ok=True)
for d in [x['id'] for x in json.load(open('/home/claude/dh/data/designs.json'))['designs']]:
    data=open(f'/home/claude/dh/data/house_{d}.json').read()
    o=re.sub(r'<script type="importmap">.*?</script>', lambda m: imp2, t, flags=re.S).replace('/*DATA*/',data)
    open(f'/home/claude/dh/downloads/DreamHouse-3D-{d}-offline.html','w').write(o)
print('ok')
