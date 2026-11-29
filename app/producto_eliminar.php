<?php
declare(strict_types=1);

require_once __DIR__ . '/operaciones.php';

$user = auth_require();
if (!op_admin($user)) {
    http_response_code(403);
    exit('Solo el administrador puede eliminar productos.');
}

op_csrf_or_fail('productos.php');

$id  = (int) ($_POST['id'] ?? 0);
$pdo = db();
$aud = op_auditoria($user);

if ($id <= 0) {
    op_flash('error', 'Solicitud inválida.');
    op_redir('productos.php');
}

try {
    /* El procedimiento abre su propia transacción y respeta todas las FK. */
    $st = $pdo->prepare('EXEC dbo.sp_producto_eliminar ?, ?');
    $st->execute([$id, $aud['by']]);
    $st->closeCursor();

    op_flash('ok', 'Producto eliminado del catálogo y del inventario.');
} catch (PDOException $e) {
    $mensaje = $e->getMessage();
    op_flash(
        'error',
        str_contains($mensaje, 'El producto no existe')
            ? 'El producto ya no existe.'
            : 'No se pudo eliminar: ' . (APP_DEBUG ? $mensaje : 'error de base de datos.')
    );
} catch (Throwable $e) {
    op_flash('error', 'No se pudo eliminar: ' . (APP_DEBUG ? $e->getMessage() : 'error inesperado.'));
}

op_redir('productos.php');
