USE SALCI;
GO
SET ANSI_NULLS ON;
GO
SET QUOTED_IDENTIFIER ON;
GO

/* =====================================================================
   PROYECTO SALCI - Migracion 12: CRUD real de la tabla 1 (productos)
   ---------------------------------------------------------------------
   La interfaz ya no usa "dar de baja" (activo = 0). El ADMIN puede
   CREAR, LEER, ACTUALIZAR y BORRAR un producto del catalogo y del
   inventario. Como el producto tiene FK en inventario, lotes,
   venta_detalle, transacciones, despachos y alertas, el borrado se hace
   en una sola transaccion y en orden de dependencias.

   Antes de borrar el producto se limpia su historial:
     1) se desvinculan despachos de OTRAS productos que apuntaban a una
        venta que se va a eliminar (venta_id es nullable);
     2) se borran movimientos del producto o ligados a sus lotes/detalles;
     3) se borran alertas, despachos, detalle de venta, lotes e inventario;
     4) se eliminan las ventas que se quedaron sin lineas;
     5) se recalculan subtotal/IVA/total de las ventas que siguen vivas;
     6) se borra el producto.

   El script es idempotente (CREATE OR ALTER) y se puede volver a ejecutar.
   Si tu base no se llama SALCI, reemplaza el token en una copia temporal.

   Ejecutar:
     sqlcmd -S .\SQLEXPRESS -E -C -b -f 65001 -i db\12_eliminar_producto.sql
   ===================================================================== */

CREATE OR ALTER PROCEDURE dbo.sp_producto_eliminar
    @producto_id INT,
    @usuario     NVARCHAR(50)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    BEGIN TRY
        BEGIN TRANSACTION;

        IF NOT EXISTS (SELECT 1 FROM dbo.productos WHERE id = @producto_id)
            THROW 50001, 'El producto no existe.', 1;

        /* Ventas que van a perder alguna linea. Se guardan antes de borrar. */
        DECLARE @ventas_afectadas TABLE (venta_id INT NOT NULL PRIMARY KEY);
        INSERT INTO @ventas_afectadas (venta_id)
        SELECT DISTINCT venta_id
          FROM dbo.venta_detalle
         WHERE producto_id = @producto_id;

        /* Evita FK de despachos ajenos hacia ventas que se eliminaran. */
        UPDATE d
           SET venta_id = NULL
          FROM dbo.despachos_pendientes d
         INNER JOIN @ventas_afectadas a ON a.venta_id = d.venta_id;

        /* El kardex se limpia antes que lotes y detalle (FK). */
        DELETE t
          FROM dbo.transacciones t
         WHERE t.producto_id = @producto_id
            OR t.lote_id IN (SELECT id FROM dbo.lotes WHERE producto_id = @producto_id)
            OR t.venta_detalle_id IN (SELECT id FROM dbo.venta_detalle WHERE producto_id = @producto_id);

        DELETE FROM dbo.registro_alertas      WHERE producto_id = @producto_id;
        DELETE FROM dbo.despachos_pendientes  WHERE producto_id = @producto_id;
        DELETE FROM dbo.venta_detalle         WHERE producto_id = @producto_id;
        DELETE FROM dbo.lotes                 WHERE producto_id = @producto_id;
        DELETE FROM dbo.inventario            WHERE producto_id = @producto_id;

        /* Si una venta solo tenia este producto, deja de existir. */
        DELETE v
          FROM dbo.ventas v
         INNER JOIN @ventas_afectadas a ON a.venta_id = v.id
         WHERE NOT EXISTS (
               SELECT 1 FROM dbo.venta_detalle d WHERE d.venta_id = v.id
         );

        /* Las demas ventas se dejan con sus totales recalculados. */
        UPDATE v
           SET subtotal   = x.sub,
               iva        = ROUND(x.sub * 0.19, 2),
               total      = x.sub + ROUND(x.sub * 0.19, 2),
               updated_at = SYSDATETIME(),
               updated_by = @usuario
          FROM dbo.ventas v
         INNER JOIN @ventas_afectadas a ON a.venta_id = v.id
         INNER JOIN (
               SELECT venta_id, SUM(subtotal) AS sub
                 FROM dbo.venta_detalle
                GROUP BY venta_id
         ) x ON x.venta_id = v.id;

        DELETE FROM dbo.productos WHERE id = @producto_id;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END
GO

PRINT 'Migracion 12 aplicada: sp_producto_eliminar (borrado fisico del CRUD de productos).';
GO
