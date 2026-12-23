# Ventas y rentabilidad | Power BI y DAX

[**Descargar el informe con los datos cargados (.pbix)**](https://github.com/julianarosteguichar-cell/ventas-powerbi/raw/refs/heads/main/Ventas.pbix) · [Consultar el DAX](medidas.dax)

**¿Conviene ampliar las promociones del canal que más crece?** En este caso de retail simulado, Marketplace superó la meta de ventas en 2025, pero generó menos contribución que en 2024.

![Resumen gráfico de los resultados simulados](ventas-rentabilidad.png)

La imagen resume los datos de 2025 para su difusión. El informe editable está en [Ventas.pbip](Ventas.pbip) y tiene dos páginas con filtros independientes.

## Cómo abrir y explorar

Para explorar el informe directamente, descargá **Ventas.pbix** y abrilo en Power BI Desktop. Las dos páginas arrancan en 2025. Para trabajar con los archivos fuente del proyecto, seguí estos pasos.

1. Descargá el repositorio completo y descomprimilo conservando las carpetas. Abrí **Ventas.pbip** en Power BI Desktop para Windows con soporte para proyectos PBIP e informes PBIR. Si tu versión lo requiere, habilitá estas características en Opciones y reiniciá Desktop.
2. Usá **Inicio → Actualizar** para importar las cinco tablas de Power Query. Se generan en memoria desde valores incorporados al proyecto. No se necesitan Python, credenciales ni rutas locales para usar el informe.
3. En **Ventas y objetivos**, filtrá 2025. Buscá el canal con mayor crecimiento interanual y compará su brecha frente a la meta. Al abrir el informe sin filtros se incluyen los dos años.
4. En **Rentabilidad comercial**, elegí 2025 y Marketplace. Alterná entre 2024 y 2025 para comparar descuento ponderado, margen y contribución. Explorá las categorías y las cinco regiones.
5. Para compartir un único archivo desde Desktop, guardá una copia como PBIX después de actualizar y verificar el informe.

## Resultados de control en USD

| Período | Ventas netas | Objetivo | Contribución | Margen | Unidades |
|---|---:|---:|---:|---:|---:|
| 2024 | 7.348.200 | 7.171.757 | 1.388.461 | 18,90 % | 44.861 |
| 2025 | 8.523.588 | 8.392.462 | 1.485.345 | 17,43 % | 52.895 |

En Marketplace, las ventas subieron de USD 1.788.985 a USD 2.333.601. La contribución bajó de USD 210.380 a USD 161.340. El simulador incorpora descuentos mayores en ese canal en 2025 y una comisión del 12,7 % sobre ventas netas en ambos años. Antes de extender una promoción, evaluaría el volumen adicional necesario para conservar la contribución por categoría. El caso no mide causalidad ni representa una compañía real.

## Modelo estrella y medidas

Una fila de Ventas representa un mes, una categoría, una región y un canal. Hay 24 × 5 × 5 × 3 = 1.800 combinaciones. Periodo, Producto, Region y Canal filtran Ventas mediante relaciones de uno a muchos. Los objetivos se generan al mismo nivel de detalle que las ventas.

- Ventas netas = ventas brutas menos descuentos.
- Contribución = ventas netas menos costo directo y comisión. Se excluyen impuestos, costos fijos y devoluciones.
- Margen y cumplimiento se calculan dividiendo sumas, para evitar promediar porcentajes con pesos distintos.
- La comparación interanual usa las claves mensuales desplazadas un año. Cuando se seleccionan ambos años o no existe período anterior, la variación queda vacía.
- [21 medidas y consulta de control DAX](medidas.dax) · [Datos sintéticos en CSV](datos) · [Modelo semántico](Ventas.SemanticModel/model.bim)

## Reproducción técnica

Con Python 3.11 o superior, desde la raíz del proyecto, ejecutar `python verify.py` para comparar los CSV con las tablas incorporadas, verificar claves y referencias de los visuales y recalcular los totales con SQLite. Para regenerar los archivos fuente desde la semilla 305, ejecutar `python report.py` en una copia limpia. Este comando vuelve a escribir el modelo, datos e informe y no conserva ajustes manuales en los archivos generados.

Los CSV son copias para inspección. Para cambiar los datos hay que modificar el generador y regenerar. La imagen es una pieza estática.

## Validación en Power BI Desktop

Se actualizaron las cinco tablas y se probaron ambas páginas con filtros por año y canal. Se ejecutó la consulta de medidas.dax y se compararon las 21 medidas del modelo con cálculos independientes sobre los CSV mediante Pandas. Los 37.989 resultados coincidieron, incluidos los valores en blanco cuando falta el año anterior. Se comprobaron el total general, dos años, seis combinaciones anuales por canal y 1.800 combinaciones mensuales por categoría, zona y canal.
