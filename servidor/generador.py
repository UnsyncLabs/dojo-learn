# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
"""Generate and verify practice challenges with AI.

Flujo:
1. Se le pide al proveedor un reto con un formato fijo (JSON Schema): enunciado,
   pistas, solución, casos de prueba y 2 o 3 "trampas" (soluciones mal hechas
   a propósito, con errores típicos de principiante).
2. El servidor NO se fía: ejecuta la solución (aislada con bubblewrap) en cada
   caso y exige la salida exacta; y exige que cada trampa falle algún caso.
   Si una trampa pasa todo, los casos no detectan ese error: son flojos.
3. Si algo falla, se le devuelve el motivo al proveedor y se reintenta una vez.
4. Si pasa, se guarda en retos/<id>.yaml con `origen: generado`.

"""

import json
from datetime import date

from servidor import ejecutor, ia, i18n, lenguajes, perfil
from servidor import rutas as modulo_rutas
from servidor import retos as modulo_retos

TIMEOUT_S = 240
INTENTOS = 2

ESQUEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["titulo", "tema", "enunciado", "codigo_inicial", "pistas",
                 "solucion", "casos", "trampas"],
    "properties": {
        "titulo": {"type": "string", "maxLength": 60},
        "tema": {"type": "string", "maxLength": 60},
        "enunciado": {"type": "string"},
        "codigo_inicial": {"type": "string"},
        "pistas": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 4},
        "solucion": {"type": "string"},
        "casos": {
            "type": "array", "minItems": 1, "maxItems": 5,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["entrada", "salida_esperada"],
                "properties": {
                    "entrada": {"type": "array", "items": {"type": "string"}},
                    "salida_esperada": {"type": "string"},
                },
            },
        },
        "trampas": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 3},
    },
}

PROMPT_SISTEMA = """Diseñas retos cortos de práctica de programación para un principiante que \
aprende solo siguiendo una ruta de estudio (un libro o una ruta propia). Te dicen el lenguaje, la \
unidad y qué conceptos puede usar. Sé consistente con los nombres de variables. \
Devuelves SOLO el objeto JSON pedido.

Cómo es un buen reto:
- Se resuelve en 8 a 30 líneas. Un solo programa (script), no varios archivos.
- Usa SOLO los conceptos permitidos que se te indican (los de la unidad y las anteriores). Nada \
de construcciones más avanzadas (en Python: comprensiones, lambda, clases, f-strings...) si no \
están en la lista.
- Si te pasan puntos débiles del alumno y encajan con la unidad, haz que el reto los practique.
- El enunciado va en markdown: una frase de contexto y luego pasos numerados (`1.`, `2.`...) \
en **negrita** el nombre del paso. Nombra exactamente las variables que hay que crear.
- Di en el enunciado el texto EXACTO de cada print que no sea una lista o un diccionario \
impreso directamente. La salida tiene que ser determinista: nada de random sin random.seed() \
fijo, nada de fechas ni horas.
- Si usa input(), cada caso trae en `entrada` las líneas que devolverá input(), en orden. El \
texto del prompt de input() NO aparece en la salida esperada. Si no usa input(), `entrada` va vacía.
- Casos: el primero es el normal. Si hay input(), añade casos que prueben las ramas importantes \
(entrada inválida, límites). Si no hay input(), basta un caso.
- `salida_esperada` es exactamente lo que imprime la solución (listas con la representación de \
Python: ['a', 'b']), terminando en salto de línea.
- `pistas`: 2 a 4, de menos a más detalle. El alumno NO quiere soluciones: cada pista nombra \
el concepto o la función a usar, o hace una pregunta que le haga pensar. Nunca escribas código ni \
describas el algoritmo paso a paso (nada de "empieza con x = 0 y cambia si..."). La última pista \
puede señalar la trampa típica del reto, sin resolverla.
- `trampas`: 2 o 3 programas completos con errores típicos de principiante para ESTE reto \
(índice equivocado por uno, olvidar un caso, confundir remove y pop, no validar la entrada...). \
Cada trampa tiene que fallar al menos un caso: si no, añade un caso que la detecte.
- `codigo_inicial`: normalmente "". Sólo pon código si el reto parte de datos ya dados."""


def _prompt(ruta: dict, numero: int, tema: str, dificultad: str, titulos: list[str],
            debiles: dict | None, seccion: dict | None = None) -> str:
    u = modulo_rutas.unidad(ruta, numero)
    language = ruta["lenguaje"]
    lenguaje = lenguajes.LENGUAJES[language]["nombre"]
    rust = ("\nRust: un archivo .rs, edición 2021 y sólo biblioteca estándar. "
            "Incluye fn main en solución y trampas. Lee las líneas de entrada desde stdin, "
            "sin imprimir un prompt, y escribe la salida con println!. Cada trampa debe compilar. "
            "Aplica las indicaciones de input() y print() a sus equivalentes en Rust.\n"
            if language == "rust" else "")
    debil = ""
    if debiles and (debiles.get("errores") or debiles.get("temas")):
        errores = ", ".join(f"{e['tipo']} ({e['veces']})" for e in debiles.get("errores", []))
        temas = ", ".join(t["tema"] for t in debiles.get("temas", []))
        debil = f"\nPuntos débiles del alumno: errores frecuentes {errores or 'ninguno'}; temas con más fallos: {temas or 'ninguno'}\n"
    del_libro = ""
    if seccion:
        del_libro = (f"\nEl alumno no entendió bien esta sección del libro y quiere practicarla con "
                     f"un reto nuevo. El reto debe practicar EXACTAMENTE lo que explica la sección, "
                     f"con otro contexto y otros datos (no copies los ejemplos del libro). Si la "
                     f"sección es un ejercicio del libro, haz uno parecido pero más guiado.\n"
                     f"Sección: {seccion['titulo']}\nTexto de la sección (extracto, en inglés):\n"
                     f"{seccion['texto'][:4000]}\n")
    return f"""Crea un reto nuevo.

Lenguaje: {lenguaje}{rust}
Ruta: {ruta['titulo']}
Unidad {numero}: {u['titulo']}. {u['resumen']}
Temas de esta unidad: {", ".join(u['temas'])}
El reto debe practicar sobre todo lo de esta unidad.
Tema pedido: {tema or "elige tú uno de la unidad"}{del_libro}
Dificultad: {dificultad} (facil = 1 o 2 conceptos, medio = combinar 3 o 4, dificil = un \
problema pequeño con varios pasos y algún caso borde)
{debil}
Conceptos permitidos (sólo estos, de esta unidad y las anteriores):
{modulo_rutas.descripcion_hasta(ruta, numero)}

Retos que ya existen (no repitas la idea): {", ".join(titulos) or "ninguno"}
"""


def _armar(datos: dict, ruta_id: str, unit: dict, dificultad: str, existentes) -> dict:
    """Convierte la respuesta del proveedor en un reto con el formato del catálogo."""
    number = unit["numero"]
    reto = {
        "id": modulo_retos.id_libre(number, datos["titulo"], existentes),
        "titulo": datos["titulo"].strip(),
        "ruta": ruta_id,
        "unidad": number,
        "unidad_id": unit["id"],
        "tema": datos["tema"].strip(),
        "dificultad": dificultad,
        "origen": f"generado {date.today().isoformat()}",
        "enunciado": datos["enunciado"].strip() + "\n",
        "codigo_inicial": datos["codigo_inicial"],
        "casos": [{"entrada": c["entrada"],
                   "salida_esperada": c["salida_esperada"].rstrip("\n") + "\n"
                   if c["salida_esperada"].strip() else ""}
                  for c in datos["casos"]],
        "pistas": datos["pistas"],
        "solucion": datos["solucion"].rstrip() + "\n",
        "trampas": [t.rstrip() + "\n" for t in datos["trampas"]],
    }
    return modulo_retos.normalizar_reto(reto, "generado")


def generar(ruta: dict, numero: int, tema: str, dificultad: str, retos: dict,
            debiles: dict | None = None, seccion: dict | None = None, idioma: str = "es") -> tuple[dict, list[str]]:
    """Genera, valida y guarda un reto. Devuelve (reto, notas de los intentos).

    Lanza ia.ErrorIA si falla el proveedor y ValueError si tras los
    intentos el reto sigue sin pasar la validación.
    """
    language = lenguajes.info(ruta.get("lenguaje"))
    if not language:
        raise ValueError("esta ruta no tiene un lenguaje con retos")
    ruta = i18n.content(ruta, idioma)
    unit = modulo_rutas.unidad(ruta, numero)
    if unit is None:
        raise ValueError(f"la ruta no tiene la unidad {numero}")
    ejecutor.require_isolation()
    if not language["disponible"]:
        raise ValueError("esta ruta no tiene un lenguaje con retos")
    titulos = [i18n.resolver(r["titulo"], idioma)[0] for r in retos.values() if r["ruta"] == ruta["id"]]
    prompt = _prompt(ruta, numero, tema, dificultad, titulos, debiles, seccion)
    prompt += "\n" + perfil.practice_context(perfil.load_profile())
    notas = []
    for intento in range(1, INTENTOS + 1):
        datos = ia.completar(prompt, PROMPT_SISTEMA,
                        esquema=ESQUEMA, nivel="listo", idioma=idioma, timeout_s=TIMEOUT_S)
        reto = _armar(datos, ruta["id"], unit, dificultad, retos)
        problemas = modulo_retos.validar(reto, ruta["lenguaje"])
        if not problemas:
            modulo_retos.guardar_reto(reto)
            return reto, notas
        notas.append(f"intento {intento}: " + "; ".join(problemas))
        # Segundo intento: se le enseña al proveedor qué falló para que lo corrija.
        prompt += ("\n\nTu intento anterior:\n" + json.dumps(datos, ensure_ascii=False)
                   + "\n\nNO pasó la validación automática. Problemas:\n- "
                   + "\n- ".join(problemas)
                   + "\n\nCorrige el reto (puedes cambiar casos, salidas esperadas, trampas o "
                     "solución) y devuélvelo entero.")
    raise ValueError("el reto generado no pasó la validación: " + " | ".join(notas))
