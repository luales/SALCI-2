# Guía rápida de entrega al docente — Evaluación 4

**Proyecto:** SALCI — Implementación, prototipo con interfaz gráfica y presentación oral.  
**Entrega:** desde el jueves 26 de noviembre. Usar la misma base de la Evaluación 3.  
**Equipo (4):** Gerson, Alek, Hans y Juanmi.  
**Resultados evaluados:** RA2 (SQL y manipulación de datos) y RA3 (reportes para distintas audiencias).

---

## 1. Qué le entregas al profesor

1. **Enlace al repositorio** (`main` actualizado): contiene código, scripts y documentación.
2. **Informe PDF en formato APA** con portada, 12 secciones, figuras numeradas y referencias.
3. **Demostración en vivo** del prototipo desde el estado inicial limpio: crear productos, lotes y ventas tú mismo.
4. **Defensa oral:** máximo **10 minutos** de exposición + **5 minutos** de preguntas.

> No entregar `app/config.local.php`, archivos `.bak` ni la base de datos copiada.  
> El repositorio ya los excluye en `.gitignore`.

---

## 2. Portada del informe (APA 7ª adaptada)

Completar estos datos (los que falten, ponerlos antes de exportar el PDF):

- Universidad (centro, mayúsculas y negrita).
- Facultad.
- Asignatura y código.
- **Título:** Implementación, prototipo con interfaz gráfica y presentación oral del proyecto SALCI.
- Integrantes (nombre completo y RUT, alineados a la izquierda):
  - Gerson — `[nombre completo]`, `[RUT]`
  - Alek — `[nombre completo]`, `[RUT]`
  - Hans — `[nombre completo]`, `[RUT]`
  - Juanmi — `[nombre completo]`, `[RUT]`
- Nombre del docente: `[docente]`.
- Fecha: `[día] de [mes] de 2026`.
- Número de página en la esquina superior derecha desde la portada.

**Formato:** Times New Roman 12, interlineado doble, márgenes 2,54 cm, sangría en la primera línea, texto justificado.

**Estructura del informe (12 secciones):** Resumen (150–250 palabras), Introducción, Análisis de la problemática, Actores y requerimientos, Casos de uso y especificaciones, BPMN, MER normalizado, Implementación de BD, Prototipo con capturas, Pruebas y respaldo, Conclusiones, Referencias.

---

## 3. Reparto de la exposición (10 min + 5 min de preguntas)

| Tiempo | Quien habla | Qué cubre | Criterio de la pauta que cubre |
|---|---|---|---|
| 0:00–0:45 | **Gerson** | Objetivo, contexto organizacional, problema y actores; RF/RNF principales. Abre `login.php` y entra con la cuenta admin. | Introducción; Análisis y requerimientos; comunicación |
| 0:45–1:45 | **Alek** | Casos de uso, especificaciones y BPMN. Muestra `docs/figuras/` y explica el flujo. | Diseño |
| 1:45–2:45 | **Alek** | MER de 12 tablas: tabla 1, relaciones 1:N, N:N y usuarios. Justifica 3FN y por qué el stock está en `inventario`, no en `productos`. | Modelo de datos; argumentación técnica |
| 2:45–3:45 | **Hans** | Scripts (`01_schema.sql`, `12`, `14`) y las 4 consultas de `03_queries.sql`: login, informe tabla 1, informe 1:N e informe N:N. | Implementación; argumentación técnica |
| 3:45–7:30 | **Gerson + Juanmi** | Demo en vivo desde cero: crear producto → crear proveedor y lote → vender en POS → ver/anular venta → descargar CSV desde Reportes. Gerson navega; Juanmi explica qué tabla/movimiento se genera. | Prototipo; CRUD de tabla 1, 1:N y N:N; reporting RA3 |
| 7:30–8:45 | **Hans** | Borrado físico del producto, anulación lógica de lotes/ventas, transacciones y RNF (FK/CHECK/índices, JWT, health). | Argumentación técnica; robustez |
| 8:45–9:30 | **Juanmi** | Pruebas locales, respaldo (`04_backup.sql` + `RESTORE VERIFYONLY`) y factibilidad con XAMPP + SQL Express. | Factibilidad; pruebas y respaldo |
| 9:30–10:00 | **Gerson** | Cierre: responsabilidad compartida, ética (sin datos reales ni secretos versionados) y estado limpio final. | Trabajo grupal y ética |

**Preguntas (5 min):** responde quien tenga el tema; si no, otro compañero complementa. Practicar responder: “¿por qué 3FN?”, “¿cómo se evita vender el último stock dos veces?”, “¿por qué el producto se borra pero la venta se anula?”, “¿cómo se respalda?”. Las respuestas están en `docs/defensa.md` §5 y `docs/auditoria-3FN.md` §8.

---

## 4. Qué tener abierto al momento de presentar

- `http://localhost/salci/login.php` con la base en estado limpio.
- `ENTREGA_RUBRICA.md` (índice rápido de evidencias).
- `db/01_schema.sql`, `db/03_queries.sql`, `db/13_crud_demostracion.sql`.
- `docs/defensa.md`, `docs/flujo-interno.md` y `docs/MER-corregido.md`.
- Presentación: `docs/presentacion/SALCI_Evaluacion4.pptx` (o el PDF).
- Terminal con `verificar_rnf.ps1` ya ejecutado (**7 correctos, 0 a revisar**).

**Estado inicial esperado:** 1 sucursal (Chillán), 1 usuario ADMIN, 0 productos, lotes, ventas, clientes, proveedores, movimientos y alertas. Los datos que se vean en pantalla se crean durante la demo.

---

## 5. Checklist antes de entrar

- [ ] `git push` realizado; `main` sin cambios pendientes.
- [ ] Cada compañero ejecutó `setup_local.ps1` en su copia (JWT propio).
- [ ] PDF APA exportado con los 4 nombres completos y RUT.
- [ ] Figuras de casos de uso, BPMN y MER numeradas con título y explicación.
- [ ] Capturas actualizadas o aclaración de que la demo se hará desde cero.
- [ ] `verificar_rnf.ps1` en verde y `db/13_crud_demostracion.sql` con `EXIT=0`.
- [ ] Si quedaron datos de prueba, recargar `db/14_estado_inicial_limpio.sql`.
- [ ] `app/config.local.php` y `*.bak` fuera de Git.
- [ ] Cronómetro practicado: la exposición no pasa de 10 minutos.
