USE SALCI;
GO
SET QUOTED_IDENTIFIER ON;
GO

/* ---------------------------------------------------------------------
   Migracion 15: RF09 - los despachos sin venta asociada dejan de
   registrarse como AJUSTE y pasan a tener un tipo propio:
   DESPACHO_SALIDA. Asi el kardex distingue una salida fisica de una
   correccion de inventario.
   --------------------------------------------------------------------- */

IF OBJECT_ID(N'ck_transacciones_tipo', N'C') IS NOT NULL
    ALTER TABLE transacciones DROP CONSTRAINT ck_transacciones_tipo;
GO
IF OBJECT_ID(N'ck_transacciones_origen', N'C') IS NOT NULL
    ALTER TABLE transacciones DROP CONSTRAINT ck_transacciones_origen;
GO

ALTER TABLE transacciones WITH CHECK ADD CONSTRAINT ck_transacciones_tipo CHECK (
    tipo IN ('INGRESO','SALIDA','DESPACHO_SALIDA',
             'TRANSFERENCIA_SALIDA','TRANSFERENCIA_INGRESO','AJUSTE')
);
GO

ALTER TABLE transacciones WITH CHECK ADD CONSTRAINT ck_transacciones_origen CHECK (
       (tipo = 'INGRESO' AND venta_detalle_id IS NULL)
    OR (tipo = 'SALIDA'  AND venta_detalle_id IS NOT NULL)
    OR (tipo IN ('DESPACHO_SALIDA','TRANSFERENCIA_SALIDA','TRANSFERENCIA_INGRESO')
        AND lote_id IS NULL AND venta_detalle_id IS NULL)
    OR (tipo = 'AJUSTE'  AND (lote_id IS NULL OR venta_detalle_id IS NULL))
);
GO

ALTER TABLE transacciones WITH CHECK CHECK CONSTRAINT ck_transacciones_tipo;
ALTER TABLE transacciones WITH CHECK CHECK CONSTRAINT ck_transacciones_origen;
GO

PRINT 'Migracion 15 aplicada: DESPACHO_SALIDA disponible en el kardex.';
GO
