"""Regenerar con Python 3.11+. Solo biblioteca estándar."""
from pathlib import Path
import json,random,csv,hashlib
from itertools import product
ROOT=Path(__file__).resolve().parent
R=ROOT/'Ventas.Report'
S=ROOT/'Ventas.SemanticModel'
D=R/'definition'
base='https://developer.microsoft.com/json-schemas/fabric/item/'
def write(file,obj,schema=None):
    file.parent.mkdir(exist_ok=True,parents=True)
    if schema: obj={'$schema':base+schema+'/schema.json',**obj}
    file.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
write(ROOT/'Ventas.pbip',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[dict(report=dict(path=R.name))],'settings':dict(enableAutoRecovery=True)})
write(R/'definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../'+S.name))),'report/definitionProperties/2.0.0')
write(S/'definition.pbism',dict(version='1.0',settings={}), 'semanticModel/definitionProperties/1.0.0')
months=['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic']
cats=['Audio','Computación','Hogar','Telefonía','Accesorios']
zones=['AMBA','Centro','Cuyo','Norte','Patagonia']
channels=['Tienda','Web','Marketplace']
data={'Periodo':(['MesId','Año','Mes','Orden','Periodo'],[[y*100+m,y,months[m-1],m,f'{y}-{m:02}'] for y,m in product([2024,2025],range(1,13))])}
for k,labels in [('Producto',cats),('Region',zones),('Canal',channels)]:
    data[k]=([k+'Id',{'Producto':'Categoría','Region':'Zona','Canal':'Canal'}[k]],[[i+1,v] for i,v in enumerate(labels)])
rng=random.Random(305)
rows=[]
for (date,y,month,m,_),i,j,k in product(data['Periodo'][1],range(5),range(5),range(3)):
    volume=[55,24,37,47,118][i]*[1.8,1.1,.69,.82,.54][j]*[1,.88,.6][k]*[.81,.78,.94,.98,1.05,.9,1.12,.99,1,1.13,1.49,1.67][m-1]
    price=[95,575,220,385,26][i]
    target=round(volume*price*(1.10 if y==2025 else .94))
    qty=round(volume*rng.uniform(.78,1.23)*([1.04,1.23,1.43][k] if y==2025 else 1))
    gross=price*qty
    discount=round(gross*(rng.uniform(.015,.06)+(.052 if m in (11,12) else 0)+(.06 if y==2025 and k==2 else 0)))
    cost=round(gross*([.62,.78,.67,.76,.43][i]+rng.uniform(-.02,.02)))
    fee=round((gross-discount)*[.025,.046,.127][k])
    rows.append([date,i+1,j+1,k+1,qty,gross,discount,cost,fee,target])
data['Ventas']=(['MesId','ProductoId','RegionId','CanalId','Cantidad','Bruto','Rebaja','Costo','Comision','Meta'],rows)
measures=[]
def measure(n,e,fmt='#,0'):
    measures.append(dict(name=n,expression=e,formatString=fmt,displayFolder='Indicadores'))
pct='0.0%;-0.0%;0.0%'
for n,f in [('Ventas brutas','Bruto'),('Descuentos','Rebaja'),('Costos directos','Costo'),('Comisiones','Comision'),('Objetivo','Meta'),('Unidades','Cantidad')]:
    measure(n,'SUM(Ventas['+f+'])')
measure('Ventas netas','[Ventas brutas] - [Descuentos]')
measure('Contribución','[Ventas netas] - [Costos directos] - [Comisiones]')
measure('Margen %','DIVIDE([Contribución], [Ventas netas])',pct)
measure('Descuento %','DIVIDE([Descuentos], [Ventas brutas])',pct)
measure('Cumplimiento %','DIVIDE([Ventas netas], [Objetivo])',pct)
measure('Brecha','[Ventas netas] - [Objetivo]')
measure('Precio medio','DIVIDE([Ventas netas], [Unidades])','#,0.00')
for n in ['Ventas netas','Contribución','Margen %']:
    measure(n+' año anterior',f"""VAR Previos = SELECTCOLUMNS(VALUES('Periodo'[MesId]), "Clave", 'Periodo'[MesId] - 100)
RETURN IF(HASONEVALUE('Periodo'[Año]), CALCULATE([{n}], REMOVEFILTERS('Periodo'), TREATAS(Previos, 'Periodo'[MesId])))""",pct if '%' in n else '#,0')
measure('Variación ventas %','DIVIDE([Ventas netas] - [Ventas netas año anterior], [Ventas netas año anterior])',pct)
measure('Variación margen pp','IF(NOT ISBLANK([Margen % año anterior]), 100 * ([Margen %] - [Margen % año anterior]))','0.00')
for n in ['Ventas netas','Contribución','Objetivo']:
    measure(n+' M',f'DIVIDE([{n}], 1000000)','0.00')
(ROOT/'medidas.dax').write_text('DEFINE\n'+'\n\n'.join("MEASURE 'Ventas'["+m['name']+"] = "+m['expression'] for m in measures)+"""

EVALUATE
SUMMARIZECOLUMNS(
    'Periodo'[Año],
    'Canal'[Canal],
    "Neto", [Ventas netas],
    "Aporte", [Contribución],
    "Margen", [Margen %],
    "Crecimiento", [Variación ventas %],
    "Cambio margen pp", [Variación margen pp]
)
ORDER BY 'Periodo'[Año], 'Canal'[Canal]
""",encoding='utf8')
tables=[]
rels=[]
for t,(names,values) in data.items():
    (ROOT/'datos').mkdir(exist_ok=True)
    with (ROOT/'datos'/(t+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(names);w.writerows(values)
    cols=[];types=[]
    for name,v in zip(names,values[0]):
        num=isinstance(v,int)
        col=dict(name=name,dataType='int64' if num else 'string',sourceColumn=name,summarizeBy='none',isHidden=t=='Ventas' or name.endswith('Id') or name=='Orden')
        if name=='Mes':col['sortByColumn']='Orden'
        cols.append(col);types.append(name+(' = Int64.Type' if num else ' = text'))
    expr=['#table(type table ['+', '.join(types)+'], {']+[('  '+json.dumps(row,ensure_ascii=False).replace('[','{').replace(']','}')+(',' if idx<len(values)-1 else '')) for idx,row in enumerate(values)]+['})']
    table=dict(name=t,columns=cols,partitions=[dict(name=t,mode='import',source=dict(type='m',expression=expr))])
    if t=='Ventas':table['measures']=measures
    else:rels.append(dict(name='Ventas_'+t,fromTable='Ventas',fromColumn=names[0],toTable=t,toColumn=names[0],crossFilteringBehavior='oneDirection'))
    tables.append(table)
write(S/'model.bim',dict(name='Ventas',compatibilityLevel=1567,model=dict(culture='es-AR',sourceQueryCulture='es-AR',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables,relationships=rels)))
