<?php
declare(strict_types=1);

require_once __DIR__ . '/operaciones.php';

$user = auth_require();
$pdo  = db();
op_csrf_or_fail('despachos.php');

$id     = (int) ($_POST['id'] ?? 0);
$estado = (string) ($_POST['estado'] ?? '');

if ($id <= 0 || !in_array($estado, ['EN_RUTA', 'COMPLETADO', 'CANCELADO'], true)) {
    op_flash('error', 'Solicitud inválida.');
    op_redir('despachos.php');
}

try {
    op_tx($pdo, static function () use ($pdo, $id, $estado, $user): void {
        /* Bloquea la fila: dos clics simultáneos no pueden completar dos veces
           el mismo despacho ni descontar stock dos veces. */
        $st = $pdo->prepare(
            'SELECT id, estado, producto_id, sucursal_id, cantidad, venta_id
               FROM despachos_pendientes WITH (UPDLOCK, ROWLOCK)
              WHERE id = :id'
        );
        $st->execute([':id' => $id]);
        $despacho = $st->fetch();

        if (!$despacho) {
            throw new RuntimeException('El despacho no existe.');
        }

        if (!op_admin($user)
            && (int) $despacho['sucursal_id'] !== (int) $user['sucursal_id']) {
            throw new RuntimeException('No tienes acceso a despachos de otra sucursal.');
        }

        $actual = (string) $despacho['estado'];

        $permitido = match ($actual) {
            'PENDIENTE' => in_array($estado, ['EN_RUTA', 'CANCELADO'], true),
            'EN_RUTA'   => in_array($estado, ['COMPLETADO', 'CANCELADO'], true),
            default     => false,
        };

        if (!$permitido) {
            throw new RuntimeException('Transición de estado no permitida.');
        }

        if ($estado === 'COMPLETADO') {
            if ($despacho['venta_id'] === null) {
                /* Despacho sin venta: salida física real de almacén.
                   Queda en el kardex como DESPACHO_SALIDA. */
                op_mover_stock(
                    $pdo,
                    (int) $despacho['producto_id'],
                    (int) $despacho['sucursal_id'],
                    -((int) $despacho['cantidad']),
                    'DESPACHO_SALIDA',
                    $user
                );
            } else {
                /* Despacho con venta: el POS ya descontó el stock. No se
                   vuelve a descontar; solo se valida que la venta siga
                   completada y que no se despache más de lo vendido. */
                $st = $pdo->prepare(
                    'SELECT v.sucursal_id, v.estado,
                            ISNULL((SELECT SUM(d.cantidad)
                                      FROM venta_detalle d
                                     WHERE d.venta_id = v.id
                                       AND d.producto_id = :producto_vendido), 0) AS vendidos,
                            ISNULL((SELECT SUM(dp.cantidad)
                                      FROM despachos_pendientes dp
                                     WHERE dp.venta_id = v.id
                                       AND dp.producto_id = :producto_despachado
                                       AND dp.id <> :despacho
                                       AND dp.estado <> \'CANCELADO\'), 0) AS despachados
                       FROM ventas v
                      WHERE v.id = :venta'
                );
                $st->execute([
                    ':venta'                => (int) $despacho['venta_id'],
                    ':producto_vendido'     => (int) $despacho['producto_id'],
                    ':producto_despachado'  => (int) $despacho['producto_id'],
                    ':despacho'             => $id,
                ]);
                $ventaFila = $st->fetch();

                if (!$ventaFila || $ventaFila['estado'] !== 'COMPLETADA') {
                    throw new RuntimeException('La venta asociada ya no está completada.');
                }

                if ((int) $ventaFila['sucursal_id'] !== (int) $despacho['sucursal_id']) {
                    throw new RuntimeException('La venta asociada pertenece a otra sucursal.');
                }

                $pendiente = (int) $ventaFila['vendidos'] - (int) $ventaFila['despachados'];
                if ($pendiente < (int) $despacho['cantidad']) {
                    throw new RuntimeException(
                        'La venta solo tiene ' . max(0, $pendiente)
                        . ' unidad(es) pendiente(s) de despacho para ese producto.'
                    );
                }
            }
        }

        $aud = op_auditoria($user);
        $upd = $pdo->prepare(
            'UPDATE despachos_pendientes
                SET estado = :estado, fecha_entrega = :entrega,
                    updated_at = :at, updated_by = :by
              WHERE id = :id'
        );
        $upd->execute([
            ':estado'  => $estado,
            ':entrega' => $estado === 'COMPLETADO' ? $aud['at'] : null,
            ':at'      => $aud['at'],
            ':by'      => $aud['by'],
            ':id'      => $id,
        ]);
    });

    op_flash('ok', 'Estado del despacho actualizado a ' . $estado . '.');
} catch (RuntimeException $e) {
    op_flash('error', $e->getMessage());
} catch (Throwable $e) {
    op_flash('error', 'No se pudo actualizar: ' . (APP_DEBUG ? $e->getMessage() : 'error inesperado.'));
}

op_redir('despachos.php');
