import json
from collections import Counter
from pathlib import Path

import UnityPy

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / 'juego/Hollow Knight_Data'
env = UnityPy.load(str(DATA / 'level128'))
objects = list(env.objects)
gos, transforms, by_go = {}, {}, {}
errors = []
for o in objects:
    if o.type.name == 'GameObject':
        gos[o.path_id] = o.parse_as_dict()
    elif o.type.name == 'Transform':
        t = o.parse_as_dict()
        transforms[o.path_id] = t
        by_go[t['m_GameObject']['m_PathID']] = o.path_id

def rotate(q, v):
    x, y, z = v
    qx, qy, qz, qw = (q[k] for k in ['x','y','z','w'])
    tx, ty, tz = 2*(qy*z-qz*y), 2*(qz*x-qx*z), 2*(qx*y-qy*x)
    return (x+qw*tx+qy*tz-qz*ty, y+qw*ty+qz*tx-qx*tz, z+qw*tz+qx*ty-qy*tx)

def world(tid, point=(0,0,0)):
    t = transforms[tid]
    scaled = tuple(point[i]*t['m_LocalScale'][a] for i,a in enumerate('xyz'))
    r = rotate(t['m_LocalRotation'], scaled)
    p = tuple(r[i]+t['m_LocalPosition'][a] for i,a in enumerate('xyz'))
    parent = t['m_Father']['m_PathID']
    return world(parent,p) if parent in transforms else p

def active(tid):
    t = transforms[tid]
    own = bool(gos[t['m_GameObject']['m_PathID']]['m_IsActive'])
    parent = t['m_Father']['m_PathID']
    return own and (active(parent) if parent in transforms else True)

def hierarchy(tid):
    t = transforms[tid]
    name = gos[t['m_GameObject']['m_PathID']]['m_Name']
    parent = t['m_Father']['m_PathID']
    return hierarchy(parent) + '/' + name if parent in transforms else name

renderers, selected = [], []
for o in objects:
    if o.type.name not in ['SpriteRenderer','MeshRenderer','ParticleSystemRenderer']:
        continue
    d = o.parse_as_dict()
    gid = d['m_GameObject']['m_PathID']
    go = gos[gid]
    tid = by_go[gid]
    row = {'path_id': o.path_id, 'game_object_id':gid, 'name':go['m_Name'],
           'type':o.type.name, 'world':world(tid), 'hierarchy':hierarchy(tid),
           'active_in_hierarchy':active(tid), 'renderer_enabled':d['m_Enabled'],
           'sorting_order':d.get('m_SortingOrder'),'sorting_layer':d.get('m_SortingLayerID')}
    renderers.append(row)
    if any(s in row['hierarchy'].lower() for s in ['light_beam','fog','blurplane','water_top','water_fog']):
        row = dict(row)
        row['color'] = d.get('m_Color')
        row['materials'] = []
        parsed = o.parse_as_object()
        for ptr in parsed.m_Materials:
            try:
                mo = ptr.deref()
                mat = mo.parse_as_dict()
                md = {'file':mo.assets_file.name, 'path_id':mo.path_id, 'name':mat.get('m_Name'),
                      'properties':mat.get('m_SavedProperties'), 'render_queue':mat.get('m_CustomRenderQueue')}
                shader = mo.parse_as_object().m_Shader.deref().parse_as_dict()
                md['shader'] = shader.get('m_Name') or shader.get('m_ParsedForm',{}).get('m_Name')
                row['materials'].append(md)
            except Exception as exc:
                errors.append({'object':o.path_id,'error':str(exc)})
        selected.append(row)

sprites = [x for x in renderers if x['type']=='SpriteRenderer']
active_sprites = [x for x in sprites if x['active_in_hierarchy'] and x['renderer_enabled']]
zs = [x['world'][2] for x in active_sprites]
bands = Counter('foreground_z_lt_-1' if z < -1 else 'play_z_minus1_to1' if z <=1
                else 'mid_z_1_to10' if z <=10 else 'deep_z_gt10' for z in zs)
summary = {'scene':'Fungus1_01','file':'level128','game_objects':len(gos),
           'object_types':dict(Counter(o.type.name for o in objects)),
           'sprite_renderers':len(sprites),'active_enabled_sprite_renderers':len(active_sprites),
           'world_z_range':[min(zs),max(zs)], 'depth_bands':dict(bands),
           'active_z_histogram':dict(Counter(str(round(z,1)) for z in zs)),
           'selected':selected,'renderers':renderers,'errors':errors}
(BASE/'analisis/greenpath-profundidad-materiales.json').write_text(json.dumps(summary,indent=2,default=str),encoding='utf-8')
print('SUMMARY',json.dumps({k:v for k,v in summary.items() if k not in ['selected','renderers','errors','active_z_histogram']}))
print('SAMPLES',json.dumps([{'name':r['name'],'z':r['world'][2],'color':r['color'],
                            'materials':[(m['name'],m.get('shader')) for m in r['materials']]}
                           for r in selected[:16]]))
print('ERRORS',errors[:3],len(errors))

env = UnityPy.load(str(DATA/'resources.assets'))
cameras=[]
for o in list(env.objects):
    if o.type.name=='Camera':
        d=o.parse_as_dict()
        cameras.append({'file':'resources.assets','path_id':o.path_id,'data':d})
(BASE/'analisis/camaras-prefabs.json').write_text(json.dumps(cameras,indent=2),encoding='utf-8')
for c in cameras:
    d=c['data']
    name=env.objects # camera owner is resolved from the serialized pointer below
    print('CAMERA',c['path_id'],{k:v for k,v in d.items() if 'orth' in k.lower() or 'field of view' in k.lower() or k in ['m_GameObject','near clip plane','far clip plane','m_Enabled']})
