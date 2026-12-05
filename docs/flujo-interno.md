# Flujo interno de SALCI

Este documento explica qué ocurre entre una acción de la interfaz y las tablas
de SQL Server. Sirve para defender el prototipo y para revisar que una salida de
stock siempre deje rastro en el kardex.

## 1. Ciclo de una petición

1. Apache recibe el archivo PHP de `app/`.
2. `config.php` carga la conexión PDO y `auth.php` valida el JWT de la sesión.
3. La página consulta o escribe mediante `operaciones.php`.
4. Las escrituras que tocan varias tablas pasan por `op_tx()`:
   - activa `SET XACT_ABORT ON`;
   - abre una transacción;
   - ejecuta la función;
   - hace `COMMIT` y recién después envía las alertas RF02 en cola;
   - ante cualquier error hace `ROLLBACK` y limpia la cola.

## 2. Fuente de verdad del stock

- `inventario(producto_id, sucursal_id, stock)` es el saldo operativo.
- `transacciones` es el kardex inmutable: una fila por movimiento.
- `transacciones.stock_resultante` guarda el saldo después de ese movimiento.
- `transacciones.cantidad` siempre es positiva; la dirección se deduce del
  `tipo` y de `stock_resultante`.

`op_mover_stock()` es el punto central para ingresos, salidas, ajustes y
transferencias. Dentro de la transacción:

1. bloquea la fila de `inventario` con `UPDLOCK`;
2. valida que el saldo no quede negativo;
3. actualiza `inventario.stock`;
4. inserta la fila en `transacciones` con el saldo resultante;
5. si el saldo queda bajo el mínimo, encola una alerta RF02.

El POS tiene su propia escritura inline por rendimiento, pero hace el mismo
efecto: descuenta `inventario`, inserta `SALIDA` y evalúa la alerta.

## 3. Tipos de movimiento

| Tipo | Efecto en stock | Documento de origen |
|---|---|---|
| `INGRESO` | suma | lote opcional |
| `SALIDA` | resta | `venta_detalle_id` obligatorio |
| `DESPACHO_SALIDA` | resta | sin lote ni detalle |
| `TRANSFERENCIA_SALIDA` | resta en origen | `grupo_id` compartido |
| `TRANSFERENCIA_INGRESO` | suma en destino | `grupo_id` compartido |
| `AJUSTE` | resta si revierte un lote; suma si revierte una venta | `lote_id` o `venta_detalle_id` |

En Reportes, el kardex agrega la columna **Movimiento** con el signo:
negativo para salidas y positivo para entradas. Así una transferencia se lee
como `-5` en origen y `+5` en destino, y un despacho sin venta como `-N`.

## 4. Despacho sin venta

1. `despacho_guardar.php` valida producto, sucursal, comprador, destino y
   cantidad.
2. Valida que exista inventario y que el saldo alcance para la cantidad
   solicitada.
3. Inserta el despacho en `PENDIENTE`.
4. `despacho_estado.php` bloquea la fila del despacho con `UPDLOCK`.
5. Al pasar a `COMPLETADO`, llama a `op_mover_stock()` con cantidad negativa y
   tipo `DESPACHO_SALIDA`.
6. El stock baja y queda una fila `DESPACHO_SALIDA` en el kardex.

Si el stock no alcanza al completar, la transacción completa se revierte y el
despacho sigue en `EN_RUTA`; no queda un movimiento a medias.

## 5. Despacho con venta

La venta del POS ya descontó el stock al cobrar. Por eso el despacho con folio
**no vuelve a descontar**:

1. `despacho_guardar.php` bloquea la fila de `ventas` y calcula:
   - unidades vendidas del producto;
   - unidades ya comprometidas en despachos no cancelados.
2. Rechaza la solicitud si la suma superaría lo vendido.
3. `despacho_estado.php` repite la validación al completar, excluyendo el
   despacho actual, y verifica que la venta siga `COMPLETADA`.
4. El despacho cambia de estado, pero no crea otro movimiento de stock.

La pantalla de Despachos muestra “Venta #N · stock ya descontado” para que la
diferencia con una salida de almacén sea visible.

## 6. Transferencia entre sucursales

`transferencia_guardar.php` trabaja dentro de una sola transacción:

1. valida producto y sucursales activas;
2. exige origen distinto de destino;
3. llama a `op_mover_stock()` en origen con cantidad negativa:
   `TRANSFERENCIA_SALIDA`;
4. asegura la fila de inventario en destino y llama a `op_mover_stock()` con
   cantidad positiva: `TRANSFERENCIA_INGRESO`;
5. ambos asientos comparten el mismo `grupo_id`.

El stock total del producto no cambia; cambia el saldo por sucursal. Si falla
cualquiera de los dos asientos, el `ROLLBACK` deja ambas sucursales como estaban.

## 7. Verificación

Para comprobar que inventario y kardex siguen cuadrados:

```bat
sqlcmd -S .\SQLEXPRESS -E -C -f 65001 -i db\16_verificacion_movimientos.sql
```

El script revisa:

- inventario contra el último `stock_resultante`;
- inventario contra la suma firmada de todos los movimientos;
- que cada transferencia tenga exactamente una salida y un ingreso;
- que los tipos de movimiento tengan el documento correcto.

Cada bloque debe devolver 0 filas.
