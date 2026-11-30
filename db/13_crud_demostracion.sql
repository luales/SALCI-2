USE SALCI;
GO
SET NOCOUNT ON;
SET XACT_ABORT ON;
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
SET ANSI_PADDING ON;
SET ANSI_WARNINGS ON;
SET ARITHABORT ON;
SET CONCAT_NULL_YIELDS_NULL ON;
SET NUMERIC_ROUNDABORT OFF;
GO

/* =====================================================================
   PROYECTO SALCI - Migracion 13: demostracion y verificacion de CRUD
   ---------------------------------------------------------------------
   Prueba las tres operaciones que pide la pauta:
     1) CRUD 1       -> productos
     2) CRUD 1:N     -> proveedores -> lotes
     3) CRUD N:N     -> ventas <-> productos (venta_detalle)

   Cada bloque hace INSERT, SELECT, UPDATE y DELETE. Todo ocurre dentro
   de una transaccion y termina con ROLLBACK, por lo que la base queda
   exactamente como estaba. Funciona sobre la base limpia (db/14) porque
   crea sus propios productos de prueba y no depende de la semilla.

   Requiere haber aplicado db/12_eliminar_producto.sql.
   Ejecutar:
     sqlcmd -S .\SQLEXPRESS -E -C -b -f 65001 -i db\13_crud_demostracion.sql
   ===================================================================== */

IF OBJECT_ID('dbo.sp_producto_eliminar') IS NULL
BEGIN
    RAISERROR('Falta db/12_eliminar_producto.sql: no existe dbo.sp_producto_eliminar.', 16, 1);
    RETURN;
END;
GO

DECLARE @stamp  VARCHAR(14) = CONVERT(VARCHAR(8), SYSDATETIME(), 112)
                            + REPLACE(CONVERT(VARCHAR(8), SYSDATETIME(), 108), ':', '');
DECLARE @sku    NVARCHAR(30) = N'CRUD-DEMO-' + @stamp;
DECLARE @rut    NVARCHAR(12) = N'99.' + RIGHT(@stamp, 6) + N'-K';
DECLARE @prod_id INT, @prod2 INT, @prod3 INT;
DECLARE @prov_id INT, @lote_id INT, @venta_id INT, @linea1 INT, @linea2 INT;

DECLARE @sucursal_id INT = (SELECT TOP 1 id FROM sucursales WHERE activa = 1 ORDER BY id);
DECLARE @usuario_id INT = (SELECT TOP 1 id FROM usuarios WHERE rol = 'ADMIN' AND activo = 1 ORDER BY id);
DECLARE @precio2 DECIMAL(12,2) = 1500;
DECLARE @precio3 DECIMAL(12,2) = 2500;

BEGIN TRY
    IF @usuario_id IS NULL OR @sucursal_id IS NULL
        THROW 50010, 'Falta el usuario admin o una sucursal activa: ejecuta db/14_estado_inicial_limpio.sql antes.', 1;

    BEGIN TRANSACTION;

    PRINT '=== CRUD 1: productos (tabla 1) ===';

    INSERT INTO dbo.productos (sku, nombre, precio, stock_minimo, created_by)
    VALUES (@sku, N'Producto demo CRUD', 1000, 1, 'demo-crud');
    SET @prod_id = SCOPE_IDENTITY();

    INSERT INTO dbo.inventario (producto_id, sucursal_id, stock, created_by, updated_by)
    SELECT @prod_id, id, 0, 'demo-crud', 'demo-crud'
      FROM dbo.sucursales
     WHERE activa = 1;

    PRINT '  CREATE producto id=' + CAST(@prod_id AS VARCHAR(12));
    SELECT id, sku, nombre, precio, stock_minimo
      FROM dbo.productos
     WHERE id = @prod_id;

    UPDATE dbo.productos
       SET nombre = N'Producto demo CRUD editado',
           precio = 2000,
           updated_by = 'demo-crud'
     WHERE id = @prod_id;

    PRINT '  UPDATE producto id=' + CAST(@prod_id AS VARCHAR(12));
    SELECT id, sku, nombre, precio
      FROM dbo.productos
     WHERE id = @prod_id;

    EXEC dbo.sp_producto_eliminar @producto_id = @prod_id, @usuario = 'demo-crud';

    IF EXISTS (SELECT 1 FROM dbo.productos WHERE id = @prod_id)
        THROW 50011, 'El DELETE fisico del producto no funciono.', 1;

    PRINT '  DELETE producto OK (borrado fisico)';

    /* Productos propios para 1:N y N:N: no dependemos de la semilla. */
    INSERT INTO dbo.productos (sku, nombre, precio, stock_minimo, created_by)
    VALUES (N'CRUD-DEMO-N-' + @stamp, N'Producto demo 1:N', @precio2, 1, 'demo-crud');
    SET @prod2 = SCOPE_IDENTITY();

    INSERT INTO dbo.productos (sku, nombre, precio, stock_minimo, created_by)
    VALUES (N'CRUD-DEMO-NN-' + @stamp, N'Producto demo N:N', @precio3, 1, 'demo-crud');
    SET @prod3 = SCOPE_IDENTITY();

    INSERT INTO dbo.inventario (producto_id, sucursal_id, stock, created_by, updated_by)
    SELECT @prod2, id, 0, 'demo-crud', 'demo-crud' FROM dbo.sucursales WHERE activa = 1
    UNION ALL
    SELECT @prod3, id, 0, 'demo-crud', 'demo-crud' FROM dbo.sucursales WHERE activa = 1;

    PRINT '=== CRUD 1:N: proveedores -> lotes (tabla 2) ===';

    INSERT INTO dbo.proveedores (rut, nombre, telefono, email, created_by)
    VALUES (@rut, N'Proveedor demo CRUD', '+56 9 0000 0000', 'demo@crud.cl', 'demo-crud');
    SET @prov_id = SCOPE_IDENTITY();

    INSERT INTO dbo.lotes (producto_id, proveedor_id, numero_lote, cantidad, sucursal_id, created_by)
    VALUES (@prod2, @prov_id, N'CRUD-LOTE-' + @stamp, 3, @sucursal_id, 'demo-crud');
    SET @lote_id = SCOPE_IDENTITY();

    PRINT '  CREATE lote id=' + CAST(@lote_id AS VARCHAR(12)) + ' con proveedor id=' + CAST(@prov_id AS VARCHAR(12));
    SELECT p.nombre AS proveedor, l.numero_lote, l.cantidad
      FROM dbo.proveedores p
      JOIN dbo.lotes l ON l.proveedor_id = p.id
     WHERE p.id = @prov_id;

    UPDATE dbo.lotes
       SET numero_lote = N'CRUD-LOTE-' + @stamp + N'-EDIT',
           cantidad = 4,
           updated_by = 'demo-crud'
     WHERE id = @lote_id;

    PRINT '  UPDATE lote id=' + CAST(@lote_id AS VARCHAR(12));
    SELECT p.nombre AS proveedor, l.numero_lote, l.cantidad
      FROM dbo.proveedores p
      JOIN dbo.lotes l ON l.proveedor_id = p.id
     WHERE p.id = @prov_id;

    DELETE FROM dbo.lotes WHERE id = @lote_id;
    DELETE FROM dbo.proveedores WHERE id = @prov_id;
    PRINT '  DELETE lote y proveedor OK';

    PRINT '=== CRUD N:N: ventas <-> productos (venta_detalle) ===';

    INSERT INTO dbo.ventas (sucursal_id, comprador_id, usuario_id, subtotal, iva, total, created_by)
    VALUES (@sucursal_id, NULL, @usuario_id, 0, 0, 0, 'demo-crud');
    SET @venta_id = SCOPE_IDENTITY();

    INSERT INTO dbo.venta_detalle (venta_id, producto_id, cantidad, precio_unitario, created_by)
    VALUES (@venta_id, @prod2, 1, @precio2, 'demo-crud');
    SET @linea1 = SCOPE_IDENTITY();

    INSERT INTO dbo.venta_detalle (venta_id, producto_id, cantidad, precio_unitario, created_by)
    VALUES (@venta_id, @prod3, 2, @precio3, 'demo-crud');
    SET @linea2 = SCOPE_IDENTITY();

    UPDATE v
       SET subtotal = x.sub,
           iva = ROUND(x.sub * 0.19, 2),
           total = x.sub + ROUND(x.sub * 0.19, 2),
           updated_by = 'demo-crud'
      FROM dbo.ventas v
      JOIN (SELECT venta_id, SUM(subtotal) AS sub
              FROM dbo.venta_detalle
             WHERE venta_id = @venta_id
             GROUP BY venta_id) x ON x.venta_id = v.id
     WHERE v.id = @venta_id;

    PRINT '  CREATE venta N:N id=' + CAST(@venta_id AS VARCHAR(12));
    SELECT v.id, p.sku, d.cantidad, d.precio_unitario, d.subtotal
      FROM dbo.ventas v
      JOIN dbo.venta_detalle d ON d.venta_id = v.id
      JOIN dbo.productos p ON p.id = d.producto_id
     WHERE v.id = @venta_id
     ORDER BY p.sku;

    UPDATE dbo.venta_detalle
       SET cantidad = 3,
           updated_by = 'demo-crud'
     WHERE id = @linea1;

    UPDATE v
       SET subtotal = x.sub,
           iva = ROUND(x.sub * 0.19, 2),
           total = x.sub + ROUND(x.sub * 0.19, 2),
           updated_by = 'demo-crud'
      FROM dbo.ventas v
      JOIN (SELECT venta_id, SUM(subtotal) AS sub
              FROM dbo.venta_detalle
             WHERE venta_id = @venta_id
             GROUP BY venta_id) x ON x.venta_id = v.id
     WHERE v.id = @venta_id;

    PRINT '  UPDATE linea N:N id=' + CAST(@linea1 AS VARCHAR(12));
    SELECT v.id, p.sku, d.cantidad, d.precio_unitario, d.subtotal
      FROM dbo.ventas v
      JOIN dbo.venta_detalle d ON d.venta_id = v.id
      JOIN dbo.productos p ON p.id = d.producto_id
     WHERE v.id = @venta_id
     ORDER BY p.sku;

    DELETE FROM dbo.venta_detalle WHERE id = @linea2;

    UPDATE v
       SET subtotal = x.sub,
           iva = ROUND(x.sub * 0.19, 2),
           total = x.sub + ROUND(x.sub * 0.19, 2),
           updated_by = 'demo-crud'
      FROM dbo.ventas v
      JOIN (SELECT venta_id, SUM(subtotal) AS sub
              FROM dbo.venta_detalle
             WHERE venta_id = @venta_id
             GROUP BY venta_id) x ON x.venta_id = v.id
     WHERE v.id = @venta_id;

    PRINT '  DELETE linea N:N id=' + CAST(@linea2 AS VARCHAR(12));
    SELECT v.id, p.sku, d.cantidad, d.precio_unitario, d.subtotal
      FROM dbo.ventas v
      JOIN dbo.venta_detalle d ON d.venta_id = v.id
      JOIN dbo.productos p ON p.id = d.producto_id
     WHERE v.id = @venta_id
     ORDER BY p.sku;

    DELETE FROM dbo.venta_detalle WHERE venta_id = @venta_id;
    DELETE FROM dbo.ventas WHERE id = @venta_id;
    PRINT '  DELETE venta N:N OK';

    ROLLBACK TRANSACTION;
    PRINT '=== CRUD 1, 1:N y N:N verificados. ROLLBACK: base sin cambios. ===';
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;
    PRINT 'ERROR EN LA DEMO CRUD: ' + ERROR_MESSAGE();
    THROW;
END CATCH
GO
