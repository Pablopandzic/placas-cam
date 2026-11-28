"""Motor de cotas exactas para los perfiles con diagrama de medidas (core/profiles.py).

Cada renglon se ancla por su linea base: el tope de las mayusculas cae en la cota y
ni las tildes, ni la enie, ni la cola de la Q mueven nada. Parque Memorial no pasa
por aca: lo sigue resolviendo core/layout.py.
"""
import re
from shapely.geometry import box
from shapely.affinity import translate, scale
from shapely.ops import unary_union
from core.text_geom import text_to_geom
from core.layout import FONT_SANS, _get_serif_font, _center_x, _norm_fecha, _norm_encabezado
from core.profiles import SIN_COTA

# En micross los numeros miden lo mismo que la H, asi que la cota se aplica directa.
FACTOR_NUMEROS = 1.0


def _renglones(texto):
    return [l.strip() for l in (texto or "").splitlines() if l.strip()]


def _natural(fuente, renglones, cap):
    """Geometria a tamano natural (linea base en Y=0) y ancho de cada renglon."""
    items = []
    for ln in renglones:
        g = text_to_geom(fuente, ln, cap_height_mm=cap)
        if g is not None and not g.is_empty:
            items.append((g, g.bounds[2] - g.bounds[0]))
    return items


def _factor(items, max_w):
    """Factor unico para que el renglon mas ancho entre en max_w (1.0 si ya entra)."""
    ancho = max([w for _, w in items] or [0.0])
    return (max_w / ancho) if ancho > max_w else 1.0


def _apilar(items, alto, factor, eje_x, y_tope, sep):
    """Apila renglones hacia abajo, centrados en eje_x. El tope de las mayusculas del
    primero queda en y_tope. Devuelve (geometrias, Y de la linea base del ultimo)."""
    geoms = []
    base = y_tope
    y = y_tope
    for g, _ in items:
        base = y - alto * factor
        g = _center_x(g, eje_x)
        if factor < 0.999999:
            g = scale(g, xfact=factor, yfact=factor, origin=(eje_x, 0.0))
        geoms.append(translate(g, yoff=base))
        y = base - sep
    return geoms, base


def _cruz_maciza(ancho, alto, espesor, tramo_superior):
    """Cruz maciza; origen en la esquina inferior izquierda de su caja exterior."""
    cx = ancho / 2.0
    palo = box(cx - espesor / 2.0, 0.0, cx + espesor / 2.0, alto)
    y_sup = alto - tramo_superior
    travesano = box(0.0, y_sup - espesor, ancho, y_sup)
    return unary_union([palo, travesano])


def _limpio(s):
    return re.sub(r"\s+", "", (s or "").strip().strip("."))


def build_plate_cotas(data, perfil):
    c = perfil["cotas"]
    W, H = float(perfil["ancho_mm"]), float(perfil["alto_mm"])
    fuente = FONT_SANS if c.get("fuente", "micross") == "micross" else _get_serif_font()
    eje = float(c["eje_x"])
    sep_r = SIN_COTA["sep_renglones"]
    avisos = ["SIN CONFIRMAR: " + t for t in perfil.get("confirmar", [])]

    encabezado = _norm_encabezado(data.get("encabezado") or "")
    titulo = (data.get("titulo_familia") or "").strip().upper()
    dedicatoria = (data.get("dedicatoria") or "").strip().upper()
    personas = [p for p in (data.get("personas") or []) if (p.get("nombre") or "").strip()]
    modo = data.get("modo_fechas") or "auto"
    en_linea = (modo == "lado") or (modo == "auto" and len(personas) >= 5)
    simbs = [(data.get(k) or "ninguno").lower() for k in ("simb_izq", "simb_der", "simb_inf")]

    # --- Cruz del diagrama (maciza). Se dibuja si la orden lleva cruz en cualquier posicion. ---
    simbolos = []
    cruz = c.get("cruz")
    if cruz and "cruz" in simbs:
        g = _cruz_maciza(cruz["ancho"], cruz["alto"], cruz["espesor"], cruz["tramo_superior"])
        x0 = cruz["margen_lateral"] if cruz["posicion"] == "izq" else (W - cruz["ancho"]) / 2.0
        simbolos.append(translate(g, xoff=x0, yoff=H - cruz["margen_sup"] - cruz["alto"]))
    if "dibujo" in simbs:
        avisos.append("Este perfil no marca el lugar del dibujo manual: insertarlo a mano en Alphacam.")

    # --- Ancho util del texto (margenes sin cota: ver SIN_COTA en core/profiles.py) ---
    izq = SIN_COTA["margen_texto"]
    if cruz and cruz["posicion"] == "izq":
        izq = cruz["margen_lateral"] + cruz["ancho"] + SIN_COTA["holgura_cruz"]
    ancho_util = 2.0 * min(eje - izq, (W - SIN_COTA["margen_texto"]) - eje)

    textos = []

    # --- Encabezado (si no hay, se reserva su lugar para que el nombre no suba) ---
    tope = H - c["encabezado_desde_arriba"]
    items = _natural(fuente, _renglones(encabezado), c["alto_encabezado"])
    if items:
        gs, base = _apilar(items, c["alto_encabezado"], _factor(items, ancho_util), eje, tope, sep_r)
        textos += gs
    else:
        base = tope - c["alto_encabezado"]
    tope = base - c["sep_encabezado_nombre"]

    # --- Titulo de familia (sin cota en el diagrama) ---
    items = _natural(fuente, _renglones(titulo), SIN_COTA["alto_titulo"])
    if items:
        gs, base = _apilar(items, SIN_COTA["alto_titulo"], _factor(items, ancho_util), eje, tope, sep_r)
        textos += gs
        tope = base - SIN_COTA["sep_titulo"]

    # --- Difuntos: una sola escala para todos los nombres ---
    filas = []
    for p in personas:
        nom = (p.get("nombre") or "").strip().upper()
        fn = _norm_fecha(p.get("fecha_nac", ""))
        ff = _norm_fecha(p.get("fecha_fall", ""))
        fec = (fn + " " * 6 + ff) if (fn and ff) else (fn or ff)
        if en_linea:
            plano = " ".join(_renglones(nom))
            filas.append(([plano + " " * 2 + fec] if fec else [plano], ""))
        else:
            filas.append((_renglones(nom), fec))

    alto_n, alto_f = c["alto_nombre"], c["alto_fecha"]
    naturales = [_natural(fuente, renglones, alto_n) for renglones, _ in filas]
    f_nombres = _factor([it for items in naturales for it in items], ancho_util)

    base = None
    for (_, fec), items in zip(filas, naturales):
        if items:
            gs, base = _apilar(items, alto_n, f_nombres, eje, tope, sep_r)
            textos += gs
            tope = base - c["sep_nombre_fecha"]
        it_f = _natural(fuente, [fec], alto_f * FACTOR_NUMEROS) if fec else []
        if it_f:
            gs, base = _apilar(it_f, alto_f, _factor(it_f, ancho_util), eje, tope, sep_r)
            textos += gs
        if base is not None:
            tope = base - c["sep_fecha_frase"]  # separacion entre difuntos = fecha -> frase

    # --- Frase / dedicatoria ---
    items = _natural(fuente, _renglones(dedicatoria), c["alto_frase"])
    if items:
        gs, base = _apilar(items, c["alto_frase"], _factor(items, ancho_util), eje, tope, sep_r)
        textos += gs

    # --- Ubicacion ---
    u = c["ubicacion"]
    sec = _limpio(data.get("sector")).upper()
    secc = _limpio(data.get("seccion"))
    parc = _limpio(data.get("parcela"))
    cap_num = u["alto_numero"] * FACTOR_NUMEROS
    piezas = []
    if u.get("alto_sector"):
        num = ".".join(x for x in (secc, parc) if x)
        if sec:
            piezas.append(((sec + ".") if num else sec, u["alto_sector"]))
        if num:
            piezas.append((num, cap_num))
    else:
        if re.search(r"[A-Z]", sec):
            avisos.append("La ubicaci\u00f3n de este perfil lleva solo n\u00fameros: revisar el campo Sector (%s)." % sec)
        num = ".".join(x for x in (sec, secc, parc) if x)
        if num:
            piezas.append((num, cap_num))

    ubic = []
    x = 0.0
    gs = []
    for txt, cap in piezas:
        g = text_to_geom(fuente, txt, cap_height_mm=cap)
        if g is None or g.is_empty:
            continue
        g = translate(g, xoff=x - g.bounds[0])
        gs.append(g)
        x = g.bounds[2]
    if gs:
        bloque = unary_union(gs)
        if u["lado"] == "der":
            dx = (W - u["margen_lateral"]) - bloque.bounds[2]
        else:
            dx = u["margen_lateral"] - bloque.bounds[0]
        ubic.append(translate(bloque, xoff=dx, yoff=u["margen_inf"]))

    return {
        "01_CONTORNO_PLACA": box(0, 0, W, H),
        "02_TEXTO_GRABADO_Z05": unary_union(textos).buffer(0) if textos else None,
        "03_SIMBOLOS_GRABADO_Z05": unary_union(simbolos).buffer(0) if simbolos else None,
        "04_UBICACION_GRABADO_Z05": unary_union(ubic).buffer(0) if ubic else None,
        "_dims": (W, H),
        "_avisos": avisos,
    }
