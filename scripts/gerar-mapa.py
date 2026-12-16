from pathlib import Path
from collections import Counter
import json, zipfile, numpy as np, pandas as pd, shapely as sh
from shapely.geometry import shape
import pyogrio
from pyogrio.raw import read
from pyproj import Transformer, CRS
root=Path('fontes')
layer=(root/'AREA_DO_IMOVEL_SICAR.zip').resolve()
with zipfile.ZipFile(layer) as z:
    f=next(n for n in z.namelist() if n.lower().endswith('.shp'))
    assert z.testzip() is None
path='/vsizip/'+str(layer)+'/'+f
info=pyogrio.read_info(path)
tx=Transformer.from_crs(4326,info['crs'],always_xy=True)
a,b=tx.transform(-52.95,-4.6);c,d=tx.transform(-47.8,.3)
_,_,wkb,_=read(path,columns=[],bbox=(a,b,c,d))
geom=sh.from_wkb(wkb)
geom=geom[~sh.is_missing(geom)&~sh.is_empty(geom)]
if CRS(info['crs']).to_epsg()!=4326:
    t=Transformer.from_crs(info['crs'],4326,always_xy=True)
    geom=sh.transform(geom,t.transform,interleaved=False)
geom=sh.make_valid(geom)
ids={int(p.stem) for p in (root/'limites').glob('*.json')}
assert len(ids)==17
cs=[]
for f in sorted(Path('../work-fire/csv').glob('*20261[01].csv')):
 for d in pd.read_csv(f,usecols=['id','lat','lon','satelite','data_hora_gmt','municipio','municipio_id'],chunksize=200000):
  cs.append(d[d.satelite.eq('AQUA_M-T') & d.municipio_id.isin(ids)].copy())
q=pd.concat(cs).drop_duplicates('id').reset_index(drop=True)
assert len(q)==4133
pts=sh.points(q.lon,q.lat); tree=sh.STRtree(pts); q['car']=False
hits=tree.query(geom,predicate='intersects')
q.loc[np.unique(hits[1]),'car']=True
q['mes']=q.data_hora_gmt.str.slice(5,7)
print('geom',len(geom),'all',len(q),'hit',q.car.sum(),q.groupby('mes').car.agg(['size','sum']),flush=True)
def get_rings(g):
    if g.geom_type=='Polygon':
        yield list(g.exterior.coords)
    elif hasattr(g,'geoms'):
        for h in g.geoms: yield from get_rings(h)
geo={}
for f in (root/'limites').glob('*.json'):
    d=json.loads(f.read_text())
    fs=d['features'] if d.get('type')=='FeatureCollection' else [d] if d.get('type')=='Feature' else [{'geometry':d}]
    geo[f.stem]=[[[round(x,4),round(y,4)] for x,y in ring] for a in fs for ring in get_rings(sh.simplify(shape(a['geometry']),.013,preserve_topology=True))]
q['gx']=np.floor(q.lon*13)/13+1/26;q['gy']=np.floor(q.lat*13)/13+1/26
cells=[[round(x,4),round(y,4),len(r),int(r.car.sum())] for (x,y),r in q.groupby(['gx','gy'])]
table=[[name,int((r.mes=='10').sum()),int((r.mes=='11').sum()),int(r.car.sum())] for name,r in q.groupby('municipio')]
o=dict(shapes=geo,cells=cells,n=len(q),hit=int(q.car.sum()),geoms=len(geom),byCity=table)
Path('build/marajo-car-resultado.js').write_text('window.MARAJO_CAR ='+json.dumps(o,ensure_ascii=False,separators=(',',':'))+';')
