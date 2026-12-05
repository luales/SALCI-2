# SALCI — Base de Datos

Sistema de Alertas Logísticas y Control de Inventario.
Proyecto de Bases de Datos — Evaluación 4 (hito).

**Estado:** base de datos implementada con **estado inicial limpio** (1 sucursal
y 1 usuario ADMIN; sin productos, clientes, proveedores ni historial).
Prototipo PHP completo: login JWT, panel por rol, POS (RF15), reportes y CSV,
CRUD de productos, proveedores/lotes, despachos, transferencias, usuarios,
sucursales y ventas N:N; notificaciones RF02 y auditoría RF13.

**Instancia y base:** el prototipo funciona con cualquier SQL Server Express
local. Por defecto usa `.\SQLEXPRESS` y la base `SALCI`; si tu equipo tiene
otro nombre de instancia o base, lo indicas en `app/config.local.php` (ignorado
por Git) y `verificar_rnf.ps1` detecta esos valores automáticamente (ver §3.0).

---

## 1. Entorno (verificado en este equipo)

| Componente | Versión / estado |
|---|---|
| XAMPP / PHP | 8.5.12 ZTS x64 (`C:\xampp`) |
| Extensiones | `pdo_sqlsrv` y `sqlsrv` cargadas |
| SQL Server | Express (cualquier instancia local: `SQLEXPRESS`, `SQLEXPRESS01`, ...) |
| Autenticación | mixta (Windows + SQL) |
| ODBC | Driver 17 for SQL Server |

> TCP/IP está deshabilitado en la instancia: la conexión funciona por
> *shared memory* desde el mismo equipo. Suficiente para el prototipo local.
> Si se necesita conectar desde otro PC, habilitar TCP con puerto fijo 1433
> en *SQL Server Configuration Manager*.

## 2. Estructura del proyecto

```
SALCI-2/
├─ setup_local.ps1      crea app/config.local.php con JWT_SECRET propio
├─ db/
│  ├─ 01_schema.sql     12 tablas, 22 FK, 31 índices, 1 vista
│  ├─ 02_seed.sql       datos de demostración opcionales (borra y recarga)
│  ├─ 03_queries.sql    las 4 consultas de la pauta + apoyo
│  ├─ 04_backup.sql     respaldo .bak + verificación
│  ├─ 05_migracion_pos.sql  agrega productos.precio a bases v3 ya creadas
│  ├─ 06_migracion_productos_activo.sql  compatibilidad con esquemas v3
│  ├─ 07_migracion_lotes_anulado.sql     anulación de ingresos (RF04)
│  ├─ 08_migracion_auditoria.sql         columnas de auditoría (RF13)
│  ├─ 09_migracion_ajuste_origen.sql     reversas ligadas a lote/venta
│  ├─ 10_verificacion_rnf.sql       comprueba RNF02 (FK/CHECK) y RNF05 (índices)
│  ├─ 11_migracion_auditoria_auto.sql    RF13: alertas + triggers AFTER UPDATE
│  ├─ 12_eliminar_producto.sql     sp_producto_eliminar (borrado físico, CRUD 1)
│  ├─ 13_crud_demostracion.sql     prueba CRUD 1, 1:N y N:N con ROLLBACK
│  ├─ 14_estado_inicial_limpio.sql  1 sucursal + admin, resto en cero
│  ├─ 15_migracion_despacho_salida.sql  tipo DESPACHO_SALIDA para el kardex
│  ├─ 16_verificacion_movimientos.sql  concilia inventario, kardex y transferencias
│  └─ diagrama.dbml     modelo para dbdiagram.io (Figura 3)
├─ docs/
│  ├─ MER-corregido.md  corrección RF15/RF08 + normalización
│  ├─ auditoria-3FN.md  auditoría formal de normalización
│  ├─ como-ejecutar.md  guía para clonar y ejecutar en otro PC
│  ├─ defensa.md        guion de presentación y respuestas probables
│  ├─ mapa-modulos.md   qué hace cada pantalla y dónde se repiten funciones
│  ├─ flujo-interno.md  ciclo de una petición y flujo de stock/kardex
│  ├─ rf02-resend.md    correo/webhook de alertas RF02
│  ├─ rnf.md            requerimientos no funcionales RNF01–RNF06
│  ├─ diagramas-y-casos-de-uso.md  especificaciones CU y textos secciones 5–7 APA
│  ├─ figuras/          Figura 1 (casos de uso), 2 (BPMN) y 3 (MER) en PNG, SVG y .mmd
│  └─ capturas/         login, panel, POS, reportes y CRUD
└─ app/                    prototipo PHP
   ├─ config.php           DSN y parámetros
   ├─ config.local.php.example  plantilla de configuración local
   ├─ db.php               conexión PDO única
   ├─ auth.php             sesión, hash, JWT y roles
   ├─ errores.php          RNF06: causa + acción en cada error
    ├─ health.php           RNF04: endpoint público GET /salci/health.php
    ├─ login.php            formulario de ingreso
   ├─ index.php            panel (Hola admin / Hola trabajador)
   ├─ logout.php           cierre de sesión
   ├─ partials.php         barra de navegación y formato de dinero
   ├─ pos.php              punto de venta RF15 (carrito + cobro atómico)
   ├─ pos_ticket.php       comprobante de la venta
   ├─ comprador_nuevo.php  alta de compradores RF08
   ├─ reportes.php         dashboard, stock en vivo y tablas 1/2/N:N
   ├─ reportes_lib.php     consultas compartidas con el CSV
   ├─ export_csv.php       descargas UTF-8 con BOM (RF14)
   ├─ operaciones.php       transacciones, stock, auditoría y RF02
   ├─ productos.php        CRUD de la tabla 1 (catálogo global)
   ├─ producto_form.php    alta / edición / consulta
   ├─ producto_guardar.php INSERT/UPDATE con inventario por sucursal
   ├─ producto_eliminar.php DELETE físico vía sp_producto_eliminar
   ├─ proveedores.php      CRUD de contrapartes RF08 (1:N con lotes)
   ├─ proveedor_guardar.php / proveedor_estado.php
   ├─ ingresos.php         altas/ediciones/anulación de lotes RF04
   ├─ ingreso_guardar.php  inserta lote + movimiento INGRESO
   ├─ lote_anular.php      reversa stock con AJUSTE
   ├─ despachos.php        CRUD de órdenes de entrega RF09
   ├─ despacho_guardar.php / despacho_estado.php
   ├─ transferencias.php   doble asiento inter-sucursal RF12
   ├─ transferencia_guardar.php
   ├─ usuarios.php         CRUD de cuentas RF06 (último ADMIN protegido)
   ├─ usuario_guardar.php / usuario_estado.php
   ├─ sucursales.php       CRUD de sedes RF07 (eliminación restringida)
   ├─ sucursal_guardar.php / sucursal_estado.php
   ├─ ventas.php           CRUD de la tabla N:N (ventas + venta_detalle)
   ├─ venta_anular.php     baja con reversa de stock y kardex
   └─ assets/
   ├─ style.css         estilos slate-blue (responsive + modo oscuro)
   └─ tema.js           RNF06: conmutador de tema persistente
```

## 3. Puesta en marcha

### 3.0 Elegir instancia y base (cualquier SQL Express)

Por defecto `app/config.php` usa `.\SQLEXPRESS` y la base `SALCI`. Si tu equipo
tiene otra instancia (por ejemplo `SQLEXPRESS01`) u otra base (por ejemplo
`prueba`), **no edites** `config.php`: copia la plantilla y ajusta solo tu
archivo local:

La forma más rápida es dejar que el repo cree el archivo con una clave propia:

```powershell
powershell -ExecutionPolicy Bypass -File setup_local.ps1
# Si tu instancia no es .\SQLEXPRESS:
powershell -ExecutionPolicy Bypass -File setup_local.ps1 -Dsn 'sqlsrv:Server=.\SQLEXPRESS01;Database=SALCI;TrustServerCertificate=1'
```

El script copia la plantilla, genera `JWT_SECRET` con PHP y **no sobrescribe** un
`config.local.php` existente. Si falta o sigue con `PEG-AQUI...`, la aplicación
muestra el error *“Falta una clave JWT_SECRET válida en app/config.local.php”*.
No compartas ese archivo: contiene la clave de firma (y, si la configuraste, la
API key de Resend).

Para comprobar la instalación sin fijar nada a mano:

```powershell
powershell -ExecutionPolicy Bypass -File verificar_rnf.ps1

# También se puede indicar de forma explícita:
powershell -ExecutionPolicy Bypass -File verificar_rnf.ps1 -ServerInstance '.\SQLEXPRESS01' -Database prueba
```

El script lee `DB_DSN`, comprueba que responda y, si no, prueba
`.\SQLEXPRESS`, `.\SQLEXPRESS01`, `(local)\SQLEXPRESS` y
`localhost\SQLEXPRESS`; usa la primera base `SALCI`/`prueba` disponible (o la
primera base de usuario que encuentre).

Para dejar el sistema **en cero** (solo la sucursal Chillán y el usuario
`gerson.admin.chillan`), usa `db/14_estado_inicial_limpio.sql`. Si tu base tiene
otro nombre, reemplaza `USE SALCI;` en una copia temporal:

```powershell
$server = '.\SQLEXPRESS'
$db     = 'SALCI'
$sql = (Get-Content db\14_estado_inicial_limpio.sql -Raw).Replace('USE SALCI;', "USE $db;")
$tmp = Join-Path $env:TEMP 'estado_limpio.sql'
$sql | Set-Content $tmp -Encoding utf8
sqlcmd -S $server -E -C -b -f 65001 -i $tmp
```

`db/02_seed.sql` sigue disponible solo para cargar los datos de demostración
(capturas y pruebas de la pauta). No lo ejecutes si quieres empezar de cero.

Si vienes de una versión anterior, aplica antes las migraciones `05` a `12`
con el mismo reemplazo `USE SALCI;` → `USE <tu-base>;`.

### 3.1 Instalación nueva (otro equipo)

```bat
cd "C:\ruta\donde\clonaste\SALCI-2"

sqlcmd -S .\SQLEXPRESS -E -C -i db\01_schema.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\12_eliminar_producto.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\14_estado_inicial_limpio.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\03_queries.sql
sqlcmd -S .\SQLEXPRESS -E -C -i db\04_backup.sql
```

La instalación anterior deja **todo en cero**. Si quieres cargar los datos de
demostración para capturas o pruebas de la rúbrica, ejecuta después
`db\02_seed.sql` (vuelve a dejar la base como el demo).

Para reconstruir desde cero:

```bat
sqlcmd -S .\SQLEXPRESS -E -C -Q "ALTER DATABASE SALCI SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE SALCI;"
sqlcmd -S .\SQLEXPRESS -E -C -i db\01_schema.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\12_eliminar_producto.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\14_estado_inicial_limpio.sql
```

Si la base ya existía antes del POS (esquema v3), ejecutar una sola vez:

```bat
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\05_migracion_pos.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\06_migracion_productos_activo.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\07_migracion_lotes_anulado.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -I -i db\08_migracion_auditoria.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\09_migracion_ajuste_origen.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\12_eliminar_producto.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\15_migracion_despacho_salida.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\16_verificacion_movimientos.sql
```

La migración 08 agrega las columnas de auditoría de RF13; se ejecuta con
`-I` para forzar `QUOTED_IDENTIFIER ON` en la sesión de `sqlcmd` (el propio
script ya lo activa). La 09 ajusta `ck_transacciones_origen` para que una
reversa `AJUSTE` pueda conservar el `lote_id` (RF04) o el
`venta_detalle_id` (RF15) sin perder la auditoría. La 15 agrega el tipo
`DESPACHO_SALIDA` para que una salida física por despacho no se confunda con
un ajuste de inventario. La 16 es solo de lectura: concilia `inventario` contra
el último saldo y la suma firmada del kardex, y valida que cada transferencia
tenga su pareja salida/ingreso. Cada bloque debe devolver 0 filas.

`14_estado_inicial_limpio.sql` **borra** todos los datos y deja solo Chillán y
el admin. `02_seed.sql` hace lo mismo pero carga los datos de demostración; es
útil antes de una presentación, no para operar desde cero.

> La base de datos no se versiona en Git: solo viajan los scripts. Cada
> integrante ejecuta `01_schema.sql`, `12_eliminar_producto.sql` y
> `14_estado_inicial_limpio.sql` en su propio SQL Server.
> Guía completa para otro equipo: [`docs/como-ejecutar.md`](docs/como-ejecutar.md).

### 3.2 Abrir el prototipo

Apache de XAMPP sirve la carpeta `app/` mediante una unión de directorios:

```
C:\xampp\htdocs\salci  ->  C:\ruta\completa\SALCI-2\app
```

Con Apache iniciado, abrir:

```
http://localhost/salci/login.php
```

- `gerson.admin.chillan` / `445583749` → **Hola admin**
- Los usuarios OPERADOR se crean desde **Usuarios** con su sucursal asignada.

RNF implementados (detalle y comprobación en [`docs/rnf.md`](docs/rnf.md)):

| ID | Qué cubre | Dónde se ve |
|---|---|---|
| RNF01 | < 500 ms medidos con `X-Response-Time-Ms` | cabecera HTTP en cada respuesta y panel |
| RNF02 | FK/CHECK nativos + transacciones `op_tx()` | `db/10_verificacion_rnf.sql` |
| RNF03 | SHA-256 con sal + JWT HS256 de 24 h | login y "Token RF05" del panel |
| RNF04 | 99,9% + monitor público `GET /salci/health.php` | `http://localhost/salci/health.php` |
| RNF05 | Índices B-Tree en `sku`, `sucursal_id`, `username` | `db/10_verificacion_rnf.sql` |
| RNF06 | Causa + acción en errores; responsive slate-blue | avisos y botón ◐/◑ |

Desde el panel, **Abrir punto de venta** lleva a `pos.php`. El operador queda
fijo a su sucursal; el administrador puede cambiar de sucursal en el POS.
Para cobrar: elegir comprador (o dejar *Consumidor final*), agregar productos
y presionar **Cobrar**. El comprobante queda en `pos_ticket.php`.

**Ver reportes** abre `reportes.php`: indicadores, top 5, stock con filas
críticas en rojo, alertas, las consultas 1:N y N:N, kardex y links de descarga.

Si la unión no existe (por ejemplo, en otro equipo):

```bat
mklink /J "C:\xampp\htdocs\salci" "C:\ruta\completa\SALCI-2\app"
```

Alternativa sin Apache (servidor embebido de PHP):

```bat
C:\xampp\php\php.exe -S 127.0.0.1:8080 -t "C:\ruta\completa\SALCI-2\app"
```

y abrir `http://127.0.0.1:8080/login.php`.

### 3.3 Diseño de la interfaz

Tema oscuro con paneles de vidrio (*Glassmorphism*): fondo azul profundo,
halos de color de baja intensidad, desenfoque `backdrop-filter`, bordes
translúcidos y acento turquesa. El contraste se mantiene alto para reducir
la fatiga visual en jornadas largas.

Las capturas para el informe están en `docs/capturas/`:

- [`login.png`](docs/capturas/login.png) · [`panel-admin.png`](docs/capturas/panel-admin.png) · [`panel-trabajador.png`](docs/capturas/panel-trabajador.png)
- [`pos.png`](docs/capturas/pos.png) · [`productos.png`](docs/capturas/productos.png) · [`ingresos.png`](docs/capturas/ingresos.png)
- [`despachos.png`](docs/capturas/despachos.png) · [`transferencias.png`](docs/capturas/transferencias.png) · [`ventas.png`](docs/capturas/ventas.png)
- [`usuarios.png`](docs/capturas/usuarios.png) · [`sucursales.png`](docs/capturas/sucursales.png) · [`reportes.png`](docs/capturas/reportes.png)

## 4. Usuario inicial

| Usuario | Clave | Rol | Sucursal |
|---|---|---|---|
| `gerson.admin.chillan` | `445583749` | ADMIN | Chillán |

La base limpia no trae otros usuarios. Desde **Usuarios** puedes crear los
OPERADOR que necesites, asignándoles una sucursal.

> Los usuarios `admin`, `supervisor` y `cajero.*` con clave `Salci2026!` solo
> existen si ejecutas la semilla opcional `db/02_seed.sql`.

### Esquema de hash (debe coincidir en PHP)

```
salt = 16 bytes aleatorios, guardados como 32 caracteres hex
hash = SHA-256( salt_binario || password_utf8 ), guardado como 64 hex
```

```php
$salt = bin2hex(random_bytes(16));
$hash = hash('sha256', hex2bin($salt) . $password);   // minúsculas
$ok   = hash_equals($usuario['password_hash'], $hash);
```

En SQL se verifica igual:

```sql
CONVERT(CHAR(64), HASHBYTES('SHA2_256',
    CONVERT(VARBINARY(32), salt, 2)
  + CONVERT(VARBINARY(MAX), CONVERT(VARCHAR(100), @password))), 2)
```

> La conversión intermedia a `VARCHAR` es necesaria porque `NVARCHAR`
> se convierte a bytes UTF-16. Con contraseñas ASCII el resultado coincide
> con `hash('sha256', ...)` de PHP.

## 5. Conexión desde PHP

```php
// config.php (valor por defecto):
// define('DB_DSN', 'sqlsrv:Server=.\\SQLEXPRESS;Database=SALCI;TrustServerCertificate=1');
// config.local.php (ejemplo para otra instancia):
// define('DB_DSN', 'sqlsrv:Server=.\\SQLEXPRESS01;Database=prueba;TrustServerCertificate=1');
$pdo = new PDO(DB_DSN, DB_USER, DB_PASS, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
```

> No pasar `PDO::ATTR_TIMEOUT` ni `PDO::ATTR_PERSISTENT` en el constructor:
> este build de `pdo_sqlsrv` los rechaza. Configurarlos después de conectar
> o usar `LoginTimeout` en el DSN.
>
> Tampoco incluir `CharacterSet` en el DSN: `pdo_sqlsrv` lo rechaza y
> siempre trabaja en UTF-8.

Constantes opcionales en `app/config.php` (o `config.local.php`):

| Constante | Uso |
|---|---|
| `JWT_SECRET` | Clave HS256 del token RF05 (cambiar en producción). |
| `RF02_EMAIL_DESTINO` | Correo que recibe alertas de stock crítico. |
| `RF02_RESEND_API_KEY` | Key `sending_access` de Resend para enviar el correo (en `config.local.php`). |
| `RF02_RESEND_FROM` | Remitente verificado o `onboarding@resend.dev` en pruebas. |
| `RF02_WEBHOOK_URL` | URL que recibe un `POST` JSON con la alerta. |

Si las dos constantes RF02 quedan vacías, las alertas se guardan igual en
`registro_alertas` y no se intenta envío externo. El envío usa cURL si está
disponible y, si no, streams HTTP nativos (`allow_url_fopen`), por lo que
también funciona en el Apache de XAMPP sin la extensión `curl`. El webhook
sigue siendo opcional.

## 6. Modelo de datos

12 tablas: `sucursales`, `usuarios`, `productos`, `inventario`,
`proveedores`, `compradores`, `lotes`, `ventas`, `venta_detalle`,
`transacciones`, `despachos_pendientes`, `registro_alertas`.

Relaciones que exige la pauta:

- **1:N** — `proveedores → lotes`, `sucursales → inventario`
- **N:N** — `ventas ↔ productos` a través de `venta_detalle`
- **Usuarios** — `usuarios` con rol y sucursal

`proveedores`, `compradores` y `ventas` son tablas independientes (observación
del profesor): la venta guarda `comprador_id`, nunca nombre ni RUT en texto.
`productos.precio` es el precio de lista; `venta_detalle.precio_unitario`
congela el precio al momento de vender, para no alterar boletas antiguas.

Detalle del modelo y su justificación en `docs/MER-corregido.md`.

### 6.1 Venta POS (RF15, RF01, RF02, RF08)

Un solo `BEGIN TRAN` hace: validar stock con `UPDLOCK`, insertar `ventas`,
insertar cada `venta_detalle`, descontar `inventario`, insertar el `SALIDA` en
`transacciones` y generar la alerta si el saldo queda bajo el mínimo. Ante
cualquier error se hace `ROLLBACK`: no queda venta a medias ni stock descontado.
El carrito se maneja en sesión y el cobro usa CSRF + *redirect-after-post*.

### 6.2 Reportes (RF03, RF10, RF11, RF14)

`reportes.php` ejecuta las mismas SQL que `db/03_queries.sql` (pautas 2, 3 y 4
más dashboard, top 5, alertas y kardex). El filtro de sucursal se aplica en
cada consulta: el OPERADOR no puede cambiarlo y el ADMIN puede elegir una sede
o ver el consolidado. `export_csv.php` usa las mismas consultas, genera BOM
UTF-8, separador `;` y escapa celdas que podrían interpretarse como fórmulas.

### 6.3 CRUD de productos (tabla 1)

`productos.php` es el ABM completo del catálogo global: el ADMIN **crea, lee,
actualiza y elimina**; el OPERADOR solo consulta y ve el stock de su sucursal
(RF11). El alta crea `inventario` en 0 para todas las sucursales activas.

Ya no existe “dar de baja”. La eliminación es **física** y se ejecuta en una
sola transacción mediante `sp_producto_eliminar`
([`db/12_eliminar_producto.sql`](db/12_eliminar_producto.sql)): antes de borrar
el producto se limpian sus existencias, lotes, movimientos, detalle de ventas,
despachos y alertas; las ventas que se quedan sin líneas se eliminan y las
demás se recalculan. El botón pide confirmación porque se borra el historial
asociado. Los renglones con `stock <= stock_minimo` se pintan de rojo (RF10).

### 6.4 Ingresos y proveedores (tabla 2, 1:N · RF04/RF08)

`proveedores.php` mantiene RUT/nombre/teléfono/correo en su propia tabla y
`ingresos.php` administra los lotes asociados. Un ingreso inserta el lote,
incrementa `inventario` con bloqueo de fila y escribe un `INGRESO` en el
kardex. Editar solo cambia metadatos; **Anular** revierte la cantidad con un
movimiento `AJUSTE` y marca `lotes.anulado = 1`, sin destruir el historial.

### 6.5 Despachos y transferencias (RF09/RF12)

`despachos.php` registra solicitudes por sucursal con comprador independiente
(RF08) y avanza `PENDIENTE → EN_RUTA → COMPLETADO`, con `fecha_entrega` y
auditoría; cancelar es una baja lógica del estado. Si el despacho **no** tiene
folio de venta, al completarse descuenta stock y registra `DESPACHO_SALIDA` en
el kardex; si tiene folio, el stock ya lo descontó el POS y el despacho no lo
vuelve a descontar (la pantalla lo indica). La creación valida stock disponible
y la suma acumulada de despachos contra lo vendido; la transición bloquea la
fila para evitar completar dos veces el mismo despacho.

`transferencias.php` exige origen ≠ destino, stock suficiente en origen y crea
dos asientos con el mismo `grupo_id`: `TRANSFERENCIA_SALIDA` y
`TRANSFERENCIA_INGRESO`. El operador solo puede transferir desde su propia
sucursal. El kardex muestra una columna **Movimiento** con signo (`-` salida,
`+` ingreso), para que el efecto sobre el stock sea visible sin ambigüedad.

### 6.6 Usuarios y sucursales (RF06/RF07)

`usuarios.php` permite crear, editar y eliminar cuentas (baja lógica). Las
contraseñas se guardan con SHA-256 + sal de 16 bytes, igual que el seed, y
cambiar el rol a OPERADOR exige una sucursal. RF06 se respeta: no se puede
deshabilitar la propia cuenta ni al último ADMIN activo. `sucursales.php` da de
alta, edita, deshabilita y elimina sedes; la eliminación se bloquea si hay
usuarios, existencias o movimientos asociados.

### 6.7 Ventas N:N, token RF05 y notificaciones RF02

El alta de ventas se hace en el POS; `ventas.php` listado y
`pos_ticket.php` dan la lectura, y `venta_anular.php` la baja lógica:
reversa cada línea con un `AJUSTE`, actualiza el kardex y marca la venta
`ANULADA`. No se permite anular dos veces.

`auth.php` emite un JWT HS256 con `sub`, `usr`, `rol`, `suc` e `exp` a 24 h.
`auth_require()` valida la firma antes de permitir el acceso; al vencer,
cierra la sesión y muestra el aviso en `login.php`. El panel muestra la
vigencia del token.

Las alertas RF02 se envían **después del `COMMIT`** con correo/webhook
mejor esfuerzo: si el destino falla, el movimiento de stock ya confirmado no
se revierte.

### 6.8 Verificación de los tres CRUD

[`db/13_crud_demostracion.sql`](db/13_crud_demostracion.sql) ejecuta
`INSERT`, `SELECT`, `UPDATE` y `DELETE` sobre las tres relaciones que pide la
pauta: **productos** (tabla 1), **proveedores → lotes** (1:N) y
**ventas ↔ productos** (N:N). Todo ocurre en una transacción y termina con
`ROLLBACK`, así que se puede ejecutar sobre la base limpia sin dejar datos de
prueba:

```bat
sqlcmd -S .\SQLEXPRESS -E -C -b -f 65001 -i db\13_crud_demostracion.sql
```

## 7. Correspondencia con la rúbrica

| Indicador de la pauta | Entregable |
|---|---|
| Scripts del modelo físico y relaciones | `db/01_schema.sql` + `db/12_eliminar_producto.sql` |
| Consultas SQL (login, tabla 1, 1:N, N:N) | `db/03_queries.sql` |
| Prototipo con interfaz gráfica y CRUD | `app/` (login JWT, panel por rol, CRUD de productos con borrado físico, lotes/proveedores, despachos, transferencias, usuarios, sucursales y ventas N:N; POS, reportes y CSV) |
| Prueba en entorno local y respaldo | `db/14_estado_inicial_limpio.sql` + `db/04_backup.sql` (demo opcional: `db/02_seed.sql`) |
| Normalización hasta 3FN | `docs/auditoria-3FN.md` |

## 8. Respaldo

`db/04_backup.sql` genera y verifica el respaldo en la carpeta que informa la
propia instancia (`SERVERPROPERTY('InstanceDefaultBackupPath')`), sin ruta fija
de `MSSQL17`. Si tu base se llama distinto, reemplaza el token `SALCI` en una
copia temporal:

```powershell
$server = '.\SQLEXPRESS'
$db     = 'SALCI'
$sql = (Get-Content db\04_backup.sql -Raw).Replace('SALCI', $db)
$tmp = Join-Path $env:TEMP 'backup_salci.sql'
$sql | Set-Content $tmp -Encoding utf8
sqlcmd -S $server -E -C -b -f 65001 -i $tmp
```

El bloque de restauración comentado al final del mismo archivo usa el mismo
nombre de base; descoméntalo y ejecútalo solo cuando sea necesario.

> SQL Server Express **no** soporta `BACKUP ... WITH COMPRESSION`.
> La carpeta de respaldos requiere permisos de administrador para copiar
> el archivo a otro medio.

## 9. Evidencias y defensa

- [`ENTREGA_RUBRICA.md`](ENTREGA_RUBRICA.md): índice único con toda la pauta,
  evidencias, comandos de verificación y checklist de entrega.
- `docs/defensa.md`: guion de presentación, recorrido de demostración y
  respuestas a las preguntas habituales de la defensa.
- [`docs/flujo-interno.md`](docs/flujo-interno.md): cómo funcionan los scripts,
  la comunicación frontend↔backend y qué pasa internamente en cada operación.
- [`docs/presentacion/`](docs/presentacion/): presentación `.pptx` lista para
  importar a Canva, PDF de respaldo y guion de 10 minutos.
- `docs/mapa-modulos.md`: función real de los 12 módulos y sus solapamientos.
- `docs/capturas/`: capturas del demo limpio (login, panel, POS y los CRUD).
- `docs/MER-corregido.md` y `db/diagrama.dbml`: modelo y relaciones.
- `docs/rf02-resend.md`: configuración de Resend y webhook para alertas RF02.
