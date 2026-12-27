"""Lectura local de metadatos de recursos, sin ejecutar el juego ni exportar arte."""
import gc
import json
from collections import Counter
from pathlib import Path

import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / 'juego' / 'Hollow Knight_Data'
OUT = BASE / 'analisis'
gen = TypeTreeGenerator('6000.0.61f1')
gen.load_local_game(str(BASE / 'juego'))
result = {'files': [], 'libraries': [], 'components': [], 'errors': []}
interesting = {'CameraController', 'CameraTarget', 'LightBlurredBackground',
               'SceneColorManager', 'HeroController', 'HeroAnimationController',
               'GameCameras', 'tk2dCamera', 'ForceCameraAspect'}

for filename in ['resources.assets', 'sharedassets0.assets']:
    print('READING', filename, flush=True)
    env = UnityPy.load(str(DATA / filename))
    env.typetree_generator = gen
    objects = list(env.objects)
    class_counts = Counter()
    libs_before = len(result['libraries'])
    for obj in objects:
        if obj.type.name != 'MonoBehaviour':
            continue
        try:
            head = obj.parse_monobehaviour_head()
            script = head.m_Script.deref_parse_as_object()
            cls = script.m_ClassName
            class_counts[cls] += 1
            if cls not in interesting and cls != 'tk2dSpriteAnimation':
                continue
            owner = ''
            if head.m_GameObject.m_PathID:
                owner = head.m_GameObject.deref_parse_as_object().m_Name
            d = obj.parse_as_dict()
            if cls == 'tk2dSpriteAnimation':
                clips = []
                for clip in d.get('clips', []):
                    frames = clip.get('frames', [])
                    fps = clip.get('fps', 0)
                    unique = {(f.get('spriteCollection', {}).get('m_FileID'),
                               f.get('spriteCollection', {}).get('m_PathID'),
                               f.get('spriteId')) for f in frames}
                    events = [{'frame': i, 'info': f.get('eventInfo'),
                               'int': f.get('eventInt'), 'float': f.get('eventFloat')}
                              for i, f in enumerate(frames) if f.get('triggerEvent')]
                    clips.append({'name': clip.get('name'), 'frames': len(frames),
                                  'unique_sprites': len(unique), 'fps': fps,
                                  'duration': len(frames) / fps if fps else None,
                                  'wrap_mode': clip.get('wrapMode'), 'events': events})
                result['libraries'].append({'file': filename, 'path_id': obj.path_id,
                                            'name': d.get('m_Name'), 'owner': owner,
                                            'clips': clips})
            else:
                result['components'].append({'file': filename, 'path_id': obj.path_id,
                                             'class': cls, 'owner': owner, 'data': d})
        except Exception as exc:
            result['errors'].append({'file': filename, 'path_id': obj.path_id,
                                     'error': str(exc)})
    result['files'].append({'file': filename, 'object_types': dict(Counter(o.type.name for o in objects)),
                            'classes': dict(class_counts)})
    print('RESULT', filename, 'libraries', len(result['libraries']) - libs_before,
          'errors', len(result['errors']), 'classes', class_counts.most_common(8), flush=True)
    del objects, env
    gc.collect()

(OUT / 'bibliotecas-animacion-y-camara.json').write_text(json.dumps(result, indent=2, default=str), encoding='utf-8')
print('LIBRARIES', [(x['file'], x['path_id'], x['name'], x['owner'], len(x['clips'])) for x in result['libraries']], flush=True)
print('COMPONENTS', [(x['class'], x['owner'], x['path_id']) for x in result['components']], flush=True)
