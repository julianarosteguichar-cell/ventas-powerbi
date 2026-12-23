"""Validación independiente de datos y referencias. No ejecuta DAX."""
import json,csv,sqlite3
from pathlib import Path
root=Path(__file__).resolve().parent
model=json.loads((root/'Ventas.SemanticModel/model.bim').read_bytes())['model']
db=sqlite3.connect(':memory:')
refs=set()
for t in model['tables']:
    name=t['name']
    with (root/'datos'/(name+'.csv')).open(encoding='utf-8-sig') as file:
        headers,*records=csv.reader(file)
    rows=[json.loads(x.strip().rstrip(',').replace('{','[').replace('}',']')) for x in t['partitions'][0]['source']['expression'][1:-1]]
    assert records==[list(map(str,r)) for r in rows]
    assert headers==[c['name'] for c in t['columns']]
    refs.update(name+'.'+x['name'] for x in t['columns']+t.get('measures',[]))
    db.execute(f'CREATE TABLE {name} ('+', '.join(headers)+')')
    db.executemany(f'INSERT INTO {name} VALUES ('+','.join('?'*len(headers))+')',rows)
for r in model['relationships']:
    k=r['fromColumn'];dim=r['toTable']
    assert db.execute(f'SELECT COUNT(*)=COUNT(DISTINCT {k}) FROM {dim}').fetchone()[0]
    assert db.execute(f'SELECT COUNT(*) FROM Ventas JOIN {dim} USING({k})').fetchone()[0]==1800
assert db.execute("SELECT COUNT(*) FROM (SELECT DISTINCT MesId,ProductoId,CanalId,RegionId FROM Ventas)").fetchone()[0]==1800
for f in root.glob('Ventas.Report/definition/pages/*/visuals/*/visual.json'):
    v=json.loads(f.read_bytes())['visual']
    for role in v.get('query',{}).get('queryState',{}).values():
        for p in role['projections']:assert p['queryRef'] in refs
def totals(where):
    return db.execute("SELECT SUM(Bruto-Rebaja), SUM(Bruto-Rebaja-Costo-Comision), SUM(Meta), SUM(Cantidad) FROM Ventas WHERE "+where).fetchone()
for y,expected in [(2024,(7348200,1388461,7171757,44861)),(2025,(8523588,1485345,8392462,52895))]:
    cond=f'MesId / 100 = {y}'
    assert totals(cond)==expected
    print(y,expected)
    assert totals(cond+' AND CanalId=3')[:2]=={2024:(1788985,210380),2025:(2333601,161340)}[y]
print('OK · 1800 filas, dimensiones, referencias y totales de control')
