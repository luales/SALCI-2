# Diagramas y Especificaciones — Secciones 5, 6 y 7 del Informe APA (SALCI)

Este documento reúne las **figuras numeradas**, sus **títulos y descripciones**, y las **especificaciones de casos de uso** exigidas por la Pauta de Evaluación 4 (estructura sugerida, secciones 5, 6 y 7), alineadas 1:1 con el prototipo PHP (`app/`) y el esquema físico en SQL Server (`db/01_schema.sql`).

> **Archivos generados disponibles en [`docs/figuras/`](figuras/):**
> - **Figura 1:** [`figura1-casos-de-uso.png`](figuras/figura1-casos-de-uso.png) · [`figura1-casos-de-uso.svg`](figuras/figura1-casos-de-uso.svg) · fuente [`figura1-casos-de-uso.mmd`](figuras/figura1-casos-de-uso.mmd)
> - **Figura 2:** [`figura2-bpmn.png`](figuras/figura2-bpmn.png) · [`figura2-bpmn.svg`](figuras/figura2-bpmn.svg) · fuente [`figura2-bpmn.mmd`](figuras/figura2-bpmn.mmd)
> - **Figura 3:** [`figura3-mer.png`](figuras/figura3-mer.png) · [`figura3-mer.svg`](figuras/figura3-mer.svg) · fuente [`figura3-mer.mmd`](figuras/figura3-mer.mmd) · DBML [`db/diagrama.dbml`](../db/diagrama.dbml)

---

## 5. Diagramas de Caso de Uso y Especificaciones

### 5.1 Actores del sistema

| Actor | Tipo | Descripción y alcance en el sistema |
|---|---|---|
| **Administrador (`ADMIN`)** | Primario (humano) | Acceso global a todas las sucursales. Administra usuarios, sucursales, catálogo global de productos (incluyendo borrado físico), proveedores, anulación de lotes/ventas, y consulta reportes consolidados o segmentados por sede. |
| **Trabajador / Operador (`OPERADOR`)** | Primario (humano) | Operación diaria restringida estrictamente a su `sucursal_id` asignada (RF11). Registra compradores, ingresos de lotes, ventas en POS, despachos, transferencias salientes desde su sede y consulta stock/reportes locales. |
| **Sistema Automatizado** | Secundario (sistema/BD) | Ejecuta las reglas de trazabilidad e integridad: dispara triggers `AFTER UPDATE` de auditoría (RF13), registra movimientos inmutables en `transacciones`, evalúa stock crítico (`stock <= stock_minimo`) y despacha notificaciones RF02 post-`COMMIT`. |

### 5.2 Figura 1 — Diagrama General de Casos de Uso

**Figura 1.** *Diagrama general de casos de uso del sistema SALCI, mostrando actores, frontera del sistema, operaciones CRUD y relaciones de inclusión/extensión.*

![Figura 1. Diagrama General de Casos de Uso del Sistema SALCI](figuras/figura1-casos-de-uso.png)

*Nota.* Elaboración propia en notación UML 2.5. Las relaciones `«include»` representan trazabilidad obligatoria en el kardex y bitácora de auditoría tras cada movimiento de inventario; las relaciones `«extend»` modelan la evaluación condicional de stock crítico y el disparo externo de alertas RF02 únicamente cuando el saldo resultante iguala o cae por debajo de `stock_minimo`.

### 5.3 Especificaciones de Casos de Uso

#### Resumen completo (CU-01 a CU-16)

| Código | Caso de Uso | Actor(es) | Módulos / Tablas | RF / RNF |
|---|---|---|---|---|
| **CU-01** | Autenticarse en el sistema | Administrador, Operador | `login.php`, `auth.php` / `usuarios` | RF05, RNF03 |
| **CU-02** | Administrar usuarios y roles | Administrador | `usuarios.php` / `usuarios`, `sucursales` | RF06, RNF03 |
| **CU-03** | Administrar sucursales | Administrador | `sucursales.php` / `sucursales` | RF07 |
| **CU-04** | Gestionar productos (CRUD Tabla 1) | Administrador (escribe), Operador (lee) | `productos.php`, `sp_producto_eliminar` / `productos`, `inventario` | RF10, RF11 |
| **CU-05** | Gestionar proveedores | Administrador (escribe), Operador (lee) | `proveedores.php` / `proveedores` | RF08 |
| **CU-06** | Registrar compradores | Administrador, Operador | `compradores.php`, `comprador_nuevo.php` / `compradores` | RF08 |
| **CU-07** | Registrar ingreso de lotes (1:N) | Administrador, Operador | `ingresos.php`, `lote_anular.php` / `lotes`, `inventario`, `transacciones` | RF04, RF01 |
| **CU-08** | Procesar venta POS (N:N) | Administrador, Operador | `pos.php`, `pos_ticket.php` / `ventas`, `venta_detalle`, `inventario`, `transacciones` | RF15, RF01, RF02 |
| **CU-09** | Consultar y anular ventas (N:N) | Administrador | `ventas.php`, `venta_anular.php` / `ventas`, `venta_detalle`, `inventario`, `transacciones` | RF15, RF13 |
| **CU-10** | Gestionar despachos pendientes | Administrador, Operador | `despachos.php` / `despachos_pendientes`, `inventario`, `transacciones` | RF09 |
| **CU-11** | Transferir stock entre sucursales | Administrador, Operador | `transferencias.php` / `inventario`, `transacciones` (`grupo_id`) | RF12, RF01 |
| **CU-12** | Consultar stock en vivo y dashboard | Administrador, Operador | `index.php`, `reportes.php` / `vw_stock_en_vivo`, `ventas`, `registro_alertas` | RF03, RF10, RF11 |
| **CU-13** | Exportar informes CSV (UTF-8) | Administrador, Operador | `export_csv.php`, `reportes_lib.php` | RF14 |
| **CU-14** | Evaluar stock crítico | Sistema Automatizado | `operaciones.php`, `pos.php` / `inventario`, `productos`, `registro_alertas` | RF02, RF10 |
| **CU-15** | Enviar alertas externas RF02 | Sistema Automatizado | `op_notificar()` (Resend API + Webhook JSON) | RF02 |
| **CU-16** | Registrar auditoría y kardex | Sistema Automatizado | Triggers `trg_aud_*` + `transacciones` | RF13, RNF02 |

---

#### Especificaciones detalladas de casos de uso clave

**CU-01 — Autenticarse en el sistema**
- **Actor principal:** Administrador, Trabajador / Operador.
- **Precondiciones:** El usuario posee una cuenta registrada en `usuarios` con `activo = 1`. Existe `JWT_SECRET` válido en `app/config.local.php`.
- **Flujo principal:**
  1. El actor ingresa `username` y `password` en `login.php` junto con el token CSRF de sesión.
  2. El sistema consulta `usuarios` filtrando `activo = 1` y calcula `SHA-256(hex2bin(salt) || password)`.
  3. El sistema verifica el hash en tiempo constante con `hash_equals()`.
  4. El sistema emite un token JWT HS256 (vigencia 24 horas) con claims `sub`, `usr`, `rol`, `suc`, `iat` y `exp`, almacenado en la sesión PHP (`HttpOnly`, `SameSite=Lax`).
  5. El sistema redirige al panel principal (`index.php`) adaptado al rol.
- **Flujos alternativos:**
  - *A1 (Credencial inválida o usuario inactivo):* Se muestra mensaje claro con causa y acción correctiva (RNF06) sin revelar qué campo falló.
  - *A2 (Token expirado):* `auth_require()` invalida la sesión y redirige a `login.php?expirada=1`.
- **Postcondición:** Sesión autenticada con JWT válido; cada pantalla valida firma y expiración antes de renderizar.

**CU-04 — Gestionar productos (CRUD completo Tabla 1)**
- **Actor principal:** Administrador (Operador solo lectura).
- **Precondiciones:** Sesión `ADMIN` válida.
- **Flujo principal:**
  1. El administrador consulta el catálogo en `productos.php` (búsqueda por SKU o nombre y filtro por sucursal).
  2. *Alta:* En `producto_form.php` / `producto_guardar.php` ingresa `sku` único, `nombre`, `precio` y `stock_minimo`; el sistema inserta en `productos` e inicializa `inventario` con `stock = 0` para todas las sucursales activas dentro de una transacción.
  3. *Edición:* Actualiza metadatos del catálogo; el trigger `trg_aud_productos` registra `updated_at` y `updated_by`.
  4. *Eliminación física:* Al confirmar eliminación, `producto_eliminar.php` ejecuta `EXEC dbo.sp_producto_eliminar` que elimina en una sola transacción atómica sus movimientos en `transacciones`, `registro_alertas`, `despachos_pendientes`, `venta_detalle`, `lotes`, `inventario`, ventas huérfanas (recalculando las restantes) y finalmente el registro de `productos`.
- **Flujo alternativo:** *A1 (SKU duplicado):* SQL Server rechaza la violación de `uq_productos_sku` y el sistema informa causa y acción correctiva.
- **Postcondición:** Catálogo e inventario consistentes en 3FN.

**CU-07 — Registrar ingreso de lotes (Relación 1:N Proveedores → Lotes)**
- **Actor principal:** Administrador, Trabajador / Operador.
- **Precondiciones:** Producto existente y activo; sucursal activa (para Operador, fija a su sede).
- **Flujo principal:**
  1. El actor selecciona producto, proveedor opcional (`proveedores`), número de lote opcional, sucursal y `cantidad > 0` en `ingresos.php`.
  2. `ingreso_guardar.php` abre transacción (`op_tx()`), inserta la fila en `lotes` y llama a `op_mover_stock()`.
  3. Se bloquea la fila de `inventario` con `UPDLOCK, ROWLOCK`, se suma la cantidad y se registra un asiento `INGRESO` en `transacciones` ligado a `lote_id`.
  4. Se consolida (`COMMIT`) y se evalúa si corresponde alerta RF02.
- **Flujo alternativo:** *A1 (Anulación de lote por ADMIN):* `lote_anular.php` valida que haya stock suficiente para revertir, marca `lotes.anulado = 1` y genera un movimiento `AJUSTE` de salida ligado a `lote_id`.
- **Postcondición:** Stock incrementado atómicamente y trazabilidad completa proveedor → lote → kardex.

**CU-08 — Procesar venta POS (Relación N:N Ventas ↔ Productos)**
- **Actor principal:** Administrador, Trabajador / Operador.
- **Precondiciones:** Sesión activa; uno o más productos en el carrito con `cantidad > 0` y stock disponible en la sucursal.
- **Flujo principal:**
  1. El actor agrega productos al carrito en `pos.php` y selecciona un comprador existente o *Consumidor final* (`comprador_id = NULL`).
  2. Al presionar **Cobrar**, el sistema valida CSRF y abre una transacción `BEGIN TRAN`.
  3. Para cada línea del carrito, consulta `inventario` con `WITH (UPDLOCK, ROWLOCK)` verificando `stock >= cantidad`.
  4. Calcula `subtotal`, `iva` (19 %) y `total`, inserta la cabecera en `ventas` (`estado = 'COMPLETADA'`) y las líneas en `venta_detalle` (congelando `precio_unitario` histórico).
  5. Descuenta `inventario` y registra un movimiento `SALIDA` en `transacciones` vinculado a `venta_detalle_id`.
  6. Si `stock_resultante <= stock_minimo`, inserta alerta en `registro_alertas`.
  7. Ejecuta `COMMIT` y, fuera de la transacción (mejor esfuerzo), dispara correo Resend y webhook JSON (CU-15).
  8. Redirige al comprobante imprimible `pos_ticket.php`.
- **Flujo alternativo:** *A1 (Stock insuficiente al confirmar):* Se ejecuta `ROLLBACK`, no se crea venta ni detalle ni movimiento, y se informa al operador qué producto no tiene saldo suficiente.
- **Postcondición:** Venta N:N confirmada, inventario descontado atómicamente y kardex actualizado.

**CU-09 — Consultar y anular ventas (CRUD N:N)**
- **Actor principal:** Administrador.
- **Precondiciones:** Venta existente con `estado = 'COMPLETADA'`.
- **Flujo principal:**
  1. El administrador consulta las ventas en `ventas.php` y accede al detalle en `pos_ticket.php`.
  2. Al confirmar anulación (`venta_anular.php`), dentro de `op_tx()` recorre cada línea de `venta_detalle`, devuelve la cantidad a `inventario` mediante `op_mover_stock()` generando un movimiento `AJUSTE` ligado a `venta_detalle_id`.
  3. Cancela despachos pendientes asociados a esa venta y actualiza `ventas.estado = 'ANULADA'`.
- **Postcondición:** Venta preservada para auditoría sin pérdida de historial y stock restaurado.

**CU-11 — Transferir stock entre sucursales (Doble asiento)**
- **Actor principal:** Administrador, Trabajador / Operador (solo desde su sede).
- **Precondiciones:** Dos sucursales activas distintas (`origen != destino`) y stock suficiente en origen.
- **Flujo principal:**
  1. El actor selecciona producto, sede origen, sede destino y cantidad > 0 en `transferencias.php`.
  2. Dentro de una sola transacción `op_tx()`, el sistema genera un `grupo_id` (`NEWID()`), descuenta `inventario` en origen (`TRANSFERENCIA_SALIDA`) e incrementa `inventario` en destino (`TRANSFERENCIA_INGRESO`).
  3. Ambos asientos quedan enlazados por el mismo `grupo_id` en `transacciones` (cumpliendo `ck_transacciones_grupo`).
- **Postcondición:** Saldo global invariante y trazabilidad bilateral entre sucursales.

**CU-12 y CU-13 — Reportes personalizados y exportación CSV (RA3)**
- **Actor principal:** Administrador (todas o por sede), Trabajador / Operador (su sede).
- **Flujo principal:**
  1. `reportes.php` ejecuta las consultas analíticas compartidas (`reportes_lib.php`): KPIs ejecutivos, Top 5 de rotación, alertas sin leer, stock en vivo con semáforo (`vw_stock_en_vivo`), informe 1:N (`proveedores → lotes`), informe N:N (`ventas ↔ venta_detalle ↔ productos`) y kardex.
  2. `export_csv.php` exporta cualquiera de los 5 informes en formato CSV con BOM UTF-8 (`\xEF\xBB\xBF`), separador `;` y neutralización contra inyección de fórmulas (`=`, `@`, `+`).

---

## 6. Diagrama BPMN 2.0

### 6.1 Figura 2 — Proceso de Venta POS, Control de Stock y Alertas

**Figura 2.** *Diagrama BPMN 2.0 del proceso logístico de venta POS, validación atómica de inventario, registro en kardex y despacho asíncrono de alertas críticas.*

![Figura 2. Diagrama BPMN 2.0 del Proceso de Venta POS, Control de Stock y Alertas](figuras/figura2-bpmn.png)

*Nota.* Elaboración propia en notación BPMN 2.0. El pool principal se divide en cuatro carriles: **Operador de Sucursal**, **Sistema Central SALCI (PHP)**, **Base de Datos SQL Server** y **Sistema de Alertas (RF02)**.

### 6.2 Descripción breve del flujo

El proceso inicia cuando el operador arma el carrito en el POS y confirma el cobro. El sistema central verifica primero la sesión JWT HS256, el token CSRF y la validez del carrito; si falla, informa causa y acción correctiva (RNF06). Superada la validación, abre una transacción explícita (`BEGIN TRAN`) y consulta `inventario` con `WITH (UPDLOCK, ROWLOCK)` para evitar condiciones de carrera entre dos cajeros simultáneos. Si algún ítem carece de saldo suficiente, ejecuta `ROLLBACK` y cancela la operación sin alterar la base de datos. Con stock verificado, calcula subtotal, IVA (19 %) y total, inserta la cabecera en `ventas`, las líneas en `venta_detalle`, descuenta `inventario` y escribe el movimiento `SALIDA` en `transacciones` junto con la auditoría automática (`trg_aud_*`). Si el saldo resultante queda en `<= stock_minimo`, inserta además la alerta en `registro_alertas` dentro de la misma transacción. Finalmente ejecuta `COMMIT`, emite el comprobante POS y, mediante una compuerta paralela **post-COMMIT**, envía de forma independiente (mejor esfuerzo) el correo electrónico vía API Resend y la notificación `POST` JSON al webhook configurado, de modo que un fallo de red externo jamás revierte una venta ni el inventario ya confirmado.

---

## 7. Modelo Entidad-Relación (MER) Normalizado

### 7.1 Figura 3 — Modelo Físico Normalizado en 3FN

**Figura 3.** *Modelo entidad-relación físico normalizado en Tercera Forma Normal (3FN) del sistema SALCI, compuesto por 12 tablas e integridad referencial nativa en SQL Server.*

![Figura 3. Modelo Entidad-Relación Normalizado de SALCI (3FN — 12 Tablas)](figuras/figura3-mer.png)

*Nota.* Corresponde 1:1 al script [`db/01_schema.sql`](../db/01_schema.sql) (12 tablas, 22 claves foráneas, 31 índices B-Tree, 1 vista `vw_stock_en_vivo` y 12 triggers `trg_aud_*`). Fuente editable en [`docs/figuras/figura3-mer.mmd`](figuras/figura3-mer.mmd) y [`db/diagrama.dbml`](../db/diagrama.dbml).

### 7.2 Descripción de la normalización aplicada (1FN, 2FN y 3FN)

1. **Primera Forma Normal (1FN):** Todos los atributos son atómicos y se eliminaron los grupos repetitivos y la tabla polimórfica heredada de la entrega preliminar. Cada movimiento de inventario ocupa una fila tipificada en `transacciones` (`INGRESO`, `SALIDA`, `DESPACHO_SALIDA`, `TRANSFERENCIA_SALIDA`, `TRANSFERENCIA_INGRESO`, `AJUSTE`) con restricciones `CHECK` (`ck_transacciones_origen` y `ck_transacciones_grupo`) que garantizan coherencia documental.
2. **Segunda Forma Normal (2FN):** Se separó la entidad `productos` (catálogo global único identificado por `sku`) de `inventario` (existencia física por `(producto_id, sucursal_id)`). En el diseño previo, `productos` incluía `sucursal_id` y `stock`, lo que generaba la dependencia parcial `(sucursal_id, sku) → nombre` y obligaba a duplicar el nombre del producto en cada sede. Al extraer `inventario`, el nombre, precio y stock mínimo dependen únicamente de la clave primaria del producto y el stock depende de la pareja producto–sucursal.
3. **Tercera Forma Normal (3FN):** Se independizaron las entidades `proveedores`, `compradores` y `ventas`, eliminando los campos de texto plano `proveedor_rut`, `proveedor_nombre`, `comprador_rut` y `comprador_nombre` que antes se repetían en `transacciones` y `despachos_pendientes`. Con esto desaparecen las dependencias transitivas (`id → rut → nombre/teléfono/correo`) y las anomalías de actualización. La relación muchos a muchos (**N:N**) exigida por la rúbrica se resuelve mediante `ventas` ↔ `venta_detalle` ↔ `productos`, donde `venta_detalle.precio_unitario` conserva el precio histórico pactado en cada boleta sin romper la 3FN.

Para el análisis formal completo de claves candidatas y dependencias funcionales, véanse [`docs/MER-corregido.md`](MER-corregido.md) y [`docs/auditoria-3FN.md`](auditoria-3FN.md).
