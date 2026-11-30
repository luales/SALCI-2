# -*- coding: utf-8 -*-
"""
Genera SALCI_Evaluacion4.pptx, pensado para importar en Canva.
Ejecutar desde la raíz del repo:
    python docs/presentacion/generar_presentacion.py
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parents[2]
CAPTURAS = RAIZ / "docs" / "capturas"
ASSETS = Path(__file__).resolve().parent / "assets"
SALIDA = Path(__file__).resolve().parent / "SALCI_Evaluacion4.pptx"

# Paleta tomada de app/assets/style.css (tema oscuro)
BG = "16181C"
SURF = "1E2126"
SURF2 = "252930"
BORDER = "31363F"
TEXT = "E4E7EC"
MUTED = "A1A8B3"
TENUE = "79818D"
ACCENT = "5B9BD5"
ACCENT_BTN = "4174A8"
ACCENT_SOFT = "1C2530"
ACCENT_BORDER = "344B63"
SUCCESS = "7EC496"
SUCCESS_SOFT = "1A2820"
SUCCESS_BORDER = "31523F"
DANGER = "E07A7A"
WARN = "E0B36A"

TITLE_FONT = "Montserrat"
BODY_FONT = "Segoe UI"

TOTAL = 16


def c(hex_color: str) -> RGBColor:
    return RGBColor.from_string(hex_color)


def bg(slide, color: str = BG) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = c(color)


def rect(slide, x, y, w, h, fill=SURF, line=BORDER, radius=False, line_w=1.0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = c(fill)
    shape.line.color.rgb = c(line)
    shape.line.width = Pt(line_w)
    try:
        shape.shadow.inherit = False
    except Exception:
        pass
    if radius:
        try:
            shape.adjustments[0] = 0.07
        except Exception:
            pass
    return shape


def text(slide, x, y, w, h, content, size=16, color=TEXT, bold=False,
         font=BODY_FONT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         italic=False, spacing=1.05, margin=0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)

    for i, line in enumerate(str(content).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(0)
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = c(color)
    return box


def bullets(slide, x, y, w, h, items, size=15, color=TEXT, gap=8,
            bullet_color=ACCENT, spacing=1.0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0

    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = spacing
        p.space_after = Pt(gap)
        r1 = p.add_run()
        r1.text = "•  "
        r1.font.name = BODY_FONT
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = c(bullet_color)
        r2 = p.add_run()
        r2.text = str(item)
        r2.font.name = BODY_FONT
        r2.font.size = Pt(size)
        r2.font.color.rgb = c(color)
    return box


def header(slide, eyebrow, title, subtitle=None, presenter=None, title_size=32):
    rect(slide, 0.75, 0.53, 0.06, 0.30, fill=ACCENT, line=ACCENT, line_w=0.5)
    text(slide, 0.95, 0.47, 8.8, 0.30, eyebrow.upper(), size=10,
         color=ACCENT, bold=True, font=TITLE_FONT)
    text(slide, 0.75, 0.78, 11.6, 0.72, title, size=title_size, color=TEXT,
         bold=True, font=TITLE_FONT, spacing=0.95)
    if subtitle:
        text(slide, 0.75, 1.49, 11.4, 0.38, subtitle, size=13.5,
             color=MUTED, spacing=1.0)
    if presenter:
        rect(slide, 11.42, 0.52, 1.16, 0.31, fill=ACCENT_SOFT,
             line=ACCENT_BORDER, radius=True, line_w=0.75)
        text(slide, 11.42, 0.565, 1.16, 0.20, presenter.upper(), size=8,
             color=ACCENT, bold=True, font=TITLE_FONT, align=PP_ALIGN.CENTER)


def footer(slide, idx):
    rect(slide, 0.75, 6.98, 11.83, 0.012, fill=BORDER, line=BORDER, line_w=0.3)
    text(slide, 0.75, 7.08, 8.0, 0.20, "SALCI · Evaluación 4 · Base de Datos",
         size=8.5, color=TENUE)
    text(slide, 11.2, 7.08, 1.38, 0.20, f"{idx:02d} / {TOTAL:02d}",
         size=8.5, color=TENUE, align=PP_ALIGN.RIGHT)


def notes(slide, content):
    slide.notes_slide.notes_text_frame.text = content


def card(slide, x, y, w, h, title, body=None, number=None, accent=ACCENT,
         fill=SURF, border=BORDER, title_size=15, body_size=11.5):
    rect(slide, x, y, w, h, fill=fill, line=border, radius=True)
    if number is not None:
        text(slide, x + 0.20, y + 0.15, 0.6, 0.25, number, size=10,
             color=accent, bold=True, font=TITLE_FONT)
    text(slide, x + 0.20, y + (0.42 if number is not None else 0.18),
         w - 0.40, 0.30, title, size=title_size, color=TEXT, bold=True,
         font=TITLE_FONT, spacing=0.95)
    if body:
        body_y = 0.86 if number is not None else (0.95 if title_size >= 22 else 0.58)
        text(slide, x + 0.20, y + body_y, w - 0.40, h - body_y - 0.10,
             body, size=body_size, color=MUTED, spacing=1.05)


def picture(slide, path, x, y, w, h):
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y),
                                   width=Inches(w), height=Inches(h))
    pic.line.color.rgb = c(BORDER)
    pic.line.width = Pt(1)
    try:
        pic.shadow.inherit = False
    except Exception:
        pass
    return pic


def slide_cover(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    # Marco decorativo
    rect(s, 0.0, 0.0, 0.18, 7.5, fill=ACCENT, line=ACCENT, line_w=0.5)
    rect(s, 0.75, 1.25, 0.07, 4.55, fill=ACCENT, line=ACCENT, line_w=0.5)

    text(s, 1.10, 1.18, 10.8, 0.30, "EVALUACIÓN 4 · BASE DE DATOS",
         size=11, color=ACCENT, bold=True, font=TITLE_FONT)
    text(s, 1.05, 1.55, 10.8, 1.35, "SALCI", size=74, color=TEXT,
         bold=True, font=TITLE_FONT, spacing=0.9)
    text(s, 1.10, 2.90, 9.7, 0.95,
         "Sistema de Abastecimiento, Logística\ny Control de Inventario",
         size=27, color=TEXT, bold=False, font=TITLE_FONT, spacing=1.0)
    text(s, 1.10, 4.02, 9.5, 0.45,
         "Prototipo funcional · PHP 8.5 + SQL Server Express",
         size=13, color=MUTED)
    text(s, 1.10, 4.52, 9.5, 0.45,
         "CRUD 1 · CRUD 1:N · CRUD N:N · 4 consultas · RNF verificados",
         size=13, color=ACCENT)

    rect(s, 1.10, 5.42, 4.3, 0.012, fill=BORDER, line=BORDER, line_w=0.3)
    text(s, 1.10, 5.62, 5.5, 0.30, "INTEGRANTES", size=9, color=TENUE,
         bold=True, font=TITLE_FONT)
    text(s, 1.10, 5.92, 9.8, 0.35, "Gerson  ·  Alek  ·  Hans  ·  Juanmi",
         size=18, color=TEXT, bold=True, font=TITLE_FONT)
    text(s, 1.10, 6.48, 9.8, 0.30, "Noviembre 2026 · Entrega y defensa oral",
         size=10, color=TENUE)

    # Tarjeta lateral con los 4 pilares
    card(s, 9.65, 1.55, 2.85, 4.35, "EN 10 MINUTOS",
         "1  Problema y alcance\n\n2  Diseño de la base\n\n3  Scripts y consultas\n\n4  Demo y evidencias",
         accent=ACCENT, title_size=11, body_size=12)
    notes(s, "Gerson (0:00–0:40). Saludo, presentación del equipo y objetivo: "
             "mostrar que SALCI es un prototipo funcional, no una maqueta. "
             "La base es la misma de la Evaluación 3 y todo se puede reproducir "
             "con los scripts entregados.")
    return s


def slide_problem(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "01 · Contexto", "El problema que resuelve SALCI",
           "Inventario, ventas y abastecimiento en una sola fuente de verdad.",
           presenter="Gerson")
    problems = [
        ("Stock disperso", "Cada sucursal con planillas o sistemas separados; no hay saldo confiable."),
        ("Ventas sin trazabilidad", "No se sabe qué producto, lote o usuario originó cada movimiento."),
        ("Decisiones tardías", "Las alertas de stock crítico llegan cuando ya se vendió de más."),
    ]
    for i, (t, b) in enumerate(problems):
        y = 1.95 + i * 1.35
        rect(s, 0.75, y, 6.05, 1.15, fill=SURF, line=BORDER, radius=True)
        text(s, 1.00, y + 0.16, 5.5, 0.28, t, size=14.5, color=TEXT,
             bold=True, font=TITLE_FONT)
        text(s, 1.00, y + 0.50, 5.45, 0.48, b, size=11.5, color=MUTED)

    card(s, 7.15, 1.95, 5.43, 4.05, "LA PROPUESTA",
         "Un sistema web por roles que:\n\n"
         "•  controla stock por sucursal en tiempo real\n"
         "•  registra cada entrada, salida y ajuste\n"
         "•  relaciona ventas, productos, lotes y proveedores\n"
         "•  alerta cuando el saldo llega al mínimo\n"
         "•  entrega reportes y CSV para decidir",
         accent=ACCENT, title_size=12, body_size=13)
    footer(s, 2)
    notes(s, "Gerson (0:40–1:20). No partir por tecnología: partir por el dolor. "
             "El docente debe entender que el sistema reemplaza planillas y que "
             "la base relacional es lo que permite trazabilidad. Cerrar con: "
             "“SALCI convierte una operación dispersa en una sola fuente de verdad”.")
    return s


def slide_scope(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "02 · Alcance", "12 módulos, un solo flujo",
           "Del catálogo al despacho: cada módulo es una pantalla PHP conectada a la misma base.",
           presenter="Gerson")
    mods = [
        ("01", "Panel", "KPIs y alertas"),
        ("02", "Punto de venta", "Carrito y cobro"),
        ("03", "Reportes", "Informes y CSV"),
        ("04", "Productos", "CRUD 1"),
        ("05", "Ingresos", "Lotes y stock"),
        ("06", "Proveedores", "CRUD 1:N"),
        ("07", "Compradores", "Clientes"),
        ("08", "Despachos", "Entregas"),
        ("09", "Transferencias", "Doble asiento"),
        ("10", "Ventas", "Historial y anulación"),
        ("11", "Usuarios", "Roles y acceso"),
        ("12", "Sucursales", "Contexto operativo"),
    ]
    x0, y0, w, h, gx, gy = 0.75, 1.92, 2.85, 1.22, 0.20, 0.22
    for i, (num, name, desc) in enumerate(mods):
        col, row = i % 4, i // 4
        x = x0 + col * (w + gx)
        y = y0 + row * (h + gy)
        rect(s, x, y, w, h, fill=SURF, line=BORDER, radius=True)
        text(s, x + 0.17, y + 0.13, 0.5, 0.22, num, size=9, color=ACCENT,
             bold=True, font=TITLE_FONT)
        text(s, x + 0.17, y + 0.40, w - 0.34, 0.28, name, size=12.5,
             color=TEXT, bold=True, font=TITLE_FONT)
        text(s, x + 0.17, y + 0.76, w - 0.34, 0.25, desc, size=10.5,
             color=MUTED)
    footer(s, 3)
    notes(s, "Gerson (1:20–2:00). No leer los 12 módulos: agruparlos. "
             "Decir: “Panel y reportes para decidir; POS, ingresos y transferencias "
             "para operar; productos, proveedores, compradores, despachos, usuarios "
             "y sucursales para administrar”. Aclarar que hay funciones que se "
             "solapan a propósito (por ejemplo, ventas se crea en POS y se consulta "
             "en Ventas/Reportes).")
    return s


def slide_architecture(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "03 · Arquitectura", "Frontend, backend y base, sin magia",
           "PHP plano: cada formulario POST valida, escribe en SQL Server y redirige.",
           presenter="Gerson")
    layers = [
        ("NAVEGADOR", ACCENT,
         "HTML + CSS + JS\n\n•  Formularios GET/POST\n•  Cookie de sesión HttpOnly\n•  Tema claro/oscuro en localStorage"),
        ("PHP 8.5", SUCCESS,
         "config.php · auth.php · operaciones.php\n\n•  Sesión, CSRF y JWT\n•  Validación y transacciones\n•  Errores con causa y acción"),
        ("SQL SERVER", WARN,
         "Base SALCI\n\n•  12 tablas, FK, CHECK e índices\n•  Vista y procedimiento\n•  Triggers de auditoría"),
    ]
    x0, y0, w, h, gap = 0.75, 1.98, 3.72, 3.95, 0.34
    for i, (title, color, body) in enumerate(layers):
        x = x0 + i * (w + gap)
        rect(s, x, y0, w, h, fill=SURF, line=BORDER, radius=True)
        rect(s, x, y0, w, 0.07, fill=color, line=color, line_w=0.3)
        text(s, x + 0.25, y0 + 0.30, w - 0.50, 0.30, title, size=13,
             color=color, bold=True, font=TITLE_FONT)
        text(s, x + 0.25, y0 + 0.78, w - 0.50, 2.85, body, size=12,
             color=TEXT if i != 1 else TEXT, spacing=1.12)
        if i < 2:
            text(s, x + w + 0.02, y0 + 1.72, 0.30, 0.35, "→", size=26,
                 color=ACCENT, bold=True, align=PP_ALIGN.CENTER)

    rect(s, 0.75, 6.18, 11.83, 0.55, fill=ACCENT_SOFT, line=ACCENT_BORDER,
         radius=True, line_w=0.75)
    text(s, 1.00, 6.31, 11.3, 0.28,
         "RNF01: cabecera X-Response-Time-Ms  ·  RNF06: error = causa + acción correctiva  ·  RNF04: health.php en JSON",
         size=10.5, color=ACCENT)
    footer(s, 4)
    notes(s, "Gerson (2:00–2:45). Recorrer la flecha: navegador → PHP → SQL Server. "
             "Insistir en que no hay API REST ni framework: el formulario llega a un "
             ".php, ese archivo hace require de config/db/auth, valida CSRF, consulta "
             "con PDO y redirige. Mencionar RNF01 y RNF06 como cosas que ocurren en "
             "cada petición, no solo en una pantalla.")
    return s


def slide_design(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "04 · Diseño", "Diseño: actores y flujo antes del código",
           "Los actores y el flujo se definen antes de escribir PHP o SQL.",
           presenter="Alek", title_size=30)
    # Casos de uso
    rect(s, 0.75, 1.92, 5.92, 4.55, fill=SURF, line=BORDER, radius=True)
    text(s, 0.98, 2.08, 4.8, 0.24, "CASOS DE USO · UML 2.5",
         size=9.2, color=ACCENT, bold=True, font=TITLE_FONT)
    picture(s, ASSETS / "casos_uso.png", 1.00, 2.42, 5.42, 3.78)
    # BPMN
    rect(s, 6.85, 1.92, 5.73, 4.55, fill=SURF, line=BORDER, radius=True)
    text(s, 7.08, 2.08, 4.8, 0.24, "BPMN 2.0 · VENTA POS + RF02",
         size=9.2, color=SUCCESS, bold=True, font=TITLE_FONT)
    picture(s, ASSETS / "bpmn.png", 7.08, 2.46, 5.25, 3.27)
    text(s, 7.08, 5.92, 5.25, 0.25,
         "El flujo termina en COMMIT; la notificación es posterior.",
         size=9.2, color=MUTED)
    text(s, 0.75, 6.58, 11.8, 0.22,
         "Los diagramas completos están en docs/ y el MER en la lámina siguiente.",
         size=8.8, color=TENUE)
    footer(s, 5)
    notes(s, "Alek (2:45–3:25). Explicar primero los actores: ADMIN, OPERADOR y "
             "SISTEMA (alertas). Después el BPMN: el cliente llega, el cajero arma "
             "el carrito, se bloquea stock, se cobra, se descuenta y recién después "
             "se notifica. La idea es que el diagrama justifica el orden del código "
             "que se verá más adelante.")
    return s


def slide_model(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "05 · Modelo de datos", "MER físico en 3FN",
           "12 tablas, 22 claves foráneas y una vista de apoyo.",
           presenter="Alek")
    bullets(s, 0.75, 1.98, 4.85, 3.65, [
        "12 tablas con clave primaria.",
        "22 FK activas y confiables.",
        "31 índices para búsquedas frecuentes.",
        "3FN: cada hecho vive una sola vez.",
        "Las relaciones N:N usan tabla puente.",
        "El historial no se destruye: se anula.",
    ], size=11.2, gap=7, bullet_color=SUCCESS)
    rect(s, 0.75, 5.68, 4.85, 0.72, fill=SUCCESS_SOFT, line=SUCCESS_BORDER,
         radius=True, line_w=0.75)
    text(s, 0.98, 5.84, 4.40, 0.40,
         "MER completo: docs/MER-corregido.md · db/diagrama.dbml",
         size=9.2, color=SUCCESS, spacing=1.15)
    picture(s, ASSETS / "mer.png", 5.85, 1.92, 6.73, 4.63)
    footer(s, 6)
    notes(s, "Alek (3:25–4:05). No leer el MER completo. Señalar tres relaciones: "
             "proveedor→lotes, sucursal→inventario y ventas↔productos mediante "
             "VENTA_DETALLE. Cerrar con 3FN: cada hecho vive una sola vez; lo que "
             "se repite es solo la clave. Mencionar que el MER y el diccionario "
             "están en docs/MER-corregido.md.")
    return s


def slide_scripts(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "06 · Scripts", "Qué hace cada script de la rúbrica",
           "Del esquema al estado limpio: todo se ejecuta con sqlcmd.",
           presenter="Hans")
    rows = [
        ("01_schema.sql", "12 tablas, 22 FK, 31 índices y vista vw_stock_en_vivo."),
        ("12_eliminar_producto.sql", "Procedimiento de borrado físico en cadena (CRUD 1)."),
        ("13_crud_demostracion.sql", "Demuestra CRUD 1, 1:N y N:N y termina con ROLLBACK."),
        ("14_estado_inicial_limpio.sql", "Deja Chillán + ADMIN y cero datos de negocio."),
        ("03_queries.sql", "Las 4 consultas de la pauta + 6 consultas de apoyo."),
        ("10 / 11", "Verificación de RNF02/RNF05 y triggers de auditoría RF13."),
        ("04_backup.sql", "BACKUP DATABASE + RESTORE VERIFYONLY del .bak."),
        ("02 + 05–09", "Semilla demo opcional y migraciones para bases ya creadas."),
    ]
    y = 1.86
    for i, (script, desc) in enumerate(rows):
        fill = SURF if i % 2 == 0 else SURF2
        rect(s, 0.75, y, 11.83, 0.55, fill=fill, line=BORDER, line_w=0.5)
        text(s, 0.98, y + 0.14, 3.75, 0.28, script, size=10.8, color=ACCENT,
             bold=True, font="Consolas")
        text(s, 4.85, y + 0.13, 7.45, 0.30, desc, size=11.2, color=TEXT)
        y += 0.565
    text(s, 0.75, 6.55, 11.8, 0.25,
         "Orden de instalación: 01 → 12 → 14.  La semilla 02 es solo para capturas y no se entrega cargada.",
         size=9.5, color=TENUE)
    footer(s, 7)
    notes(s, "Hans (4:05–4:55). No leer la tabla completa: destacar 01, 12, 13 y 14. "
             "Decir: “El 13 es la prueba de la rúbrica: crea sus propios datos, "
             "demuestra los tres CRUD y hace ROLLBACK, así no ensucia la base”. "
             "Aclarar que 14 es el estado oficial de entrega; 02 solo se usa para "
             "capturas y después se vuelve a 14.")
    return s


def slide_queries(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "07 · Consultas", "Las 4 consultas de la pauta",
           "Todas están en db/03_queries.sql y se ejecutan sin intervención manual.",
           presenter="Hans")
    qs = [
        ("PAUTA 1", "Valida login",
         "SHA2_256(salt + clave) contra password_hash.\nDevuelve credencial_valida = 1 para el ADMIN."),
        ("PAUTA 2", "Stock en vivo",
         "Productos ⋈ Inventario ⋈ Sucursales.\nMarca CRÍTICO cuando stock <= stock_mínimo."),
        ("PAUTA 3", "Informe 1:N",
         "Proveedor → Lotes: COUNT y SUM de entregas.\nTambién Sucursal → Inventario."),
        ("PAUTA 4", "Informe N:N",
         "Ventas ⋈ Venta_detalle ⋈ Productos.\nResumen de unidades y monto vendido."),
    ]
    x0, y0, w, h, gx, gy = 0.75, 1.92, 5.78, 1.95, 0.27, 0.24
    for i, (tag, title, body) in enumerate(qs):
        col, row = i % 2, i // 2
        x = x0 + col * (w + gx)
        y = y0 + row * (h + gy)
        rect(s, x, y, w, h, fill=SURF, line=BORDER, radius=True)
        text(s, x + 0.24, y + 0.16, 2.0, 0.24, tag, size=9, color=ACCENT,
             bold=True, font=TITLE_FONT)
        text(s, x + 0.24, y + 0.43, w - 0.48, 0.30, title, size=14.5,
             color=TEXT, bold=True, font=TITLE_FONT)
        text(s, x + 0.24, y + 0.86, w - 0.48, 0.85, body, size=10.8,
             color=MUTED, spacing=1.08)
    rect(s, 0.75, 6.22, 11.83, 0.45, fill=SUCCESS_SOFT, line=SUCCESS_BORDER,
         radius=True, line_w=0.75)
    text(s, 1.00, 6.33, 11.3, 0.24,
         "Resultado verificado: EXIT=0  ·  la consulta de login devuelve credencial_valida=1  ·  las otras 3 se demuestran con datos.",
         size=10, color=SUCCESS)
    footer(s, 8)
    notes(s, "Hans (4:55–5:35). Mostrar el archivo y explicar una consulta, no las cuatro. "
             "La más importante es la 1: el hash se calcula en SQL igual que en PHP. "
             "La 2 usa un CASE para CRÍTICO. La 3 usa LEFT JOIN + GROUP BY. La 4 usa "
             "la tabla puente VENTA_DETALLE. Si el docente pregunta por datos vacíos: "
             "“la base de entrega está en cero; para ver filas se carga la semilla y "
             "luego se vuelve a 14”.")
    return s


def slide_crud1(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "08 · CRUD 1", "Productos: crear, leer, actualizar y borrar",
           "El borrado es físico y transaccional, no un simple activo = 0.",
           presenter="Hans")
    bullets(s, 0.75, 1.98, 5.75, 3.55, [
        ("Crear: SKU único, nombre, precio y stock mínimo validados."),
        ("Leer: catálogo con stock por sucursal y estado crítico."),
        ("Actualizar: precio, nombre y umbral; el histórico se conserva."),
        ("Borrar: sp_producto_eliminar limpia dependencias en orden."),
        ("La venta no se borra: se anula. El producto sí se puede eliminar."),
    ], size=12.5, gap=9)
    rect(s, 0.75, 5.62, 5.75, 0.78, fill=DANGER if False else SURF, line=BORDER,
         radius=True)
    text(s, 0.98, 5.76, 5.3, 0.50,
         "sp_producto_eliminar: movimientos → alertas → despachos → detalle → lotes → inventario → producto.",
         size=9.8, color=MUTED, spacing=1.05)
    picture(s, CAPTURAS / "productos.png", 6.70, 1.92, 5.82, 4.04)
    text(s, 6.70, 6.06, 5.82, 0.25, "Vista real del módulo Productos (tema oscuro).",
         size=9, color=TENUE)
    footer(s, 9)
    notes(s, "Hans (5:35–6:15). Diferenciar CRUD 1 de los otros: acá la entidad "
             "principal es el producto. El docente suele preguntar por qué se borra "
             "un producto si tiene ventas: porque la pauta pide CRUD real y el SP "
             "deja la base consistente; la venta que queda sin líneas se elimina y "
             "las demás se recalculan. Si prefiere conservar histórico, se usa la "
             "anulación de venta, no el borrado.")
    return s


def slide_rel(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "09 · CRUD 1:N y N:N", "Dos relaciones, dos formas de probar",
           "Una relación se demuestra creando hijos; la N:N se demuestra con la tabla puente.",
           presenter="Alek")
    # 1:N
    rect(s, 0.75, 1.92, 5.75, 4.35, fill=SURF, line=BORDER, radius=True)
    text(s, 1.00, 2.10, 4.8, 0.30, "1 : N  ·  PROVEEDOR → LOTES",
         size=12, color=SUCCESS, bold=True, font=TITLE_FONT)
    text(s, 1.00, 2.55, 5.2, 0.55,
         "Un proveedor tiene muchos lotes de ingreso. Cada lote pertenece a un solo proveedor.",
         size=11.2, color=TEXT)
    bullets(s, 1.00, 3.20, 5.20, 1.85, [
        "Crear proveedor.",
        "Registrar uno o más lotes asociados.",
        "Ver el conteo y las unidades ingresadas.",
        "Intentar borrar el proveedor con lotes: la FK lo impide.",
    ], size=10.8, gap=6, bullet_color=SUCCESS)
    text(s, 1.00, 5.58, 5.2, 0.30,
         "También: Sucursal → Inventario.", size=9.5, color=TENUE)

    # N:N
    rect(s, 6.83, 1.92, 5.75, 4.35, fill=SURF, line=BORDER, radius=True)
    text(s, 7.08, 2.10, 4.8, 0.30, "N : N  ·  VENTAS ↔ PRODUCTOS",
         size=12, color=WARN, bold=True, font=TITLE_FONT)
    text(s, 7.08, 2.55, 5.2, 0.55,
         "Una venta tiene muchas líneas; un producto aparece en muchas ventas.",
         size=11.2, color=TEXT)
    # Mini diagrama
    box_y = 3.28
    rect(s, 7.20, box_y, 1.25, 0.62, fill=ACCENT_SOFT, line=ACCENT_BORDER, radius=True)
    text(s, 7.20, box_y + 0.17, 1.25, 0.25, "VENTAS", size=9.5, color=ACCENT,
         bold=True, align=PP_ALIGN.CENTER, font=TITLE_FONT)
    rect(s, 8.90, box_y, 1.62, 0.62, fill=SURF2, line=BORDER, radius=True)
    text(s, 8.90, box_y + 0.17, 1.62, 0.25, "VENTA_DETALLE", size=8.8, color=TEXT,
         bold=True, align=PP_ALIGN.CENTER, font=TITLE_FONT)
    rect(s, 10.90, box_y, 1.35, 0.62, fill=ACCENT_SOFT, line=ACCENT_BORDER, radius=True)
    text(s, 10.90, box_y + 0.17, 1.35, 0.25, "PRODUCTOS", size=9.5, color=ACCENT,
         bold=True, align=PP_ALIGN.CENTER, font=TITLE_FONT)
    text(s, 8.48, box_y + 0.15, 0.38, 0.25, "→", size=18, color=WARN, bold=True)
    text(s, 10.56, box_y + 0.15, 0.38, 0.25, "←", size=18, color=WARN, bold=True)
    bullets(s, 7.08, 4.18, 5.20, 1.55, [
        "La venta se crea en POS con varias líneas.",
        "El detalle guarda cantidad, precio y subtotal.",
        "Se consulta desde Ventas y Reportes.",
    ], size=10.8, gap=6, bullet_color=WARN)
    text(s, 7.08, 5.62, 5.2, 0.30,
         "La tabla puente es la evidencia del N:N.", size=9.5, color=TENUE)
    footer(s, 10)
    notes(s, "Alek (6:15–6:55). Para 1:N, mostrar proveedor con lotes y tratar de "
             "borrar el proveedor: la FK lo impide. Para N:N, explicar que no se "
             "guarda un producto dentro de la venta: se usa VENTA_DETALLE. Eso es "
             "lo que permite que un producto esté en muchas ventas y una venta tenga "
             "muchos productos sin duplicar datos.")
    return s


def slide_pos(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "10 · Operación crítica", "Cobrar: una transacción, no pasos sueltos",
           "Si falla una línea, no se descuenta nada. El stock se bloquea hasta el COMMIT.",
           presenter="Juanmi", title_size=30)
    steps = [
        ("Carrito en sesión", "El POS no escribe en BD hasta cobrar."),
        ("Bloqueo de stock", "SELECT ... WITH (UPDLOCK, ROWLOCK)."),
        ("Detalle + kardex", "Venta_detalle y transacciones por cada línea."),
        ("COMMIT", "Recién aquí se confirma la venta."),
        ("Alerta RF02", "Si el saldo queda crítico, se registra y notifica."),
    ]
    for i, (t, b) in enumerate(steps):
        y = 1.95 + i * 0.88
        rect(s, 0.75, y, 6.05, 0.74, fill=SURF, line=BORDER, radius=True)
        rect(s, 0.93, y + 0.20, 0.34, 0.34, fill=ACCENT, line=ACCENT, radius=True)
        text(s, 0.93, y + 0.255, 0.34, 0.20, str(i + 1), size=10, color="FFFFFF",
             bold=True, align=PP_ALIGN.CENTER, font=TITLE_FONT)
        text(s, 1.44, y + 0.12, 2.25, 0.24, t, size=11.2, color=TEXT,
             bold=True, font=TITLE_FONT)
        text(s, 3.55, y + 0.13, 3.05, 0.42, b, size=9.7, color=MUTED, spacing=1.0)
    picture(s, CAPTURAS / "pos.png", 7.15, 1.92, 5.38, 3.73)
    text(s, 7.15, 5.75, 5.38, 0.25, "Punto de venta: carrito, comprador y total.",
         size=9, color=TENUE)
    rect(s, 7.15, 6.12, 5.38, 0.38, fill=SUCCESS_SOFT, line=SUCCESS_BORDER,
         radius=True, line_w=0.75)
    text(s, 7.37, 6.21, 4.95, 0.22,
         "La notificación se envía después del COMMIT: un fallo de red no revierte la venta.",
         size=8.6, color=SUCCESS)
    footer(s, 11)
    notes(s, "Juanmi (6:55–7:40). Esta es la diapositiva técnica más fuerte. Explicar "
             "el orden: carrito en sesión, UPDLOCK para que dos cajeros no vendan el "
             "último stock, XACT_ABORT, insertar detalle y kardex, COMMIT, y recién "
             "ahí notificar. Si el docente pregunta “¿y si falla el correo?”, la "
             "respuesta es: no importa, la venta ya está confirmada; la alerta queda "
             "en registro_alertas y se reintenta desde la cola.")
    return s


def slide_security(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "11 · Seguridad", "Quién entra y qué puede hacer",
           "Contraseñas con sal, JWT de 24 h, CSRF y sucursal obligatoria para OPERADOR.",
           presenter="Gerson")
    cards_data = [
        ("SHA-256 + SAL", "Cada usuario tiene salt propio.\nLa clave nunca se guarda en texto plano."),
        ("JWT HS256", "Firma el rol y la sucursal.\nExpira a las 24 h aunque la sesión siga viva."),
        ("CSRF", "Cada formulario lleva un token.\nSi no coincide, no se ejecuta la acción."),
        ("ROLES", "ADMIN: todo.\nOPERADOR: solo su sucursal, sin usuarios ni ventas globales."),
    ]
    x0, y0, w, h, gx, gy = 0.75, 1.95, 5.78, 1.55, 0.27, 0.24
    for i, (t, b) in enumerate(cards_data):
        col, row = i % 2, i // 2
        x = x0 + col * (w + gx)
        y = y0 + row * (h + gy)
        rect(s, x, y, w, h, fill=SURF, line=BORDER, radius=True)
        text(s, x + 0.24, y + 0.18, w - 0.48, 0.28, t, size=13, color=ACCENT,
             bold=True, font=TITLE_FONT)
        text(s, x + 0.24, y + 0.58, w - 0.48, 0.72, b, size=10.8, color=MUTED)
    rect(s, 0.75, 5.72, 11.83, 0.62, fill=ACCENT_SOFT, line=ACCENT_BORDER,
         radius=True, line_w=0.75)
    text(s, 1.00, 5.87, 11.3, 0.30,
         "RNF03 / RF05: login con hash con sal + token firmado.  El JWT_SECRET vive en config.local.php y no se versiona.",
         size=10.5, color=ACCENT)
    footer(s, 12)
    notes(s, "Gerson (7:40–8:15). No entrar en criptografía profunda. Decir: "
             "“la clave se guarda con sal y SHA-256; el token se firma con HS256 y "
             "lleva rol y sucursal; cada formulario tiene CSRF; el OPERADOR queda "
             "encerrado en su sucursal”. Si preguntan por qué no bcrypt: porque la "
             "pauta/base de la Evaluación 3 definió SHA-256 con sal y el script SQL "
             "valida el mismo cálculo.")
    return s


def slide_rnf(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "12 · Evidencias", "RNF verificados, no solo declarados",
           "verificar_rnf.ps1 ejecuta SQL y HTTP reales sobre la base.",
           presenter="Hans")
    rect(s, 0.75, 1.95, 3.25, 4.15, fill=SUCCESS_SOFT, line=SUCCESS_BORDER,
         radius=True, line_w=0.9)
    text(s, 0.95, 2.25, 2.85, 1.15, "7/7", size=64, color=SUCCESS,
         bold=True, font=TITLE_FONT, align=PP_ALIGN.CENTER)
    text(s, 0.95, 3.45, 2.85, 0.30, "verificaciones", size=13, color=TEXT,
         bold=True, font=TITLE_FONT, align=PP_ALIGN.CENTER)
    text(s, 0.95, 3.82, 2.85, 0.30, "0 a revisar", size=12, color=SUCCESS,
         align=PP_ALIGN.CENTER)
    text(s, 1.10, 4.45, 2.55, 1.15,
         "RNF01  Tiempo de respuesta\nRNF02  Integridad referencial\nRNF03  Hash + JWT\n"
         "RNF04  health.php\nRNF05  Índices B-Tree\nRNF06  Errores usables\nRF13  Auditoría",
         size=9.3, color=MUTED, spacing=1.25)
    rnf = [
        ("RNF01", "X-Response-Time-Ms\n< 500 ms"),
        ("RNF02", "FK activas y confiables\nCHECK e índices"),
        ("RNF03", "SHA-256 + sal\nJWT HS256"),
        ("RNF04", "health.php\nJSON 200 / 503"),
        ("RNF05", "Índices en sku,\nusername y sucursal"),
        ("RNF06", "Causa + acción\ncorrectiva"),
    ]
    x0, y0, w, h, gx, gy = 4.32, 1.95, 2.60, 1.42, 0.18, 0.18
    for i, (tag, body) in enumerate(rnf):
        col, row = i % 3, i // 3
        x = x0 + col * (w + gx)
        y = y0 + row * (h + gy)
        rect(s, x, y, w, h, fill=SURF, line=BORDER, radius=True)
        text(s, x + 0.17, y + 0.16, w - 0.34, 0.24, tag, size=9.5, color=ACCENT,
             bold=True, font=TITLE_FONT)
        text(s, x + 0.17, y + 0.52, w - 0.34, 0.72, body, size=10.2,
             color=TEXT, spacing=1.1)
    text(s, 4.32, 5.12, 8.18, 0.26,
         "RF13: 12 triggers AFTER UPDATE mantienen updated_at y updated_by.",
         size=9.5, color=TENUE)
    text(s, 0.75, 6.28, 11.8, 0.25,
         "Evidencia: verificar_rnf.ps1  ·  db/10_verificacion_rnf.sql  ·  db/11_migracion_auditoria_auto.sql",
         size=9.2, color=TENUE)
    footer(s, 13)
    notes(s, "Hans (8:15–8:55). Mostrar el número 7/7 y explicar que no es una "
             "captura: el script hace peticiones HTTP y consultas SQL. Destacar tres: "
             "RNF02 (FK/CHECK), RNF03 (hash+JWT) y RNF06 (error con causa/acción). "
             "Mencionar RF13: los triggers guardan quién y cuándo actualizó. Si el "
             "docente pide evidencia, abrir la terminal y ejecutar verificar_rnf.ps1.")
    return s


def slide_demo(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "13 · Demo", "Recorrido sugerido en vivo",
           "Cinco pasos, menos de tres minutos, sin datos preparados.",
           presenter="Juanmi")
    imgs = [
        ("panel-admin.png", "Panel", "KPIs y alertas del día"),
        ("productos.png", "Productos", "CRUD 1 y stock por sucursal"),
        ("pos.png", "Punto de venta", "Carrito, cobro y descuento"),
    ]
    for i, (fn, title, desc) in enumerate(imgs):
        x = 0.75 + i * 4.05
        picture(s, CAPTURAS / fn, x, 1.95, 3.86, 2.68)
        text(s, x, 4.72, 3.86, 0.26, title, size=11.5, color=TEXT,
             bold=True, font=TITLE_FONT)
        text(s, x, 5.02, 3.86, 0.24, desc, size=9.3, color=MUTED)
    rect(s, 0.75, 5.55, 11.83, 0.90, fill=SURF, line=BORDER, radius=True)
    text(s, 1.00, 5.70, 11.3, 0.55,
         "Login → Panel → Crear producto → Vender en POS → Ver Reportes/CSV.\n"
         "Al final: anular la venta y mostrar que el stock vuelve y el historial se conserva.",
         size=11.2, color=TEXT, spacing=1.2)
    footer(s, 14)
    notes(s, "Juanmi (8:55–9:50). No improvisar: seguir los cinco pasos. "
             "Si algo falla, no detenerse: decir “esto es una transacción, por eso "
             "no dejó stock a medias” y continuar. Cerrar mostrando el CSV y la "
             "anulación. Si el docente pide borrar producto, hacerlo después de la "
             "venta para mostrar que el SP limpia todo y la base queda consistente.")
    return s


def slide_closing(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    rect(s, 0.0, 0.0, 0.18, 7.5, fill=ACCENT, line=ACCENT, line_w=0.5)
    text(s, 1.05, 1.60, 10.8, 0.30, "GRACIAS", size=12, color=ACCENT,
         bold=True, font=TITLE_FONT)
    text(s, 1.05, 1.95, 10.8, 1.20, "¿Preguntas?", size=54, color=TEXT,
         bold=True, font=TITLE_FONT)
    text(s, 1.05, 3.25, 9.8, 0.55,
         "SALCI · Sistema de Abastecimiento, Logística y Control de Inventario",
         size=16, color=MUTED)
    rect(s, 1.05, 4.10, 4.3, 0.012, fill=BORDER, line=BORDER, line_w=0.3)
    text(s, 1.05, 4.32, 8.8, 0.30, "Gerson  ·  Alek  ·  Hans  ·  Juanmi",
         size=18, color=TEXT, bold=True, font=TITLE_FONT)
    text(s, 1.05, 4.68, 8.8, 0.30,
         "Contexto · Diseño y datos · Scripts y RNF · Operación y demo",
         size=9.5, color=MUTED)
    text(s, 1.05, 5.05, 8.8, 0.30, "http://localhost/salci  ·  GitHub: luales/SALCI-2",
         size=11, color=ACCENT)
    text(s, 1.05, 5.48, 8.8, 0.55,
         "Si quieren revisar: db/01_schema.sql · db/03_queries.sql · db/13_crud_demostracion.sql\n"
         "Verificación: powershell -ExecutionPolicy Bypass -File verificar_rnf.ps1",
         size=9.5, color=TENUE, spacing=1.25)
    notes(s, "Gerson (9:50–10:00). Cierre. Agradecer y quedar disponibles para preguntas. No cerrar "
             "la terminal ni la demo: el docente puede pedir una consulta o una "
             "operación en vivo.")
    return s


def slide_qa(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    header(s, "ANEXO · Preguntas", "Respuestas rápidas para la defensa",
           "Tres o cuatro frases por tema; no leer la lámina.",
           presenter="Equipo")
    qa = [
        ("¿Por qué 3FN?",
         "Cada hecho vive una vez: producto, sucursal y venta se referencian por clave. "
         "El detalle guarda cantidad/precio; no se duplica el nombre del producto."),
        ("¿Cómo evitan vender el último stock dos veces?",
         "El POS bloquea la fila de inventario con UPDLOCK/ROWLOCK dentro de una transacción "
         "y valida el saldo antes de descontar. Si dos cajeros compiten, uno espera."),
        ("¿Por qué el producto se borra y la venta se anula?",
         "La pauta pide CRUD real de producto: el SP limpia dependencias y deja la base consistente. "
         "La venta es historial: se marca ANULADA y se devuelve el stock, no se borra."),
        ("¿Cómo se respalda?",
         "db/04_backup.sql ejecuta BACKUP DATABASE con CHECKSUM y RESTORE VERIFYONLY. "
         "El .bak no se sube a Git; se entrega aparte si el docente lo pide."),
        ("¿Qué pasa si falla el correo de alertas?",
         "La alerta ya quedó en registro_alertas. La notificación se intenta después del COMMIT; "
         "si Resend falla, se registra en el log y la venta no se revierte."),
        ("¿Por qué SHA-256 y no bcrypt?",
         "La base de la Evaluación 3 definió SHA-256(salt + clave) y el script SQL valida el mismo cálculo. "
         "La sal es única por usuario; el JWT es independiente y expira a las 24 h."),
    ]
    x0, y0, w, h, gx, gy = 0.75, 1.92, 5.78, 1.50, 0.27, 0.20
    for i, (q, a) in enumerate(qa):
        col, row = i % 2, i // 2
        x = x0 + col * (w + gx)
        y = y0 + row * (h + gy)
        rect(s, x, y, w, h, fill=SURF, line=BORDER, radius=True)
        text(s, x + 0.20, y + 0.14, w - 0.40, 0.28, q, size=10.8, color=ACCENT,
             bold=True, font=TITLE_FONT)
        text(s, x + 0.20, y + 0.50, w - 0.40, 0.85, a, size=9.1, color=MUTED,
             spacing=1.08)
    footer(s, 16)
    notes(s, "Anexo para preguntas. No mostrarlo durante la exposición principal. "
             "Si el docente pregunta algo de acá, responder mirando al público, no "
             "a la pantalla. La idea es sonar seguro y breve, no leer.")
    return s


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "SALCI · Evaluación 4"
    prs.core_properties.author = "Gerson · Alek · Hans · Juanmi"
    prs.core_properties.subject = "Sistema de Abastecimiento, Logística y Control de Inventario"

    slide_cover(prs)
    slide_problem(prs)
    slide_scope(prs)
    slide_architecture(prs)
    slide_design(prs)
    slide_model(prs)
    slide_scripts(prs)
    slide_queries(prs)
    slide_crud1(prs)
    slide_rel(prs)
    slide_pos(prs)
    slide_security(prs)
    slide_rnf(prs)
    slide_demo(prs)
    slide_closing(prs)
    slide_qa(prs)

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    prs.save(SALIDA)
    print(f"OK: {SALIDA}")
    print(f"Slides: {len(prs.slides)}")


if __name__ == "__main__":
    main()
