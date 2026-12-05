# Mapa real de los módulos del menú SALCI

Este archivo responde a: **¿qué hace cada pantalla y dónde se repiten funciones?**  
Se basa en el código de `app/`, no solo en el README.

> Aclaración: las **alertas de stock son RF02** (`registro_alertas`).  
> **RF13** es la auditoría `updated_at/updated_by` (triggers `AFTER UPDATE`), no las alertas.

---

## 1. Qué hace cada módulo

| Módulo | Qué hace realmente | Tablas / operaciones | Rol | Movimiento/alerta |
|---|---|---|---|---|
| **Panel** (`index.php`) | Resumen: total productos, stock crítico, despachos pendientes, estado de BD/JWT y Top 5 de ventas. No escribe nada. | SELECT `productos`, `inventario`, `despachos_pendientes`, `ventas` | Ambos; OPERADOR ve su sucursal | Ninguno |
| **Punto de venta** (`pos.php`) | Arma carrito, elige comprador, **cobra** y genera ticket; permite nuevo comprador desde el mismo flujo. **Es el único lugar que crea ventas.** | INSERT `ventas`, `venta_detalle`, `transacciones` (`SALIDA`); UPDATE `inventario`; INSERT `registro_alertas` | Ambos; ADMIN elige sede, OPERADOR fija la suya | `SALIDA` por línea + RF02 si queda bajo mínimo. TX manual, no usa `op_mover_stock()` |
| **Reportes** (`reportes.php`) | Indicadores, Top 5, alertas sin leer, stock en vivo con semáforo, informes 1:N y N:N, kardex y descargas CSV. | Solo SELECT vía `reportes_lib.php` / `export_csv.php` | Ambos; ADMIN puede ver “Todas” | Ninguno; solo lee kardex y alertas |
| **Productos** (`productos.php`) | Catálogo con stock por sede y total; alta, edición, borrado físico y “Registrar ingreso” (atajo a Ingresos). | INSERT/UPDATE `productos`; INSERT `inventario` en 0 por sede; DELETE vía `sp_producto_eliminar` | Consulta ambos; escribir es ADMIN | No crea kardex; el SP sí borra kardex, lotes, ventas, despachos y alertas del producto |
| **Ingresos** (`ingresos.php`) | Da entrada de stock creando un **lote** con producto, proveedor opcional, cantidad y fecha; edita lote y lo anula. | INSERT/UPDATE `lotes`; vía `op_mover_stock()`: UPDATE `inventario` + INSERT `transacciones` | Crear: ambos. Editar/anular: ADMIN | `INGRESO` (+) y `AJUSTE` (-) al anular; RF02 |
| **Proveedores** (`proveedores.php`) | ABM con baja lógica; muestra lotes y unidades por proveedor. | INSERT/UPDATE `proveedores`; UPDATE `activo` | Listar: ambos. Escribir: ADMIN | Ninguno |
| **Compradores** (`compradores.php`) | Alta de compradores y contadores de ventas/despachos. No hay edición ni baja. | INSERT `compradores`; SELECT `ventas`, `despachos_pendientes` | Ambos | Ninguno |
| **Despachos** (`despachos.php`) | Solicita despacho, lo pasa a `EN_RUTA`, `COMPLETADO` o `CANCELADO`. Puede llevar folio de venta. | INSERT/UPDATE `despachos_pendientes`; si se completa **sin venta**, `op_mover_stock()` | Ambos; ADMIN elige sede | `DESPACHO_SALIDA` (-) solo al completar sin `venta_id`; RF02 |
| **Transferencias** (`transferencias.php`) | Mueve stock entre sedes con dos asientos unidos por `grupo_id`. | UPDATE `inventario` (origen −/destino +); 2 INSERT `transacciones` | Ambos; OPERADOR solo fija origen | `TRANSFERENCIA_SALIDA` + `TRANSFERENCIA_INGRESO`; RF02 |
| **Ventas** (`ventas.php`) | Consulta ventas con filtro de sede, ve ticket y **anula** (devuelve stock). El alta no está aquí: viene del POS. | SELECT `ventas`; anulación INSERT `transacciones` (`AJUSTE`), UPDATE `inventario`, `ventas`, `despachos_pendientes` | Menú ADMIN-only, pero `ventas.php` **no valida rol**; anular sí es ADMIN | `AJUSTE` (+) por línea; RF02 |
| **Usuarios** (`usuarios.php`) | Alta/edición con hash propio, baja/reactivación lógica y protección del último ADMIN. | INSERT/UPDATE `usuarios`; UPDATE `activo` | ADMIN estricto | Ninguno |
| **Sucursales** (`sucursales.php`) | Alta/edición, activar/deshabilitar y **eliminación física solo si no hay dependencias**. | INSERT/UPDATE `sucursales`; DELETE condicionado | ADMIN estricto | Ninguno; define la dimensión que filtra todos los módulos |

---

## 2. Dónde se repiten o se confunden funciones

1. **Ventas tiene 4 dueños distintos.** Alta en POS; lectura en Ventas, Ticket, Reportes, Panel y Compradores; anulación en `venta_anular.php`; y `sp_producto_eliminar` **borra** ventas enteras al eliminar un producto. Es el solapamiento más fuerte.

2. **Dos formas de mover stock.** `op_mover_stock()` (Ingresos, anulación de lote, anulación de venta, despachos, transferencias) vs. el UPDATE + INSERT inline del POS. Hacen lo mismo pero con código distinto.

3. **Dos formas de generar alertas RF02.** `op_alerta_si_critico()` en `operaciones.php` vs. el bloque inline en `pos.php`. Además, la UI solo filtra `leida = 0` en Reportes, pero nunca marca alertas como leídas.

4. **Dos dashboards.** Panel calcula sus propios indicadores; Reportes usa `indicadores_informe()`. Solo el Top 5 está compartido.

5. **Tres resolutores de sucursal.** `op_contexto_sucursal()`, `informes_contexto()` y el código inline del POS interpretan distinto `?sucursal_id=` (primera sede / todas / primera activa).

6. **Catálogo de productos consultado en 5 sitios.** Productos, POS, Ingresos, Despachos y Transferencias. Productos no filtra `activo = 1`; los otros sí.

7. **Proveedores se gestionan en un módulo pero se usan en otros tres:** Ingresos (selector), Reportes (CSV 1:N) y el script de demostración SQL.

8. **Compradores se crean desde 3 entradas distintas** (`compradores.php`, POS y Despachos) mediante el parámetro `volver`; a diferencia de proveedores/usuarios/sucursales, no tiene baja lógica ni edición.

9. **Despachos tiene dos escritores de estado:** `despacho_estado.php` y `venta_anular.php` (que los cancela al anular la venta). Solo el primero descuenta stock, y solo si no hay venta asociada; en ese caso registra `DESPACHO_SALIDA`.

10. **RF13 vs RF02 se nombran mal en algunos comentarios.** RF13 = auditoría; RF02 = alertas de stock. Los triggers de RF13 se disparan en casi todos los módulos que escriben `updated_*`.

11. **Menú ADMIN-only ≠ servidor ADMIN-only.** Ventas está oculto en el menú para OPERADOR, pero `ventas.php` no verifica `op_admin()`. En Proveedores pasa lo contrario: el OPERADOR ve “Ver”, pero el formulario de edición solo se renderiza para ADMIN.

12. **CSV de ventas inconsistente.** `csv_informe('ventas')` no filtra `estado`, por lo que incluye ventas `ANULADA`; los indicadores y el Top 5 sí las excluyen.

---

## 3. Resumen para defender

- **CRUD 1 (tabla 1):** Productos.
- **CRUD 1:N (tabla 2):** Proveedores → Ingresos/lotes → Sucursales/inventario.
- **CRUD N:N (transacciones):** POS crea la venta; Ventas la consulta/anula; Reportes la informa.
- **Kardex y alertas:** Ingresos, POS, Despachos, Transferencias y Ventas (anulación) escriben `transacciones` y pueden disparar RF02.
- **Configuración global:** Usuarios y Sucursales definen quién ve qué.
