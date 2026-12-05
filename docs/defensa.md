# Guion de presentación y defensa oral

Duración sugerida: 8–10 minutos de demostración + 5 minutos de preguntas.
Todo se ejecuta sobre XAMPP y cualquier SQL Server Express local. Por defecto
se usa `.\SQLEXPRESS` y la base `SALCI`; si tu equipo tiene otra instancia o
base, indícalo en `app/config.local.php` o con los parámetros de
`verificar_rnf.ps1`. Si necesitas volver a cero, ejecuta
`db/14_estado_inicial_limpio.sql` (ver sección 0 de `docs/como-ejecutar.md`).
La semilla `db/02_seed.sql` es solo para cargar datos de demostración.

---

## 1. Introducción (30 s)

> “SALCI es un sistema de inventario y logística para múltiples sucursales. El
> modelo quedó en 12 tablas, normalizado hasta 3FN, con SQL Server 2025 Express
> como SGBD y PHP 8 con PDO como capa de aplicación. La base no se sube a
> GitHub: cada integrante la recrea con `01_schema.sql`, `12_eliminar_producto.sql`
> y `14_estado_inicial_limpio.sql`.
> El prototipo cubre login JWT, panel por rol, POS, CRUD de las tres tablas
> exigidas, reportes y exportación CSV.”

---

## 2. Modelo de datos (1 min)

Mostrar `docs/MER-corregido.md` o `db/diagrama.dbml` y decir:

- **Tabla 1** (catálogo): `productos`.
- **Tabla 2 (1:N)**: `proveedores → lotes` y `sucursales → inventario`.
- **Tabla N:N**: `ventas ↔ productos` resuelta por `venta_detalle`.
- **Transacciones**: `transacciones` es el kardex; cada movimiento guarda
  `tipo`, `cantidad`, `stock_resultante`, `sucursal_id` y `grupo_id`.
- **Usuarios**: `usuarios` con `rol` y `sucursal_id`; ADMIN ve todas,
  OPERADOR solo la suya.
- `proveedores`, `compradores` y `ventas` son tablas independientes, como
  pide la observación del informe.
- El stock **no** está en `productos`: está en `inventario(producto_id,
  sucursal_id)` para cumplir 3FN y evitar repetir el catálogo por sede.

---

## 3. Recorrido de demostración (5–6 min)

| # | Acción en el navegador | Qué se debe señalar |
|---|---|---|
| 1 | `http://localhost/salci/login.php` → `gerson.admin.chillan` / `445583749` | Login real contra SQL Server con el único usuario inicial; credencial incorrecta muestra error y sin sesión redirige al login. |
| 2 | Panel principal | Muestra `DB_NAME()`, driver `sqlsrv`, versión, stock crítico y despachos pendientes (todo en 0 al empezar). Al lado, “Token RF05 (JWT HS256)” con su vigencia de 24 h. Captura `panel-admin.png`. |
| 3 | **Productos** → crear y editar el primero | CRUD de la tabla 1 desde cero. El alta crea `inventario` en 0 por sede; aquí se ve el catálogo vacío antes de crear. Captura `productos.png`. |
| 4 | **Proveedores** → crear proveedor; **Ingresos** → nuevo lote | CRUD 1:N: el lote queda asociado al proveedor y al producto creado en el paso 3; registra `INGRESO` y suma stock. Captura `ingresos.png`. |
| 5 | **Punto de venta** → agregar el producto → **Cobrar** | Se crea `ventas` + `venta_detalle` en una sola transacción, descuenta `inventario`, inserta movimiento y muestra el ticket. Captura `pos.png`. |
| 6 | **Ventas** → **Ver** ticket → **Anular** | CRUD de la tabla N:N: lectura del comprobante y baja que devuelve stock con `AJUSTE`. Captura `ventas.png`. |
| 7 | **Productos** → eliminar un producto de prueba | Borrado físico con confirmación; se limpia inventario, lotes, movimientos, ventas, despachos y alertas asociadas. Se vuelve a crear si se necesita para el resto del recorrido. |
| 8 | **Despachos** → crear → `EN_RUTA` → `COMPLETADO`, y **Transferencias** entre sedes | RF09/RF12 con estados, `fecha_entrega`, `DESPACHO_SALIDA` cuando no hay venta y un mismo `grupo_id` para salida/ingreso. En Reportes se ve la columna **Movimiento** con signo. Capturas `despachos.png`, `transferencias.png`. |
| 9 | **Usuarios** y **Sucursales** | RF06/RF07: alta de OPERADOR con sucursal, edición y baja lógica; bloqueo de última cuenta ADMIN y de sucursales con usuarios/stock/movimientos. Capturas `usuarios.png`, `sucursales.png`. |
| 10 | **Reportes** → filtrar por sucursal → descargar CSV | RF13/RF14: dashboard, stock en vivo, tablas 1/2/N:N y CSV con BOM UTF-8 con los datos recién creados. Captura `reportes.png`. |

---

## 4. Las 4 consultas SQL (1 min)

Abrir `db/03_queries.sql` y ejecutarlo con:

```bat
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\03_queries.sql
```

Si tu base no se llama `SALCI`, reemplaza el `USE SALCI;` por `USE <tu-base>;`
en una copia temporal del archivo antes de ejecutarlo.

| Pauta | Consulta | Qué demuestra |
|---|---|---|
| 1 | Validación de login | Compara `password_hash` contra `SHA-256(salt || password)` solo si `activo = 1`. |
| 2 | Informe tabla 1 | Catálogo de `productos` con estado y stock agregado por sede. |
| 3 | Informe tabla 2 (1:N) | `proveedores → lotes`, con cantidad y total por lote; segunda variante `sucursales → inventario`. |
| 4 | Informe de transacciones (N:N) | `ventas → venta_detalle → productos`, con líneas, subtotal, IVA y total. |

Las consultas de apoyo alimentan el dashboard, top 5, alertas RF02, kardex,
transferencias y los CSV.

---

## 5. Respuestas probables (3 min)

**¿Por qué 3FN y no una sola tabla con stock en `productos`?**
Porque el mismo producto existe en varias sucursales con stock distinto. Si el
stock estuviera en `productos`, se repetiría el nombre/precio por cada sede y
habría dependencias parciales. `inventario` separa la identidad del producto de
su existencia por sucursal.

**¿Cómo se evita que dos cajeros vendan el último artículo?**
`op_mover_stock()` actualiza `inventario` con `UPDLOCK, ROWLOCK`, valida
`stock >= cantidad` y escribe el movimiento dentro de la misma transacción.
Si no hay stock, se hace `ROLLBACK` y no se crea la venta.

**¿Qué pasa si falla el correo o el webhook de una alerta?**
La alerta ya quedó en `registro_alertas` y el stock ya se confirmó. RF02 se
envía **después del COMMIT** como mejor esfuerzo; un fallo externo se registra
en logs pero nunca revierte el inventario. Sin constantes configuradas no se
intenta envío.

**¿JWT o sesión PHP?**
Se emite un JWT HS256 firmado con `JWT_SECRET` que lleva `sub`, `rol`,
`suc` y `exp` a 24 h. Se guarda dentro de la sesión PHP (cookie HttpOnly y
SameSite=Lax) para no exponerlo a JavaScript; `auth_require()` valida firma y
vencimiento antes de cada página. Al vencer, cierra sesión y avisa en el login.

**¿Por qué un despacho con venta no vuelve a descontar stock?**
Porque la venta del POS ya lo descontó al cobrar. El despacho con folio solo
controla la entrega física y valida que la suma despachada no supere lo vendido.
El despacho sin folio es una salida independiente: al completarse descuenta stock
y registra `DESPACHO_SALIDA`. En el kardex la columna **Movimiento** muestra el
signo (`-` salida, `+` ingreso) para evitar ambigüedad.

**¿Por qué el producto se elimina pero las ventas no?**
La pauta pide un CRUD real de la tabla 1: crear, leer, actualizar y **borrar**.
Por eso el producto se elimina físicamente con
`sp_producto_eliminar` ([`db/12_eliminar_producto.sql`](../db/12_eliminar_producto.sql)),
que limpia en una transacción sus existencias, lotes, movimientos, ventas,
despachos y alertas para no dejar FK huérfanas. En cambio, lotes, ventas y
usuarios conservan su historial: usan `lotes.anulado = 1`,
`ventas.estado = 'ANULADA'` y `usuarios.activo = 0`, con reversa de stock
cuando corresponde.

**¿Cómo se generó el respaldo?**
`db/04_backup.sql` ejecuta `BACKUP DATABASE SALCI TO DISK = '...\SALCI.bak'`
y luego `RESTORE VERIFYONLY`. SQL Server Express no admite `COMPRESSION`.

---

## 5b. Requerimientos no funcionales (1 min)

Guion completo y comprobaciones en [`rnf.md`](rnf.md). Puntos clave para decir
en voz alta:

- **RNF01:** cada respuesta lleva `X-Response-Time-Ms`, calculado desde el
  primer `include`. El objetivo es < 500 ms en el 99%; lo que pase de 500 ms se
  registra en el log para medir el porcentaje real. En el panel se muestra el
  valor de esa petición.
- **RNF02:** el informe pide `PRAGMA foreign_keys=ON`, que es de SQLite; en SQL
  Server las FK son nativas. Verificamos `sys.foreign_keys` y `sys.check_constraints`
  con `db/10_verificacion_rnf.sql` y todas las escrituras multi-tabla pasan por
  `op_tx()`.
- **RNF03:** contraseña `SHA-256(salt || password)` con 16 bytes de sal,
  comparada con `hash_equals`, y JWT HS256 de 24 h cuya firma y algoritmo se
  validan en cada pantalla.
- **RNF04:** `GET /salci/health.php` es público, devuelve JSON con estado de PHP
  y de SQL Server y usa 503 si la base cae; es el soporte del objetivo 99,9%.
- **RNF05:** los índices B-Tree ya están en el schema (`uq_productos_sku`,
  `uq_usuarios_username`, `ix_inventario_sucursal`, ...). El script de verificación
  imprime la evidencia; no duplicamos índices innecesariamente.
- **RNF06:** los errores siempre muestran **Causa** y **Acción correctiva**
  (manejadores globales + avisos de los formularios), y la interfaz es
  responsive con modo oscuro slate-blue y conmutador persistente.

Demostración rápida: `curl -I http://localhost/salci/login.php`, abrir
`health.php`, ejecutar `db/10_verificacion_rnf.sql` y pulsar el botón ◐/◑.

---

## 6. Evidencias incluidas

`docs/capturas/`: `login.png`, `panel-admin.png`, `panel-trabajador.png`,
`pos.png`, `productos.png`, `ingresos.png`, `despachos.png`,
`transferencias.png`, `usuarios.png`, `sucursales.png`, `ventas.png`,
`reportes.png`.

`docs/figuras/`: **Figura 1** (casos de uso), **Figura 2** (BPMN 2.0) y **Figura 3** (MER 3FN) exportadas en PNG y SVG junto a sus fuentes editables en Mermaid (`.mmd`), más sus especificaciones y textos para el informe en [`docs/diagramas-y-casos-de-uso.md`](diagramas-y-casos-de-uso.md). El MER también está en DBML en `db/diagrama.dbml` (dbdiagram.io).

---

## 7. Cierre: factibilidad, trabajo grupal y ética (30 s)

> “El prototipo es factible en la infraestructura local de la universidad o de
> una PyME: XAMPP, PHP 8 y SQL Server Express son gratuitos, no requieren
> servidores dedicados y la base se recrea con dos scripts. Para producción
> solo habría que mover la base a una instancia con respaldo programado,
> cambiar `JWT_SECRET`, desactivar `APP_DEBUG` y definir las credenciales en
> `app/config.local.php`, que no se versiona.

> El trabajo se dividió en modelo/SQL, aplicación, pruebas y documentación;
> cada integrante puede recrear el entorno desde el README. No se versionan
> bases, respaldos, claves de API ni datos personales reales. Las pruebas se
> ejecutan sobre una copia local y antes de la presentación se recarga
> `14_estado_inicial_limpio.sql` para dejar solo la sucursal Chillán y el
> usuario administrador.”

Cerrar mostrando el estado inicial: 1 sucursal (Chillán), 1 usuario ADMIN y
0 productos, proveedores, compradores, lotes, ventas, movimientos, alertas y
despachos. Los datos que aparezcan en pantalla los crea el administrador en
la propia demostración.
