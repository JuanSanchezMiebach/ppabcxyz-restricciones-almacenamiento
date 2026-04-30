# PPABCXYZ v7 - Restricciones de almacenamiento por SKU, site y mes

Herramienta Streamlit para estimar pallet positions requeridas y detectar restricciones de almacenamiento usando un criterio dinámico de ocupación.

## Criterio técnico aplicado

La restricción de almacenamiento no se calcula como inventario + entradas + forecast, porque el forecast representa salidas. Tampoco basta solo con inventario + entradas - forecast si se quiere ver capacidad, porque ese cálculo muestra inventario final y puede ocultar picos dentro del mes.

La herramienta usa:

`Pico_Capacidad_Mes_PP = max(Inventario inicial PP, Stock después de entradas PP, Inventario final PP)`

La restricción por SKU ocurre cuando:

`Pico_Capacidad_Mes_PP > PP_Asignadas_Aplicadas`

Todo valor de PP se redondea hacia arriba.

## Excel de entrada

El archivo debe tener 5 hojas:

1. `01_Parametros`: sites, capacidades PP, matriz ABCXYZ y parámetros.
2. `02_SKUs`: SKU, descripción, site principal, ABCXYZ, cajas por pallet y PP manual opcional.
3. `03_Historico`: histórico de ventas o salidas en cajas.
4. `04_Forecast`: forecast mensual en cajas.
5. `05_Inv_Entradas`: inventario inicial y entradas planeadas/manuales por mes en cajas.

## Cómo ejecutar

```powershell
cd "C:\Users\Juan Carlos Sanchez\Downloads\PPABCXYZ_v7"
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\run_local.ps1
```

El script copia la herramienta a `C:\PPABCXYZ_v7` para evitar errores de ruta larga en Windows.

## Si falla el entorno

```powershell
cd "C:\Users\Juan Carlos Sanchez\Downloads\PPABCXYZ_v7"
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\reparar_entorno.ps1
```
