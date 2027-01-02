"""Que todo lo que se ve tenga que ver con lo que se cuenta: dibujos, lugares y sucesos salen de las palabras del guion."""
import re
from functools import lru_cache

from .dibujos import ATAJOS, _indice, _norm, _raiz, _toks
from .nombrados import NOMBRADOS

# palabra en español -> dibujo exacto. Solo palabras sin doble sentido.
_L = """
chocolate:chocolate bar|cacao:chocolate bar|chocolatina:chocolate bar|azucar:candy|dulce:candy|dulces:candy|caramelo:candy|leche:glass of milk|vainas:pea pod|granos:beans|grano:beans|fermentacion:bubbles|fermenta:bubbles|receptor:tongue|receptores:tongue|paladar:tongue|genetica:dna|geneticas:dna|genetico:dna|tostado:fire|tostar:fire|semilla:beans|semillas:beans|frijoles:beans
pan:bread|panes:bread|panaderia:baguette bread|masa:bread|harina:sheaf of rice|trigo:sheaf of rice|arroz:cooked rice|huevo:egg|huevos:egg|queso:cheese wedge|pizza:pizza|hamburguesa:hamburger|papas:potato|papa:potato|maiz:ear of corn|tomate:tomato|tomates:tomato|cebolla:onion|ajo:garlic|zanahoria:carrot|aguacate:avocado|limon:lemon|naranja:tangerine|naranjas:tangerine|platano:banana|platanos:banana|banano:banana|bananas:banana|manzana:red apple|manzanas:red apple|fresa:strawberry|fresas:strawberry|uvas:grapes|pina:pineapple|mango:mango|coco:coconut|sandia:watermelon|fruta:red apple|frutas:red apple|verduras:leafy green|verdura:leafy green|vegetales:leafy green|lechuga:leafy green|brocoli:broccoli|hongos:mushroom|helado:ice cream|helados:ice cream|galletas:cookie|torta:birthday cake|pastel:birthday cake|miel:honey pot|te:teacup without handle|cerveza:beer mug|vino:wine glass|licor:wine glass|alcohol:wine glass|jugo:beverage box|gaseosa:cup with straw|refresco:cup with straw|palomitas:popcorn|sopa:bowl with spoon|cuchara:spoon|cuchillo:kitchen knife|cuchillos:kitchen knife|sarten:cooking|aceite:jar|frasco:jar|frascos:jar|vaso:glass of milk|taza:hot beverage|botella:plastic bottle|mani:peanuts|pescado:fish
hierro:magnet|iman:magnet|imanes:magnet|enfriador:snowflake|frio:snowflake|congelado:ice|congelador:ice|helada:snowflake|calor:thermometer|caliente:fire|fuego:fire|llamas:fire|vapor:fog|niebla:fog|burbujas:bubbles|burbuja:bubbles|espuma:bubbles|gotas:droplet|gota:droplet|gotitas:droplet|humedad:droplet|saliva:droplet|sudor:droplet|lluvia:cloud with rain|nube:cloud|viento:wind face|aire:wind face|tornado:tornado|arcoiris:rainbow|relampago:high voltage|electricidad:high voltage|energia:high voltage|corriente:high voltage
moleculas:atom symbol|molecula:atom symbol|atomo:atom symbol|atomos:atom symbol|quimica:test tube|quimicos:test tube|quimico:test tube|reaccion:test tube|compuestos:test tube|acidez:test tube|acido:test tube|laboratorio:microscope|cientificos:microscope|microscopio:microscope|experimento:test tube|adn:dna|genes:dna|celulas:microbe|oxigeno:bubbles|gravedad:red apple|telescopio:telescope
diente:tooth|dientes:tooth|muela:tooth|muelas:tooth|esmalte:tooth|lengua:tongue|boca:mouth|nariz:nose|orejas:ear|oreja:ear|oidos:ear|ojo:eye|hueso:bone|pulmon:lungs|rinones:kidney|rinon:kidney|higado:liver|intestino:intestine|intestinos:intestine|nervios:brain|nervio:brain|musculo:flexed biceps|pies:foot|pierna:leg|piernas:leg|cabello:hair pick|pelo:hair pick|sueno:zzz|cansancio:zzz|siesta:zzz
champu:lotion bottle|cepillo:toothbrush|toalla:roll of paper|papel:roll of paper|espejo:mirror|espejos:mirror|vidrio:mirror|cristal:window|ropa:t shirt|camisa:t shirt|camiseta:t shirt|pantalon:jeans|pantalones:jeans|lana:yarn|algodon:yarn|fibras:yarn|hilos:thread|tela:t shirt|medias:socks|abrigo:coat|bufanda:scarf|lavadora:bubbles|detergente:lotion bottle|esponja:sponge|escoba:broom|plancha:fire
planta:potted plant|plantas:potted plant|flor:sunflower|flores:sunflower|hojas:leaf fluttering in wind|raices:seedling|bosque:evergreen tree|arboles:deciduous tree|jardin:house with garden|cultivo:seedling|plantacion:seedling|cosecha:sheaf of rice|campesino:tractor|tractor:tractor|perro:dog|perros:dog|gato:cat|gatos:cat|vaca:cow|vacas:cow|caballo:horse|gallina:chicken|pajaro:bird|pajaros:bird|aves:bird|pez:fish|peces:fish|tiburon:shark|ballena:whale|abeja:honeybee|abejas:honeybee|hormigas:ant|hormiga:ant|arana:spider|serpiente:snake|culebra:snake|mariposa:butterfly|insectos:bug|raton:mouse|elefante:elephant|leon:lion|mono:monkey
avion:airplane|aviones:airplane|alas:wing|ala:wing|piloto:airplane|helicoptero:helicopter|barco:sailboat|barcos:sailboat|tren:train|bus:bus|camion:delivery truck|camiones:delivery truck|semaforo:traffic light|carretera:motorway|gasolina:fuel pump|freno:stop sign|cohete:rocket|satelite:satellite|planeta:ringed planet|planetas:ringed planet|tierra:globe showing americas|luna:crescent moon|estrellas:star|estrella:star|espacio:milky way|mar:water wave|oceano:water wave|olas:water wave|rio:water wave|playa:beach with umbrella|montanas:snow capped mountain|volcan:volcano|terremoto:earthquake|temblor:earthquake|inundacion:flood|desierto:desert
colores:artist palette|color:artist palette|pintura:artist palette|rojo:red circle|azul:blue circle|verde:green circle|amarillo:yellow circle|logotipo:label|marca:label|marcas:label|precio:label|precios:label|producto:package|productos:package|paquete:package|compra:shopping cart|compras:shopping cart|comprar:shopping cart|tienda:convenience store|supermercado:shopping cart|negocio:convenience store|empresa:office building|empresas:office building|oficina:office building|oficinas:office building|fabrica:factory|reunion:collaboration|equipo:collaboration|equipos:collaboration|acuerdo:handshake|contrato:page facing up|informe:bar chart|datos:bar chart|estadisticas:bar chart|ahorro:money bag|ahorros:money bag|ahorrar:money bag|moneda:coin|monedas:coin|billetes:dollar banknote|deuda:credit card|deudas:credit card|tarjeta:credit card|premio:trophy|exito:trophy|objetivo:bullseye|objetivos:bullseye|culpable:magnifying glass tilted left|causa:magnifying glass tilted left|causas:magnifying glass tilted left|raiz:seedling|pregunta:red question mark|preguntas:red question mark|respuesta:light bulb|agenda:calendar|maletin:briefcase|silla:chair|impresora:printer|teclado:keyboard|mouse:computer mouse|internet:globe with meridians|wifi:wireless|bateria:battery|pila:battery|robot:robot|camara:camera|foto:camera|fotos:camera|video:video camera|television:television|televisor:television|radio:radio|audifonos:headphone|parlante:loudspeaker|volumen:loudspeaker|sonido:loudspeaker|sonidos:loudspeaker|musica:musical note|guitarra:guitar|voz:speaking head
escuela:school|colegio:school|estudiante:graduation cap|estudiantes:graduation cap|profesor:graduation cap|lapiz:pencil|cuaderno:notebook|libros:books|mapa:world map|historia:scroll|antiguo:classical building|romanos:classical building|egipcios:great pyramid of giza|piramides:great pyramid of giza|castillo:castle|balon:soccer ball|pelota:soccer ball|deporte:running shoe|ejercicio:running shoe|correr:running shoe|gimnasio:flexed biceps|juego:video game|juguete:teddy bear|juguetes:teddy bear|regalo:wrapped gift|globo:balloon|cumpleanos:birthday cake|martillo:hammer|tornillo:nut and bolt|tornillos:nut and bolt|sierra:carpentry saw|ladrillo:brick|ladrillos:brick|madera:wood|piedra:rock|piedras:rock|roca:rock|engranajes:gear|maquinas:gear|linterna:flashlight|vela:candle|botiquin:adhesive bandage|herida:adhesive bandage|venda:adhesive bandage|ambulancia:ambulance|bomberos:fire engine|policia:police car
"""
LEXICO = {**NOMBRADOS, **dict(x.split(":") for x in re.split(r"[|\n]", _L) if x.strip())}
for _p in ("clave", "claves", "volumen", "espacio", "masa", "arena", "historia", "raiz", "secreto", "aviso"):  # palabras con doble sentido
    LEXICO.pop(_p, None)


@lru_cache(None)
def _por_nombre():
    out = {}
    for h, peso, nombres, _, n in _indice():
        out[n] = h
        for a in nombres:
            if a and peso > -7:
                out.setdefault(a, h)
    return out


@lru_cache(None)
def exacto(texto):
    """El dibujo que ES lo que se pide, o None. Nunca uno «parecido»."""
    n = _norm(texto or "")
    if not n:
        return None
    idx = _por_nombre()
    for x in (n, " ".join(_raiz(t) for t in n.split())):
        for d in (LEXICO.get(x), ATAJOS.get(x), x):
            h = d and idx.get(_norm(d))
            if h:
                return h
    h = idx.get(_toks(n))
    if h:
        return h
    # «taza de café caliente», «chocolate bar melting»: vale si una de sus palabras es un dibujo propio
    for p in n.split():
        h = idx.get(_norm(LEXICO[p])) if p in LEXICO else None
        if h:
            return h
    return None


def dichos(texto):
    """Dibujos de lo que se nombra en el texto, en orden y sin repetir."""
    idx, out = _por_nombre(), []
    for p in _norm(texto).split():
        n = LEXICO.get(p)
        if n and p not in ("sal", "cuenta", "te") and idx.get(_norm(n)) and n not in out:
            out.append(n)
    return out


# ------------------------------------------------------------------ dónde pasa
_LUGARES = {
    "cocina": "cocina cocinar cocinas olla sarten estufa horno hornear receta nevera refrigerador ingredientes cuchillo hervir freir pan harina platano comida alimentos alimento chocolate huevo leche queso carne pollo recalentar plato cubiertos",
    "cultivo": "cultivo cultivos plantacion cosecha cosechar sembrar siembra agricultor agricultores campesino finca granja cacao cafetal vainas tractor suelo fertil abono trigo semillas",
    "tienda": "tienda supermercado comprar compra compras comprador compradores cliente clientes vender venden venta ventas vendedor producto productos precio precios empaque estante marca marcas descuento mostrador",
    "restaurante": "restaurante mesero menu comensal cena cenar almuerzo almorzar atraganta atragantarse atragantamiento bocado",
    "parque": "parque jugar juegan columpio banca pasear caminata trotar perro pelota amigos domingo",
    "bosque": "bosque bosques selva arboles hojas hongos excursion sendero acampar animales silvestre ardilla",
    "playa": "playa olas costa vacaciones bronceador",
    "mar": "mar oceano submarino peces coral tiburon ballena buceo buzo profundidad marea marino",
    "cielo": "avion aviones vuela vuelan volar vuelo alas ala piloto despega despegar aterriza aeropuerto sustentacion aerodinamica helicoptero turbina cielo nubes",
    "espacio": "planeta planetas estrellas galaxia astronauta cohete orbita universo luna satelite gravedad marte",
    "dormitorio": "dormir duermes duerme sueno cama almohada colchon despertar despiertas insomnio siesta pijama melatonina acostarte noche",
    "lavanderia": "ropa lavadora lavar lavarla secadora tela telas lana algodon fibra fibras encoge encoger detergente prenda prendas camiseta sueter tendedero",
    "bano": "bano ducha espejo espejos champu cabello pelo inodoro papel higienico lavamanos jabon toalla cepillarse espuma",
    "gimnasio": "ejercicio ejercicios gimnasio pesas musculo musculos entrenar entrenamiento estirar correr sudar fuerza",
    "cuerpo": "sangre celulas celula arterias arteria venas globulos anticuerpos defensas microbio bacterias virus organismo nervios neuronas hormonas hormona pulmones digestion intestino cerebro circulacion",
    "boca": "diente dientes muela muelas esmalte encia encias lengua saliva papilas gustativas sabor sabores amargo amargor amarga dulzor paladar caries mordes morder boca dental dentina",
    "nevado": "nieve nevado hielo helado congelar congela congelado glaciar invierno esquiar polo frio",
    "antiguo": "antigua antiguo antiguos antiguedad romanos roma egipcios egipto griegos imperio siglo siglos inventor invento inventaron medieval",
    "taller": "taller herramienta herramientas martillo tornillo taladro reparar arreglar carpintero mecanico motor tuerca madera",
    "laboratorio": "laboratorio quimica quimico molecula moleculas atomo atomos experimento cientificos reaccion reacciones acido acidez ph compuesto compuestos polifenoles enzima enzimas oxidacion microscopio sustancia sustancias tensioactivos proteinas",
    "oficina": "oficina oficinas jefe reunion reuniones equipo correo correos computador empleado empleados empresa empresas proyecto proyectos productividad escritorio gerente lider lideres colaboradores delegar tareas postura pantalla negocio flujo caja",
    "fabrica": "fabrica maquina maquinas maquinaria produccion operario operarios industrial ruido engranaje",
    "bodega": "bodega bodegas almacen inventario montacargas estanteria cajas paquetes despacho",
    "obra": "obra construccion albanil ladrillo ladrillos cemento andamio grua casco excavacion",
    "altura": "andamio arnes alturas techo tejado",
    "hospital": "hospital medico medicos doctor doctora clinica enfermera urgencias paciente vacuna vacunas inyeccion tratamiento receta antibiotico consulta",
    "escuela": "escuela colegio clase estudiante estudiantes profesor profesora estudiar examen aprender tarea cuaderno pizarra matematicas",
    "calle": "calle carro carros conducir manejar volante conductor semaforo trafico carretera peaton moto bicicleta cruzar anden ciudad choque",
    "campo": "campo pradera rio montana lluvia tormenta rayo rayos naturaleza abejas flores jardin",
    "piscina": "piscina nadar ahogamiento ahogar flotador salvavidas",
    "casa": "casa hogar sala familia sofa puerta ventana abuela abuelo hijos ninos enchufe cables tapete television mascota",
    "noche": "oscuridad oscuro nocturno luciernaga"}
PALABRAS = {k: set(v.split()) for k, v in _LUGARES.items()}


def puntos_lugar(texto):
    ps = _norm(texto).split()
    return {k: sum(1 if p in v else 0 for p in ps) for k, v in PALABRAS.items()}


def lugar_de(escena, tema):
    """El lugar que de verdad corresponde a lo que se narra; «tema» si no hay uno claro."""
    a, b, c = puntos_lugar(escena.get("narracion", "") + " " + " ".join(l["texto"] for l in escena.get("dialogo") or [])), puntos_lugar(escena.get("titulo", "")), puntos_lugar(tema)
    p = {k: a[k] + 1.5 * b[k] + .8 * min(2, c[k]) for k in a}
    k = max(p, key=p.get)
    return (k, p[k]) if p[k] >= 1.5 else ("tema", 0)


# ------------------------------------------------------------------ qué pasa alrededor
_SUCESOS = {
    "fuego": r"incendi\w+|fuego|llamas|quema\w*|arde\w*|tuesta\w*|tostar\w*|hoguera", "electricidad": r"electric\w+|cables?|enchufe\w*|descarga|corto circuito|cortocircuito", "derrame": r"derram\w+|charco|piso mojado|resbal\w+",
    "objeto_cae": r"(?:cae|cayo|solto|golpe)\b.*(?:herramienta|cabeza|objeto)|casco", "dinero": r"dinero|plata|ventas?|venden|ganan\w*|ahorr\w+|ingresos|sueldo|millones|intereses", "estres": r"estres\w*|agobi\w+|ansiedad|presion del trabajo|sobrecarg\w+",
    "corazon": r"corazon|latid\w+|infarto|pulso", "crecimiento": r"crec\w+|aument\w+|sub(?:e|en|ir)\b|mejor(?:a|an|ar)\b.*(?:venta|resultado|productiv)", "engranajes": r"proceso|engranaj\w+|mecanismo|maquin\w+|funciona por dentro",
    "alerta": r"peligro\w*|alerta|cuidado|riesgo\w*|emergencia\w*|senal(?:es)? de alarma|nunca ", "microbios": r"microbi\w+|bacteria\w*|virus|germen\w*|hongos|contagi\w+|infecc\w+", "mosquitos": r"mosquito\w*|zancudo\w*|dengue", "sol": r"\bsol\b|insolacion|bronce\w+|quemadura solar|rayos uv",
    "tormenta": r"tormenta|relampago\w*|truen\w*|aguacero", "gas": r"\bgas(?:es)?\b|humo|monoxido|vapores toxicos", "trafico": r"trafico|carros?|carretera|conduc\w+|volante|vehiculo\w*", "salpica": r"hirviendo|salpica\w*|aceite caliente",
    "idea": r"idea|solucion|descubr\w+|respuesta|secreto|clave es|truco", "caida": r"andamio|altura|arnes|techo", "caida_frenada": r"arnes"}


def suceso_vale(suceso, texto):
    return suceso in _SUCESOS and bool(re.search(r"(?<!\w)(?:" + _SUCESOS[suceso] + ")", _norm(texto)))


_DONDE = {"cocina": "cocina", "nevera": "cocina", "lava": "bano", "duerme_cama": "dormitorio", "computador": "oficina", "presenta": "oficina", "medico": "hospital", "vacunan": "hospital", "nada": "piscina", "come": "restaurante", "abre_ventana": "casa", "abraza": "casa"}
_ACCIONES = {
    "duerme": r"duerm\w+|dormi\w+|sueno|siesta", "sentado": r"senta\w+|silla", "escribe": r"escrib\w+|computador|correo\w*|informe", "levanta_mal": r"levant\w+|carg\w+|espalda|peso", "levanta_bien": r"levant\w+|carg\w+|espalda|peso",
    "empuja": r"empuj\w+", "trepa": r"trep\w+|escalera\w*|sub\w+", "resbala": r"resbal\w+|moja\w+|piso", "cae": r"ca(?:e|er|ida|yo)\w*", "patea": r"pate\w+|balon|futbol", "corre": r"corr\w+|carrera", "baila": r"bail\w+|music\w+",
    "agachado": r"agach\w+|piso|suelo", "carga": r"carg\w+|llev\w+|caja\w*", "suda": r"sud\w+|calor", "bebe": r"beb\w+|tom\w+|agua|cafe", "telefono": r"telefono|celular|emergencias?|ambulancia", "limpia": r"limpi\w+|lav\w+|barr\w+", "duele": r"duel\w+|dolor\w*|lastim\w+",
    "manipula": r"repar\w+|arregl\w+|herramienta\w*|ajust\w+|maquina\w*", "cuenta_dinero": r"dinero|plata|ahorr\w+|gan\w+|vend\w+", "pide_ayuda": r"ayuda|emergencia|socorro", "bosteza": r"sueno|cansa\w+|aburr\w+", "corazon": r"corazon|cuid\w+|quer\w+"}


def accion_vale(a, texto):
    """La IA a veces pone al muñeco a manejar en medio de un cultivo: una acción solo sale si la voz la menciona."""
    from .utileria import UTILERIA, accion_de
    if a in UTILERIA or a == "vacunan":
        return accion_de(texto) == a
    return a not in _ACCIONES or bool(re.search(r"(?<!\w)(?:" + _ACCIONES[a] + r")(?!\w)", _norm(texto)))


def contextualizar(g, tema="", libre=False):
    """Último paso del guion. `libre`: lo escribió la IA, así que se comprueba todo; si no, solo se varían los fondos."""
    tema = f"{g.get('titulo', '')} {tema}"
    todo = " ".join([tema] + [e.get("narracion", "") for e in g["escenas"]])
    cuenta = {}
    for n in dichos(tema) * 4 + [n for e in g["escenas"] for n in dichos(e.get("titulo", "") + " " + e.get("narracion", ""))]:
        cuenta[n] = cuenta.get(n, 0) + 1
    propios = sorted(cuenta, key=lambda n: -cuenta[n])  # los dibujos que mejor cuentan el tema
    base = g["escenas"][0].get("fondo") if not libre else None
    from .utileria import accion_de
    from .video import frases_de
    from .actuacion import acto_de
    fr_de = frases_de
    anteriores = []
    for i, e in enumerate(g["escenas"]):
        dice = e.get("titulo", "") + " " + e.get("narracion", "") + " " + " ".join(l["texto"] for l in e.get("dialogo") or [])
        mios = dichos(dice)
        if libre:
            usados, els = set(), []
            reserva = [n for n in mios + (propios if e["tipo"] in ("portada", "resumen") or not mios else [])]
            for x in e.get("elementos") or []:
                h = exacto(x.get("texto")) or exacto(x.get("dibujo"))
                nombre = _nombre(h)
                if not nombre or nombre in usados:
                    nombre = next((_norm(n) for n in reserva if _norm(n) not in usados), None)
                if nombre:
                    usados.add(nombre)
                    els.append({"dibujo": nombre, "texto": x.get("texto", "")})
                elif e["tipo"] in ("resumen", "pasos", "mal_bien", "compara") and x.get("texto"):
                    els.append({"dibujo": "", "texto": x["texto"]})
            e["elementos"] = els
            for c in ("accion", "accion_bien"):
                if e.get(c) and not accion_vale(e[c], dice):
                    e[c] = "explica" if c == "accion" else "celebra"
            if e.get("accion") == e.get("accion_bien") or (e["tipo"] == "mal_bien" and e.get("accion") == "explica"):
                e["accion"] = "duda"
            fr = frases_de(e.get("narracion", ""))
            gestos = ("explica", "senala", "piensa", "explica", "senala_arriba")
            pide, e["actos"] = list(e.get("actos") or []), []
            for j, f in enumerate(fr):  # un gesto por frase: el que pide la voz; si no, el de la IA; y nunca dos iguales seguidos
                oido = next((x[0] for x in map(acto_de, _norm(f).split()) if x), None)
                if oido == "telefono" and not re.search(r"telefono|celular|emergencia|ambulancia|medico", _norm(f)):
                    oido = None  # «compuestos llamados…» no es llamar
                a = oido or (pide[j] if j < len(pide) and accion_vale(pide[j], f) else None) or gestos[(i + j) % 5]
                if e["actos"][-1:] == [a]:
                    a = next(g2 for g2 in gestos[(i + j) % 5:] + gestos if g2 != a)
                e["actos"].append(a)
            if e.get("objeto"):
                e["objeto"] = _nombre(exacto(e["objeto"])) or ""
            if e.get("suceso") not in (None, "", "ninguno") and not suceso_vale(e["suceso"], dice):
                e["suceso"] = "ninguno"
        # ---- el lugar
        l, p = lugar_de(e, tema)
        if p == 0 and not libre and base:
            l = e.get("fondo") or base
        if e["tipo"] in ("portada", "resumen", "cierre") or (p == 0 and libre):
            q = puntos_lugar(todo)
            k = max(q, key=q.get)
            l, p = (k, q[k]) if q[k] >= 2 else ("tema", 0)
        if not libre and base not in (None, "", "nada") and (p < 3 or e.get("suceso") not in (None, "", "ninguno")):
            l = e.get("fondo") or base  # en los guiones propios el lugar ya está bien puesto
        fijo = e.get("suceso") not in (None, "", "ninguno", "idea", "alerta") or l == "altura"
        if (anteriores[-1:] == [l] or anteriores.count(l) >= 5) and not fijo and l != "tema" and (len(mios) >= 2 or len(propios) >= 2):
            l = "tema"  # dos escenas seguidas no llevan el mismo fondo
        # lo que hace el muñeco también manda: nadie maneja dentro de una sala
        hace = [a for a in map(accion_de, fr_de(e.get("narracion", ""))) if a]
        if e["tipo"] in ("actua", "explica", "dato", "pasos") and not fijo and hace:
            if "maneja" in hace:
                l = "calle"
            elif l == "tema":
                l = _DONDE.get(hace[0], l)
        e["fondo"] = l
        anteriores.append(l)
        e["ambiente"] = [n for n in dict.fromkeys(mios + propios)][:6]
        e["toma"] = anteriores.count(l) - 1  # cada vez que se repite un lugar, se ve desde otro lado
    return g


@lru_cache(None)
def _nombre(h):
    return next((x[4] for x in _indice() if x[0] == h), None) if h else None
