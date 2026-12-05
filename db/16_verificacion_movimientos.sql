USE SALCI;
GO
SET NOCOUNT ON;
SET QUOTED_IDENTIFIER ON;
GO

/* ---------------------------------------------------------------------
   Verificacion 16: conciliacion entre inventario, kardex y
   transferencias. No modifica datos.

   Cada consulta debe devolver 0 filas. Si aparece una fila, ese
   producto/sucursal o ese grupo de transferencia quedo descuadrado.
   --------------------------------------------------------------------- */

PRINT '1) Inventario vs ultimo stock_resultante del kardex';
;WITH ultimo AS (
    SELECT t.producto_id,
           t.sucursal_id,
           t.stock_resultante,
           ROW_NUMBER() OVER (
               PARTITION BY t.producto_id, t.sucursal_id
               ORDER BY t.id DESC
           ) AS rn
    FROM transacciones t
)
SELECT i.producto_id,
       i.sucursal_id,
       i.stock                    AS stock_inventario,
       u.stock_resultante         AS ultimo_kardex
FROM inventario i
LEFT JOIN ultimo u
       ON u.producto_id = i.producto_id
      AND u.sucursal_id = i.sucursal_id
      AND u.rn = 1
WHERE u.stock_resultante IS NOT NULL
  AND i.stock <> u.stock_resultante
ORDER BY i.producto_id, i.sucursal_id;
GO

PRINT '2) Inventario vs suma firmada de todos los movimientos';
;WITH delta AS (
    SELECT t.producto_id,
           t.sucursal_id,
           SUM(CASE
                   WHEN t.tipo IN ('INGRESO','TRANSFERENCIA_INGRESO') THEN t.cantidad
                   WHEN t.tipo IN ('SALIDA','DESPACHO_SALIDA','TRANSFERENCIA_SALIDA') THEN -t.cantidad
                   WHEN t.tipo = 'AJUSTE' AND t.lote_id IS NOT NULL THEN -t.cantidad
                   WHEN t.tipo = 'AJUSTE' AND t.venta_detalle_id IS NOT NULL THEN t.cantidad
                   WHEN t.tipo = 'AJUSTE' THEN -t.cantidad
                   ELSE t.cantidad
               END) AS saldo
    FROM transacciones t
    GROUP BY t.producto_id, t.sucursal_id
)
SELECT i.producto_id,
       i.sucursal_id,
       i.stock                    AS stock_inventario,
       ISNULL(d.saldo, 0)         AS saldo_kardex
FROM inventario i
LEFT JOIN delta d
       ON d.producto_id = i.producto_id
      AND d.sucursal_id = i.sucursal_id
WHERE i.stock <> ISNULL(d.saldo, 0)
ORDER BY i.producto_id, i.sucursal_id;
GO

PRINT '3) Transferencias sin pareja o con datos descuadrados';
;WITH grupos AS (
    SELECT t.grupo_id,
           COUNT(*)                                                         AS filas,
           SUM(CASE WHEN t.tipo = 'TRANSFERENCIA_SALIDA'  THEN 1 ELSE 0 END) AS salidas,
           SUM(CASE WHEN t.tipo = 'TRANSFERENCIA_INGRESO' THEN 1 ELSE 0 END) AS ingresos,
           COUNT(DISTINCT t.producto_id)                                     AS productos,
           COUNT(DISTINCT t.cantidad)                                        AS cantidades,
           COUNT(DISTINCT t.sucursal_id)                                     AS sucursales
    FROM transacciones t
    WHERE t.grupo_id IS NOT NULL
    GROUP BY t.grupo_id
)
SELECT g.*
FROM grupos g
WHERE g.filas <> 2
   OR g.salidas <> 1
   OR g.ingresos <> 1
   OR g.productos <> 1
   OR g.cantidades <> 1
   OR g.sucursales <> 2;
GO

PRINT '4) Tipos de movimiento con documento incompatible';
SELECT t.id,
       t.tipo,
       t.lote_id,
       t.venta_detalle_id,
       t.grupo_id
FROM transacciones t
WHERE (t.tipo = 'DESPACHO_SALIDA'
       AND (t.lote_id IS NOT NULL OR t.venta_detalle_id IS NOT NULL OR t.grupo_id IS NOT NULL))
   OR (t.tipo = 'SALIDA' AND t.venta_detalle_id IS NULL)
   OR (t.tipo = 'INGRESO' AND t.venta_detalle_id IS NOT NULL);
GO

PRINT 'Verificacion 16 terminada. Cada bloque debe devolver 0 filas.';
GO
