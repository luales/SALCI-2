USE SALCI;
GO
SET NOCOUNT ON;
SET XACT_ABORT ON;
SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
GO

/* =====================================================================
   PROYECTO SALCI - Migracion 14: estado inicial limpio
   ---------------------------------------------------------------------
   Deja el sistema SIN datos de prueba:
     - 1 sucursal: Chillán
     - 1 usuario ADMIN: gerson.admin.chillan
     - 0 productos, inventario, proveedores, compradores, lotes,
       ventas, detalles, movimientos, despachos y alertas.

   El password se guarda con el mismo formato del prototipo:
     SHA-256( salt_binario || password_utf8 ) en hexadecimal.

   ADVERTENCIA: borra todos los datos actuales de SALCI.
   Ejecutar:
     sqlcmd -S .\SQLEXPRESS -E -C -b -f 65001 -i db\14_estado_inicial_limpio.sql
   ===================================================================== */

BEGIN TRY
    BEGIN TRANSACTION;

    /* Hijos primero, padres después. */
    DELETE FROM dbo.transacciones;
    DELETE FROM dbo.registro_alertas;
    DELETE FROM dbo.despachos_pendientes;
    DELETE FROM dbo.venta_detalle;
    DELETE FROM dbo.ventas;
    DELETE FROM dbo.lotes;
    DELETE FROM dbo.inventario;
    DELETE FROM dbo.compradores;
    DELETE FROM dbo.proveedores;
    DELETE FROM dbo.productos;
    DELETE FROM dbo.usuarios;
    DELETE FROM dbo.sucursales;

    /* Reiniciar contadores para que el primer registro de cada tabla sea 1. */
    DBCC CHECKIDENT ('dbo.transacciones',        RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.registro_alertas',     RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.despachos_pendientes', RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.venta_detalle',        RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.ventas',               RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.lotes',                RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.inventario',           RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.compradores',          RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.proveedores',          RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.productos',            RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.usuarios',             RESEED, 0) WITH NO_INFOMSGS;
    DBCC CHECKIDENT ('dbo.sucursales',           RESEED, 0) WITH NO_INFOMSGS;

    INSERT INTO dbo.sucursales (nombre, direccion, activa, created_by)
    VALUES (N'Chillán', NULL, 1, 'inicial');

    DECLARE @sucursal_id INT = SCOPE_IDENTITY();

    INSERT INTO dbo.usuarios
        (username, password_hash, salt, rol, sucursal_id, activo, created_by)
    VALUES
        (N'gerson.admin.chillan',
         '0d2aaac2693cd0719d4e882a7393e665e6686c574d145340f7b329546508ec53',
         '7e1a486cccd8acb1efeb217738cfe4f5',
         'ADMIN', @sucursal_id, 1, 'inicial');

    COMMIT TRANSACTION;

    PRINT 'Estado inicial limpio aplicado.';
    PRINT 'Usuario ADMIN: gerson.admin.chillan';
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;
    PRINT 'ERROR al dejar el estado inicial: ' + ERROR_MESSAGE();
    THROW;
END CATCH
GO

/* Evidencia: todo debe quedar en 0, salvo 1 sucursal y 1 usuario. */
SELECT 'sucursales' AS tabla, COUNT(*) AS filas FROM dbo.sucursales
UNION ALL SELECT 'usuarios', COUNT(*) FROM dbo.usuarios
UNION ALL SELECT 'productos', COUNT(*) FROM dbo.productos
UNION ALL SELECT 'inventario', COUNT(*) FROM dbo.inventario
UNION ALL SELECT 'proveedores', COUNT(*) FROM dbo.proveedores
UNION ALL SELECT 'compradores', COUNT(*) FROM dbo.compradores
UNION ALL SELECT 'lotes', COUNT(*) FROM dbo.lotes
UNION ALL SELECT 'ventas', COUNT(*) FROM dbo.ventas
UNION ALL SELECT 'venta_detalle', COUNT(*) FROM dbo.venta_detalle
UNION ALL SELECT 'transacciones', COUNT(*) FROM dbo.transacciones
UNION ALL SELECT 'despachos_pendientes', COUNT(*) FROM dbo.despachos_pendientes
UNION ALL SELECT 'registro_alertas', COUNT(*) FROM dbo.registro_alertas;
GO
