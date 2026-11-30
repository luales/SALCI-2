# Presentación SALCI · Evaluación 4

## Archivos

| Archivo | Uso |
|---|---|
| `SALCI_Evaluacion4.pptx` | **Subir a Canva** o abrir en PowerPoint. 16 láminas 16:9. |
| `SALCI_Evaluacion4.pdf` | Vista previa rápida / respaldo si no hay PowerPoint. |
| `generar_presentacion.py` | Regenera el `.pptx` si cambias textos o capturas. |
| `assets/` | Diagramas de casos de uso, BPMN y MER usados en las láminas 5 y 6. |

## Cómo importarlo a Canva

1. Entra a Canva → **Crear un diseño** → **Importar**.
2. Sube `SALCI_Evaluacion4.pptx`.
3. Canva lo abre como presentación editable. Revisa que las fuentes se hayan
   mantenido; si no, selecciona todo y aplica **Montserrat** (títulos) y
   **Open Sans** o **Segoe UI** (cuerpo).
4. Reemplaza las capturas si hiciste una demo con otra base:
   - `docs/capturas/panel-admin.png`
   - `docs/capturas/productos.png`
   - `docs/capturas/pos.png`
5. Exporta desde Canva como **PDF estándar** para entregar.

## Guion de 10 minutos

| Min | Lámina | Quién | Idea que debe quedar |
|---:|---|---|---|
| 0:00 | 1 · Portada | Gerson | Somos un equipo, el sistema es funcional y reproducible. |
| 0:40 | 2 · Problema | Gerson | Stock disperso, ventas sin trazabilidad y alertas tardías. |
| 1:20 | 3 · Alcance | Gerson | 12 módulos, un solo flujo y una sola base. |
| 2:00 | 4 · Arquitectura | Gerson | Navegador → PHP → SQL Server, sin framework ni API aparte. |
| 2:45 | 5 · Diseño | Alek | Casos de uso y BPMN: el proceso antes del código. |
| 3:25 | 6 · MER | Alek | 12 tablas, 22 FK y 3FN. |
| 4:05 | 7 · Scripts | Hans | 01, 12, 13 y 14 son la columna vertebral de la rúbrica. |
| 4:55 | 8 · Consultas | Hans | Las 4 consultas de la pauta, con login validado en SQL. |
| 5:35 | 9 · CRUD 1 | Hans | Producto se borra con SP; la venta se anula, no se borra. |
| 6:15 | 10 · 1:N y N:N | Alek | Proveedor→lotes y ventas↔productos con VENTA_DETALLE. |
| 6:55 | 11 · POS | Juanmi | UPDLOCK + transacción + COMMIT + alerta posterior. |
| 7:40 | 12 · Seguridad | Gerson | SHA-256 con sal, JWT 24 h, CSRF y roles. |
| 8:15 | 13 · RNF | Hans | 7/7 verificados con SQL y HTTP reales. |
| 8:55 | 14 · Demo | Juanmi | Login → Panel → Producto → POS → Reporte/CSV. |
| 9:50 | 15 · Gracias | Equipo | Mensaje final y paso a preguntas. |
| — | 16 · Anexo | Equipo | Solo si preguntan; no mostrar durante la exposición. |

## Notas del expositor

Cada lámina trae notas en el panel de **Notas** de PowerPoint/Canva. Úsalas como
recordatorio, no para leerlas textualmente.

## Si cambias datos o capturas

1. Reemplaza las imágenes en `docs/capturas/`.
2. Ejecuta:

   ```powershell
   python docs\presentacion\generar_presentacion.py
   ```

3. Vuelve a importar el `.pptx` a Canva.

## Recordatorio de entrega

La base de la presentación debe ser la misma de la Evaluación 3. Si quedaron
datos de prueba, antes de la demo final:

```powershell
sqlcmd -S .\SQLEXPRESS -E -C -b -f 65001 -i db\14_estado_inicial_limpio.sql
powershell -NoProfile -ExecutionPolicy Bypass -File verificar_rnf.ps1
```
