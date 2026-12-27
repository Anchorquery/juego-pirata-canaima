import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT/'referencias-locales/hollow-knight/analisis'
depth = json.loads((BASE/'greenpath-profundidad-materiales.json').read_text())
clips = json.loads((BASE/'clips-seleccionados.json').read_text())

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':'#e7e8ef',
                     'axes.labelcolor':'#d1d5e0','xtick.color':'#aeb8ca','ytick.color':'#e7e8ef',
                     'axes.facecolor':'#161e30','figure.facecolor':'#0d1422',
                     'axes.edgecolor':'#34415b','savefig.facecolor':'#0d1422'})
fig = plt.figure(figsize=(14,8),layout='constrained')
gs = fig.add_gridspec(2,2,height_ratios=[1,1.2])
ax = fig.add_subplot(gs[0,0])
labels=['Primer plano\nZ < -1','Zona próxima\n-1 ≤ Z ≤ 1','Plano medio\n1 < Z ≤ 10','Fondo lejano\nZ > 10']
keys=['foreground_z_lt_-1','play_z_minus1_to1','mid_z_1_to10','deep_z_gt10']
values=[depth['depth_bands'].get(k,0) for k in keys]
bars=ax.barh(labels,values,color=['#8d81c9','#66cfb3','#6b9ece','#a9b9d4'],height=.6)
ax.invert_yaxis();ax.bar_label(bars,padding=6,color='#f2f3f8');ax.set_xlim(0,1080)
ax.set_title('Greenpath: piezas a distintas profundidades',loc='left',fontweight='bold',pad=15)
ax.set_xlabel('SpriteRenderer activos y habilitados en la escena guardada')
ax.spines[['top','right']].set_visible(False)

ax = fig.add_subplot(gs[0,1])
names=['Reposo','Carrera · intro + bucle','Corte lateral']
hk=[9,13,5];can=[1,4,2]
y=[0,1,2]
ax.barh([v-.17 for v in y],hk,height=.29,color='#66cfb3',label='Hollow Knight · clips medidos')
ax.barh([v+.17 for v in y],can,height=.29,color='#a58cda',label='Canaima · demo actual')
ax.set_yticks(y,names);ax.invert_yaxis();ax.set_xlim(0,15)
for i,(h,c) in enumerate(zip(hk,can)):
    ax.text(h+.2,i-.17,str(h),va='center');ax.text(c+.2,i+.17,str(c),va='center')
ax.set_xlabel('Dibujos / referencias de sprite distintos')
ax.set_title('La diferencia también está en las poses',loc='left',fontweight='bold',pad=15)
leg=ax.legend(loc='lower right',frameon=False,fontsize=9)
ax.spines[['top','right']].set_visible(False)

ax = fig.add_subplot(gs[1,:])
rows=[('Knight · Slash',clips['knight']['clips'], 'Slash'),
      ('Knight · Dash',clips['knight']['clips'], 'Dash'),
      ('Moss Walker · Walk',clips['enemy']['clips'], 'Walk')]
palette=['#6ccfb5','#86acdf','#ab9adc','#d5b88a','#79bfb8','#9caed1','#ccb4d9']
for y,(label,library,name) in enumerate(rows):
    clip=next(c for c in library if c['name']==name)
    start=0
    for i,hold in enumerate(clip['hold_runs']):
        width=1000*hold/clip['fps']
        ax.barh(y,width,left=start,height=.5,color=palette[i%len(palette)],edgecolor='#0d1422',linewidth=2)
        if width>=60:ax.text(start+width/2,y,str(hold)+(' cuadro' if hold==1 else ' cuadros'),ha='center',va='center',fontsize=9,color='#101726')
        start+=width
    ax.text(start+10,y,f"{clip['frames']} cuadros · {clip['unique_sprites']} dibujos · {clip['fps']:g} fps",va='center',fontsize=10)
ax.set_yticks(range(3),[r[0] for r in rows]);ax.invert_yaxis();ax.set_xlim(0,1020)
ax.set_xlabel('Milisegundos nominales del clip · cada bloque conserva una referencia de sprite')
ax.set_title('El ritmo incluye cuadros repetidos',loc='left',fontweight='bold',pad=14)
ax.spines[['top','right']].set_visible(False)
fig.suptitle('Lo que revelan los archivos de Hollow Knight',fontsize=21,fontweight='bold',x=.05,ha='left')
fig.supxlabel('Copia 1.5.12459 · Fungus1_01 / level128 · análisis estático, sin medir ejecución.\n'
              'Los rangos Z son agrupaciones analíticas; no equivalen a objetos visibles ni a draw calls.\n'
              'Los estados pueden interrumpir los clips. El andar de Moss Walker solo usa 3 dibujos distintos.',
              fontsize=10,color='#aeb8ca',ha='left',x=.05)
out=BASE/'graficos/analisis-hollow-knight.png'
out.parent.mkdir(exist_ok=True)
fig.savefig(out,dpi=150)
fig.savefig(BASE/'graficos/analisis-hollow-knight.svg')
print(out)
