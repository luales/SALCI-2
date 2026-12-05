# Cómo ejecutar SALCI en otro equipo

## La idea en una frase

GitHub guarda **código y scripts**, no la base de datos. Cada integrante crea
su propia copia local de `SALCI` ejecutando los scripts, y todos quedan con la
misma estructura y el mismo estado inicial: una sucursal, un admin y el resto
en cero. La semilla con datos de demostración es opcional.

```
GitHub (código .php + .sql)
        │  git clone
        ▼
Tu PC ──► SQL Server local ──► base SALCI (tu copia)
```

No hay una base "central" compartida: cada uno tiene la suya. Por eso una venta
que hagas tú no aparece en el equipo, salvo que trabajen sobre un servidor común
(ver sección 6).

---

## 0. Instancia y base (cualquier SQL Express)

Por defecto el proyecto usa `.\SQLEXPRESS` y la base `SALCI`. Si tu instancia se
llama de otro modo (por ejemplo `SQLEXPRESS01`) o tu base es `prueba`, crea
`app/config.local.php` desde la plantilla y define `DB_DSN`:

```php
define('DB_DSN', 'sqlsrv:Server=.\SQLEXPRESS01;Database=prueba;TrustServerCertificate=1');
define('JWT_SECRET', 'clave-generada-en-este-equipo');
```

`verificar_rnf.ps1` lee ese DSN; si la instancia no responde, busca otras
instancias habituales y una base `SALCI`/`prueba`. También puedes pasar
`-ServerInstance` y `-Database` de forma explícita.

Para volver al estado inicial limpio con tu servidor/base:

```powershell
$server = '.\SQLEXPRESS'
$db     = 'SALCI'
$sql = (Get-Content db\14_estado_inicial_limpio.sql -Raw).Replace('USE SALCI;', "USE $db;")
$tmp = Join-Path $env:TEMP 'estado_limpio.sql'
$sql | Set-Content $tmp -Encoding utf8
sqlcmd -S $server -E -C -b -f 65001 -i $tmp
```

Ese script deja **1 sucursal (Chillán), 1 admin y todo el historial en cero**.
Si quieres los datos de demostración para capturas, ejecuta después
`db\02_seed.sql`. Para una instalación nueva en otro PC, sigue las secciones 1–5.

---

## 1. Requisitos en cada equipo

| Componente | Detalle |
|---|---|
| XAMPP | PHP 8.x con `pdo_sqlsrv` y `sqlsrv` activos |
| SQL Server | Express, instancia `SQLEXPRESS` (o ajustar el DSN) |
| ODBC | Microsoft ODBC Driver 17 o 18 for SQL Server |
| Git | Para clonar y sincronizar |

Instalar primero el **Microsoft ODBC Driver for SQL Server** (17 o 18,
64 bits) desde el sitio de Microsoft; `pdo_sqlsrv` no funciona sin él.

Si `pdo_sqlsrv` no aparece, activar en `C:\xampp\php\php.ini`:

```ini
extension=pdo_sqlsrv
extension=sqlsrv
```

y reiniciar Apache. Verificar:

```bat
C:\xampp\php\php.exe -m | findstr sqlsrv
```

Deben aparecer `pdo_sqlsrv` y `sqlsrv`.

La autenticación de Windows funciona si Apache corre con tu usuario. Si
Apache está instalado como servicio y da `Login failed for user`, crea un login
SQL y defínelo en `config.local.php` con `DB_USER` / `DB_PASS`.

Si el servicio de SQL Server está detenido, inicia el de tu instancia desde
`services.msc` (o con `Start-Service 'MSSQL$SQLEXPRESS'` en PowerShell como
administrador).

---

## 2. Clonar el repositorio

```bash
git clone https://github.com/luales/SALCI-2.git
cd SALCI-2
```

---

## 3. Crear la base de datos

Desde la carpeta del proyecto:

```bat
sqlcmd -S .\SQLEXPRESS -E -C -i db\01_schema.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\12_eliminar_producto.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\15_migracion_despacho_salida.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\14_estado_inicial_limpio.sql
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\16_verificacion_movimientos.sql
```

- `01_schema.sql` crea la base `SALCI` si no existe y todas las tablas.
- `12_eliminar_producto.sql` crea `sp_producto_eliminar`, usado por el botón
  **Eliminar** del CRUD de productos (borrado físico en una transacción).
- `14_estado_inicial_limpio.sql` deja 1 sucursal (Chillán), el admin
  `gerson.admin.chillan` y todo el resto en cero.
- `02_seed.sql` es opcional: carga datos de demostración para capturas.
- `16_verificacion_movimientos.sql` es solo lectura y concilia stock contra
  kardex y transferencias; cada bloque debe devolver 0 filas.
- `01_schema.sql` ya incluye `productos.precio`, `productos.activo`,
  `lotes.anulado`, las columnas de auditoría de RF13 y el `ck_transacciones_origen`
  actualizado. Si tu base venía de una versión anterior, aplica una sola vez
  las migraciones `05_migracion_pos.sql`, `06_migracion_productos_activo.sql`
  y `07_migracion_lotes_anulado.sql`; para RF13 ejecuta tambien
  `08_migracion_auditoria.sql` con `-I`, luego
  `09_migracion_ajuste_origen.sql` y `15_migracion_despacho_salida.sql`,
  antes de dejar el estado limpio.

> **Aviso:** `14_estado_inicial_limpio.sql` y `02_seed.sql` borran todos los
> datos actuales. Usa `14` para empezar de cero y `02` solo si quieres cargar
> la demostración. No los ejecutes sobre información que quieras conservar.

Comprobar que quedó bien:

```bat
sqlcmd -S .\SQLEXPRESS -E -C -d SALCI -Q "SELECT COUNT(*) AS tablas FROM sys.tables"
```

Debe devolver 12.

Para probar los tres CRUD (productos, 1:N y N:N) sin dejar datos de prueba:

```bat
sqlcmd -S .\SQLEXPRESS -E -C -b -f 65001 -i db\13_crud_demostracion.sql
```

El script imprime cada `CREATE`/`UPDATE`/`DELETE` y termina con `ROLLBACK`.

---

## 4. Publicar el prototipo

### Opción A — Apache de XAMPP

Crear una unión de directorios (una sola vez):

```bat
mklink /J "C:\xampp\htdocs\salci" "C:\ruta\completa\SALCI-2\app"
```

La unión debe apuntar a la carpeta `app` de **tu** copia del repositorio, por
ejemplo `C:\ruta\completa\SALCI-2\app`.

Iniciar Apache desde el panel de XAMPP y abrir:

```
http://localhost/salci/login.php
```

### Opción B — servidor embebido de PHP

```bat
C:\xampp\php\php.exe -S 127.0.0.1:8080 -t app
```

Abrir `http://127.0.0.1:8080/login.php`.

---

## 5. Entrar al sistema

| Usuario | Rol | Clave |
|---|---|---|
| `gerson.admin.chillan` | ADMIN (Chillán) | `445583749` |

La base limpia no trae otros usuarios. Crea los OPERADOR desde **Usuarios** y
asígnales una sucursal. Los usuarios `admin`, `supervisor` y `cajero.*` con
clave `Salci2026!` solo aparecen si ejecutas la semilla opcional `02_seed.sql`.

Antes de entrar, cada compañero debe crear su propia configuración local:

```powershell
powershell -ExecutionPolicy Bypass -File setup_local.ps1
# Si tu instancia/base es distinta:
powershell -ExecutionPolicy Bypass -File setup_local.ps1 -Dsn 'sqlsrv:Server=.\SQLEXPRESS01;Database=SALCI;TrustServerCertificate=1'
```

El script genera `app/config.local.php` con un `JWT_SECRET` propio y no pisa un
archivo existente. Ese archivo **no** se sube a Git ni se comparte: contiene la
clave de firma (y, si la agregaste, la API key de Resend). Si no existe, la web
muestra *“Falta una clave JWT_SECRET válida en app/config.local.php”*. Para
autenticación SQL distinta de Windows, abre el archivo creado y descomenta
`DB_USER` / `DB_PASS`. Esa clave cubre el RNF03 junto con el hash SHA-256 con
sal de las contraseñas.

Con Apache iniciado se puede comprobar el RNF04 sin iniciar sesión:

```
http://localhost/salci/health.php
```

Devuelve JSON con `"status": "ok"` y el nombre de la base. Si SQL Server no
responde, devuelve HTTP 503. La cabecera `X-Response-Time-Ms` (RNF01) está en
**todas** las respuestas; se ve con `curl -I http://localhost/salci/login.php`.
El detalle completo de los seis RNF está en [`rnf.md`](rnf.md).

---

## 6. Trabajo en equipo

Reglas para que la base no se desincronice:

1. **La fuente de verdad es `db/01_schema.sql`.** Si cambias una tabla, cambia
   el script y haz commit. No modifiques la base "a mano" y dejes el script
   atrás: el resto no recibe el cambio. Después de un `git pull`, si aparecen
   scripts `05_*` a `15_*`, ejecútalos una vez en tu base local.
2. **Los datos no se versionan.** Cada uno carga `14_estado_inicial_limpio.sql`
   cuando necesita volver a cero.
3. **Antes de presentar**, ejecutar `14_estado_inicial_limpio.sql` para que
   todos vean el mismo estado limpio. Si la pauta pide datos de ejemplo,
   ejecutar `02_seed.sql` de forma consciente.
4. **No subir respaldos ni credenciales.** `.gitignore` ya excluye `*.bak`,
   logs y `config.local.php`.

Flujo normal:

```bash
git pull
# ... cambios ...
git add .
git commit -m "descripción"
git push
```

### ¿Y si queremos una sola base para todo el equipo?

Es posible, pero no es necesario para la entrega. Se necesita:

1. Un PC que actúe como servidor con SQL Server.
2. Habilitar TCP/IP en *SQL Server Configuration Manager* (puerto 1433).
3. Crear un login SQL para la aplicación (no usar `sa`).
4. Permitir el puerto en el firewall.
5. Cambiar el DSN en `config.local.php` de cada equipo:

```php
define('DB_DSN', 'sqlsrv:Server=192.168.1.50,1433;Database=SALCI;TrustServerCertificate=1');
define('DB_USER', 'salci_app');
define('DB_PASS', '...');
```

Ventaja: todos ven los mismos datos en vivo.
Desventaja: si el servidor se apaga o la red falla, nadie puede trabajar, y
dos personas editando a la vez pueden pisarse.

Para la evaluación local, la opción recomendada es **cada uno con su base**.

---

## 7. Problemas comunes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `Falta una clave JWT_SECRET válida` | Falta `app/config.local.php` o quedó con `PEG-AQUI...` | Ejecutar `setup_local.ps1`; si el archivo ya existe con el marcador, borrarlo y volver a ejecutar |
| HTTP 500 al entrar | No conecta a SQL Server | Revisar `DB_DSN` y que el servicio esté iniciado |
| `Error Locating Server/Instance Specified` | El nombre de instancia no coincide | Ejecuta `verificar_rnf.ps1` sin parámetros para detectarla, o pasa `-ServerInstance` correcto |
| `Cannot open database "..."` | Falta crear/cargar la base | Ejecuta las migraciones 05–15 y `14_estado_inicial_limpio.sql` con tu nombre de base (§0) |
| "Tu acceso expiró (24 h)" | Venció el JWT | Entrar de nuevo; es el comportamiento esperado de RF05 |
| `An invalid keyword 'CharacterSet'` | DSN con `CharacterSet` | Quitarlo: `pdo_sqlsrv` usa UTF-8 por defecto |
| `Login failed for user` | Autenticación | Usar Windows (`DB_USER = null`) o crear login SQL |
| `Cannot open database "SALCI"` | Falta ejecutar los scripts | Ejecutar `01_schema.sql`, `12_eliminar_producto.sql` y `14_estado_inicial_limpio.sql` |
| Apache no inicia | Puerto 80 ocupado | Detener el otro proceso o usar el servidor embebido |
| La página sale sin estilos | Unión mal creada | Revisar `C:\xampp\htdocs\salci\assets\style.css` |

---

## 8. Respaldo

El respaldo no se guarda en Git. Genera el `.bak` en la carpeta por defecto de
tu instancia; si tu base no se llama `SALCI`, reemplaza ese token en una copia
temporal (ver README §8):

```powershell
sqlcmd -S .\SQLEXPRESS -E -C -b -f 65001 -i db\04_backup.sql
```

Para restaurar, descomenta el bloque final de `db/04_backup.sql` con tu nombre
de base. No copies rutas `MSSQL17...` de otro equipo: la ruta se obtiene con
`SERVERPROPERTY('InstanceDefaultBackupPath')`.
