"""Regenerar el diseño PBIR y los datos del modelo."""
from build import *
def meta(path,kind,obj,version='2.0.0'):
    write(D/path,obj,'report/definition/'+kind+'/'+version)
meta('version.json','versionMetadata',dict(version='2.0.0'),'1.0.0')
resources=dict(name='SharedResources',type='SharedResources',items=[dict(name='CY24SU06',path='BaseThemes/CY24SU06.json',type='BaseTheme')])
meta('report.json','report',dict(themeCollection=dict(baseTheme=dict(name='CY24SU06',reportVersionAtImport='5.55',type='SharedResources')),resourcePackages=[resources]))
ids=['a410b310abc206000001','a410b310abc206000002']
meta('pages/pages.json','pagesMetadata',dict(pageOrder=ids,activePageName=ids[0]),'1.0.0')
navy='#112D45';teal='#007F77';orange='#C45728';white='#FFFFFF'
def lit(x):
    value=("'"+x.replace("'","''")+"'") if isinstance(x,str) else (str(x).lower() if type(x)==bool else str(x)+'D')
    return dict(expr=dict(Literal=dict(Value=value)))
def color(c):return dict(solid=dict(color=lit(c)))
def obj(**props):return [dict(properties=props)]
def proj(f):
    if '.' in f:t,n=f.split('.');kind='Column'
    else:t,n,kind='Ventas',f,'Measure'
    return dict(field={kind:dict(Expression=dict(SourceRef=dict(Entity=t)),Property=n)},queryRef=t+'.'+n,nativeQueryRef=n)
def add(kind,title,x,y,w,h,fields=None,accent=teal):
    name=hashlib.sha1((page+title).encode()).hexdigest()[:20]
    idx=len(placed)
    assert x+w<=1440 and y+h<=900 and all(x+w<=X or X+W<=x or y+h<=Y or Y+H<=y for X,Y,W,H in placed)
    placed.append((x,y,w,h))
    container=dict(background=obj(show=lit(True),color=color(white),transparency=lit(0)),border=obj(show=lit(True),color=color('#DFE7ED'),radius=lit(10)))
    vis=dict(visualType=kind,visualContainerObjects=container,drillFilterOtherVisuals=True,objects={})
    if kind=='textbox':
        container['background']=obj(show=lit(True),color=color(navy),transparency=lit(0))
        runs=[dict(value=txt,textStyle=dict(fontSize=sz,fontFamily='Segoe UI',color=c,fontWeight='bold')) for txt,sz,c in [(title,'21pt',white),('     /     DATOS FICTICIOS     ·     USD     ·     2024–2025','11pt','#88E0CF')]]
        vis['objects']['general']=obj(paragraphs=[dict(textRuns=runs)])
    else:
        container['title']=obj(show=lit(True),text=lit(title),fontSize=lit(12),bold=lit(True),fontColor=color(navy),alignment=lit('left'))
        vis['query']=dict(queryState={role:dict(projections=[proj(f) for f in fs]) for role,fs in fields.items()})
        if kind=='card':
            vis['objects'].update(labels=obj(color=color(accent),fontSize=lit(27),labelDisplayUnits=lit(1)),categoryLabels=obj(show=lit(False)))
        elif kind=='slicer':
            vis['objects'].update(data=obj(mode=lit('Dropdown')),header=obj(show=lit(False)))
        elif kind!='tableEx':
            vis['objects']['dataPoint']=obj(defaultColor=color(accent))
            if kind=='lineChart':
                vis['objects']['valueAxis']=obj(showAxisTitle=lit(False))
                if len(fields['Y'])>1:
                    vis['objects']['dataPoint']=[
                        dict(selector=dict(metadata='Ventas.'+m),properties=dict(fill=color(c)))
                        for m,c in zip(fields['Y'],[teal,orange])]
            if 'Category' in fields:
                order=fields['Category'][0] if kind=='lineChart' else fields['Y'][0]
                vis['query']['sortDefinition']=dict(sort=[dict(field=proj(order)['field'],direction='Ascending' if kind=='lineChart' else 'Descending')])
    meta(folder/'visuals'/name/'visual.json','visualContainer',dict(name=name,position=dict(x=x,y=y,width=w,height=h,z=idx*1000,tabOrder=idx*1000),visual=vis),'2.1.0')
for i,page in enumerate(ids):
    placed=[]
    folder=Path('pages')/page
    title=['Ventas y objetivos','Rentabilidad comercial'][i]
    meta(folder/'page.json','page',dict(name=page,displayName=title,displayOption='FitToPage',width=1440,height=900,objects=dict(background=obj(color=color('#EFF4F7'),transparency=lit(0)))))
    add('textbox',title,20,14,1400,60)
    for j,(title,f) in enumerate(zip(['Año','Canal','Región','Categoría'],['Periodo.Año','Canal.Canal','Region.Zona','Producto.Categoría'])):
        add('slicer',title,20+352*j,86,344,78,{'Values':[f]})
    cards=[('Ventas netas · M USD','Ventas netas M'),('Meta · M USD','Objetivo M'),('Cumplimiento','Cumplimiento %'),('Unidades vendidas','Unidades')] if not i else [('Contribución · M USD','Contribución M'),('Margen de contribución','Margen %'),('Descuento medio ponderado','Descuento %'),('Precio medio · USD','Precio medio')]
    for j,(title,f) in enumerate(cards):
        add('card',title,20+352*j,176,344,105,{'Values':[f]},[navy,teal,orange,navy][j])
    def chart(kind,title,x,y,w,h,cat,ms,c=teal):
        add(kind,title,x,y,w,h,{'Category':[cat],'Y':ms},c)
    if i==0:
        chart('lineChart','Ventas netas y meta por mes · M USD',20,294,875,285,'Periodo.Periodo',['Ventas netas M','Objetivo M'])
        chart('clusteredBarChart','Cumplimiento por región',907,294,513,285,'Region.Zona',['Cumplimiento %'])
        chart('clusteredBarChart','Ventas por categoría · M USD',20,591,540,290,'Producto.Categoría',['Ventas netas M'],navy)
        add('tableEx','Desempeño por canal · para variación interanual elegí 2025',572,591,848,290,{'Values':['Canal.Canal','Ventas netas','Objetivo','Brecha','Cumplimiento %','Variación ventas %']})
    else:
        chart('lineChart','Evolución del margen de contribución',20,294,875,285,'Periodo.Periodo',['Margen %'])
        chart('clusteredBarChart','Margen por canal',907,294,513,285,'Canal.Canal',['Margen %'],orange)
        chart('clusteredBarChart','Contribución por región · M USD',20,591,540,290,'Region.Zona',['Contribución M'])
        add('tableEx','Economía por categoría · USD',572,591,848,290,{'Values':['Producto.Categoría','Ventas netas','Costos directos','Comisiones','Contribución','Margen %']})
