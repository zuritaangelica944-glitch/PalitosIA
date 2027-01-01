"""Palabras que, al decirse, hacen aparecer su dibujo."""
import re

from .palabras import _norm

_D = """agua:droplet|jabon:soap|manos:raised hand|celular:mobile phone|telefono:telephone|mensaje:chats|carro:automobile|carros:automobile|moto:motorcycle|bicicleta:bicycle|casa:house|puerta:door|ventana:window|cama:bed|silla:chair|mesa:chair|ducha:shower|bano:toilet|balde:bucket|banera:bathtub|florero:potted plant|llanta:wheel|lluvia:cloud with rain|nubes:cloud|arbol:deciduous tree|arena:beach with umbrella|sol:sun|sombra:umbrella on ground|sombrero:woman s hat|gafas:sunglasses|crema:lotion bottle|protector:lotion bottle|repelente:lotion bottle|noche:crescent moon|rayo:high voltage|rayos:high voltage|trueno:cloud with lightning|postes:electric plug|metal:link|tuberias:shower|cables:electric plug|cable:electric plug|enchufe:electric plug|extension:electric plug|candado:locked|cinta:roll of paper|fuego:fire|incendio:fire|humo:fog|alarma:bell|extintor:fire extinguisher|ascensor:elevator|escaleras:stairway|salida:emergency exit|calentador:fire|estufa:cooking|olla:pot of food|parrilla:meat on bone|nevera:snowflake|hielo:ice|mantequilla:butter|pano:roll of paper|anillos:ring|comida:pot of food|ensalada:green salad|pollo:poultry leg|carne:cut of meat|sal:salt|cafe:hot beverage|cerebro:brain|corazon:red heart|sangre:drop of blood|huesos:bone|hueso:bone|columna:bone|cadera:bone|musculos:flexed biceps|estomago:stomach|barriga:stomach|pulmones:lungs|ojos:eye|vista:eye|oido:ear|cabeza:headache|piel:raised hand|defensas:shield|microbio:microbe|microbios:microbe|germenes:microbe|bacterias:microbe|virus:microbe|mosquito:mosquito|mosquitos:mosquito|fiebre:thermometer|temperatura:thermometer|termometro:thermometer|pastillas:pill|pastilla:pill|aspirina:pill|ibuprofeno:pill|antibiotico:pill|medicamento:pill|vacuna:syringe|medico:stethoscope|medicos:stethoscope|hospital:hospital|urgencias:ambulance|emergencias:ambulance|ambulancia:ambulance|suero:plastic bottle|liquidos:glass of milk|liquido:droplet|ampollas:adhesive bandage|dinero:money bag|plata:money bag|millones:money bag|caja:money bag|intereses:coin|sueldo:dollar banknote|nomina:dollar banknote|credito:credit card|cuenta:bank|cuentas:bank|banco:bank|factura:receipt|ventas:chart increasing|ganancia:chart increasing|cliente:handshake|clientes:handshake|reloj:alarm clock|hora:alarm clock|minutos:stopwatch|minuto:stopwatch|segundos:stopwatch|dias:calendar|semana:calendar|mes:calendar|ano:calendar|anos:calendar|fecha:calendar|correo:envelope|correos:envelope|clave:key|claves:key|archivo:paperclip|computador:laptop|pantalla:laptop|redes:mobile phone|papel:memo|hoja:memo|lista:clipboard|tareas:clipboard|pendientes:clipboard|libro:open book|examen:memo|casco:rescue worker s helmet|arnes:safety vest|guantes:gloves|chaleco:safety vest|herramienta:hammer|escalera:ladder|andamio:ladder|cajas:package|caja_:package|carretilla:shopping cart|zapato:hiking boot|zapatos:running shoe|suela:running shoe|tapete:roll of paper|luz:light bulb|idea:light bulb|aviso:warning|peligro:warning|etiqueta:label|blanqueador:bucket|vinagre:glass bottle|botellas:plastic bottle|cigarrillo:cigarette|cigarrillos:cigarette|nicotina:cigarette|vapeo:fog|tigre:tiger face|montana:snow capped mountain|nieve:snowflake|nino:child|ninos:child|bebe:baby|bebes:baby|familia:family|amigo:people hugging|silencio:muted speaker|ruido:loudspeaker|musica:musical note|maquina:gear|basura:wastebasket|piscina:person swimming|chaleco_salvavidas:ring buoy|ropa:t shirt|toldillo:bed|lunar:magnifying glass tilted left|lunares:magnifying glass tilted left|meta:bullseye|metas:bullseye|jefe:necktie|avion:airplane|motor:gear|neuronas:brain|memoria:brain|mente:brain"""
NOMBRADOS = dict(x.split(":") for x in _D.split("|"))


def nombrado(palabra, lugar=""):
    p = _norm(palabra)
    if p in ("caja", "cajas") and lugar in ("bodega", "fabrica", "obra"):
        return "package"
    if p == "sal" or (p == "cuenta" and lugar != "oficina") or (p in ("caja", "cuentas") and lugar != "oficina"):
        return None  # «sal de ahí», «date cuenta»…
    return NOMBRADOS.get(p)


# cosas que sí caben en una mano
_GRANDE = re.compile(r"house|building|hospital|automobile|bus|tree|mountain|globe|sun$|cloud|window|door|bed|bath|toilet|elevator|stair|exit|assembly|castle|ship|train|motorway|parking|shower|road|swimming|family|hugging|speaking|arrow|check|cross|entry|warning|question|brain|heart|bone|eye|ear|lungs|stomach|hand|bullseye|fog|fire$|wind|high voltage|bank$|chart|wireless|water wave|zzz|ache|face|mosquito|microbe|ambulance|sign|tiger|beach|shield|cook|kitchen|calendar")


def de_mano(nombre):
    return not _GRANDE.search(nombre or "")
