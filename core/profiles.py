"""Registro de perfiles de placas-cam: cliente + medida + maquina.

Sumar un cliente o una medida = agregar una entrada en PERFILES. La web arma el
selector desde aca (GET /api/perfiles) y el backend rechaza toda orden sin perfil
activo. Las cotas (mm) se copian de los diagramas de medidas del taller: no
cambiarlas sin el diagrama a la vista.
"""

CNC = "cnc"
LASER_MOPA = "laser_mopa"
MAQUINAS = {CNC: "CNC", LASER_MOPA: "L\u00e1ser MOPA (LightBurn)"}

ACTIVO = "activo"
PENDIENTE = "pendiente"

# Valores que los diagramas no acotan: se usan los mismos que Parque Memorial.
SIN_COTA = {
    "sep_renglones": 8.0,    # entre renglones de un mismo bloque (nombre o frase en 2 renglones)
    "margen_texto": 20.0,    # del texto al borde lateral
    "holgura_cruz": 10.0,    # del texto a la cruz lateral
}

# Regla principal del taller para leer la orden: la hoja del cliente manda.
OCR_HOJA = (
    "REGLA PRINCIPAL: la placa se graba EXACTAMENTE como est\u00e1 escrita la hoja del cliente. "
    "Cada rengl\u00f3n escrito es un rengl\u00f3n de la placa, en el mismo orden: no unas ni dividas renglones, "
    "no omitas palabras ni apellidos aunque se repitan, y no agregues tildes ni corrijas la ortograf\u00eda (si dice NESTOR, va NESTOR). "
    "Si la hoja trae una grilla con 'L\u00ednea 1', 'L\u00ednea 2', etc., cada l\u00ednea escrita es un rengl\u00f3n: "
    "la que empieza con FAMILIA es titulo_familia; cada l\u00ednea de nombre es una persona y la l\u00ednea de fechas que le sigue son sus fechas. "
    "Si hay un casillero Manzana, su valor va en seccion. "
    "Si en 'S\u00edmbolo religioso' hay una cruz dibujada, simb_izq es cruz. "
    "En 'Tipo de solicitud de grabaci\u00f3n' vale SOLO la opci\u00f3n marcada o rodeada: si la marcada es Nueva, nota_taller va vac\u00edo."
)


def _memorial(medida, ancho, alto):
    # Parque Memorial queda como esta hoy: lo resuelve core/layout.py sin cambios.
    return {
        "cliente": "memorial", "cliente_nombre": "Parque Memorial", "cliente_layout": "memorial",
        "medida": medida, "ancho_mm": ancho, "alto_mm": alto,
        "maquina": CNC, "motor": "layout_memorial", "estado": ACTIVO, "motivo": "", "ocr": OCR_HOJA,
    }


PERFILES = [
    _memorial("600x400", 600.0, 400.0),
    _memorial("340x340", 340.0, 340.0),
    _memorial("300x200", 300.0, 200.0),
    {
        # Diagrama JARDIN DE PAZ OESTE 600x400. Todo en Microsoft Sans Serif (orden del taller).
        "cliente": "jardin_paz_oeste", "cliente_nombre": "Jard\u00edn de Paz Oeste", "cliente_layout": None,
        "medida": "600x400", "ancho_mm": 600.0, "alto_mm": 400.0,
        "maquina": CNC, "motor": "cotas", "estado": ACTIVO, "motivo": "",
        "ocr": "La cruz va arriba a la izquierda y la ubicaci\u00f3n abajo a la izquierda. " + OCR_HOJA,
        # Si esta lista tiene algo, la vista previa avisa y el DXF pide confirmacion.
        "confirmar": [],
        "cotas": {
            "fuente": "micross",
            "eje_x": 355.0,
            "encabezado_desde_arriba": 22.0,
            "alto_encabezado": 23.0, "sep_encabezado_nombre": 27.0,
            "alto_nombre": 28.0, "sep_nombre_fecha": 10.0,
            "alto_fecha": 20.0, "sep_fecha_frase": 15.0,
            "alto_frase": 20.0,
            "cruz": {"posicion": "izq", "margen_lateral": 15.0, "margen_sup": 30.0,
                     "ancho": 76.0, "espesor": 6.0, "tramo_superior": 35.0,
                     "alto": 35.0 + 6.0 + 94.0},
            "ubicacion": {"lado": "izq", "margen_lateral": 10.0, "margen_inf": 20.0,
                          "alto_sector": 25.0, "alto_numero": 20.0},
        },
    },
    {
        # Diagrama JARDIN DE PAZ 400x600 (vertical). Todo en Microsoft Sans Serif.
        "cliente": "jardin_paz", "cliente_nombre": "Jard\u00edn de Paz", "cliente_layout": None,
        "medida": "400x600", "ancho_mm": 400.0, "alto_mm": 600.0,
        "maquina": CNC, "motor": "cotas", "estado": ACTIVO, "motivo": "",
        "ocr": "La placa es vertical: cruz arriba al centro y ubicaci\u00f3n abajo a la derecha, solo con n\u00fameros. " + OCR_HOJA,
        "confirmar": [],
        "cotas": {
            "fuente": "micross",
            "eje_x": 200.0,                                 # centrado en la placa
            "encabezado_desde_arriba": 10.0 + 80.0 + 10.0,  # borde -> cruz, alto de la cruz, cruz -> Q.E.P.D.
            "alto_encabezado": 23.0, "sep_encabezado_nombre": 10.0,
            "alto_nombre": 28.0, "sep_nombre_fecha": 10.0,
            "alto_fecha": 20.0, "sep_fecha_frase": 15.0,
            "alto_frase": 23.0,
            "cruz": {"posicion": "sup_centro", "margen_sup": 10.0,
                     "ancho": 40.0, "espesor": 5.0, "tramo_superior": 15.0, "alto": 80.0, "extremos_redondos": True},
            "ubicacion": {"lado": "der", "margen_lateral": 10.0, "margen_inf": 10.0,
                          "alto_sector": None, "alto_numero": 20.0},
        },
    },
    {
        "cliente": "aceros", "cliente_nombre": "Aceros (L\u00e1ser MOPA)", "cliente_layout": None,
        "medida": "250x50", "ancho_mm": 250.0, "alto_mm": 50.0,
        "maquina": LASER_MOPA, "motor": "cotas", "estado": PENDIENTE,
        "motivo": "Falta el diagrama de medidas de la chapa 250x50.",
        "ocr": "", "confirmar": [], "cotas": {},
    },
]


def orientacion(p):
    if p["ancho_mm"] > p["alto_mm"]:
        return "horizontal"
    if p["ancho_mm"] < p["alto_mm"]:
        return "vertical"
    return "cuadrada"


def listar_perfiles():
    """Datos publicos de cada perfil, para el selector de la web."""
    return [{
        "cliente": p["cliente"], "cliente_nombre": p["cliente_nombre"],
        "medida": p["medida"], "medida_nombre": "%g x %g mm" % (p["ancho_mm"], p["alto_mm"]),
        "ancho_mm": p["ancho_mm"], "alto_mm": p["alto_mm"], "orientacion": orientacion(p),
        "maquina": p["maquina"], "maquina_nombre": MAQUINAS[p["maquina"]],
        "estado": p["estado"], "motivo": p["motivo"],
    } for p in PERFILES]


def obtener_perfil(cliente, medida):
    c = (cliente or "").strip().lower()
    m = (medida or "").strip().lower().replace(" ", "")
    for p in PERFILES:
        if p["cliente"] == c and p["medida"] == m:
            return p
    return None


def exigir_perfil(cliente, medida):
    """Devuelve el perfil activo o lanza ValueError con un mensaje para el operador."""
    if not (cliente or "").strip() or not (medida or "").strip():
        raise ValueError("Falta elegir Cliente y Medida antes de continuar.")
    p = obtener_perfil(cliente, medida)
    if p is None:
        raise ValueError("No existe el perfil %s / %s en core/profiles.py." % (cliente, medida))
    if p["estado"] != ACTIVO:
        raise ValueError("%s %s todav\u00eda no est\u00e1 habilitado. %s" % (p["cliente_nombre"], p["medida"], p["motivo"]))
    return p


def contexto_ocr(p):
    """Contexto que se antepone al prompt de lectura de la orden."""
    return ("CONTEXTO (lo eligi\u00f3 el operador, no lo deduzcas de la imagen): cliente %s, placa de %g x %g mm (%s), m\u00e1quina %s. %s\n\n"
            % (p["cliente_nombre"], p["ancho_mm"], p["alto_mm"], orientacion(p), MAQUINAS[p["maquina"]], p["ocr"]))
