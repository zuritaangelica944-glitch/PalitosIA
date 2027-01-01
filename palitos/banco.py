"""Temas propios con sus datos clave ya verificados: la app los usa sola, sin que nadie escriba guiones.

(categoría, tema, lugar, accesorios, sucesos sugeridos, hechos correctos)
"""
T = [
 # --- riesgos laborales
 ("riesgos", "Por qué el arnés salva vidas en trabajos en altura", "altura", "casco chaleco arnes", "caida caida_frenada", "Una caída libre de unos cinco metros dura cerca de un segundo: no da tiempo de agarrarse. | El arnés solo protege si está enganchado a un punto de anclaje resistente. | El absorbedor de energía se estira y reduce la fuerza del frenado. | El arnés reparte la fuerza entre muslos, pecho y hombros. | Antes de usarlo se revisan correas, costuras y hebillas; si ya frenó una caída, se retira."),
 ("riesgos", "Cómo levantar una caja sin lastimarte la espalda", "bodega", "chaleco guantes", "ninguno", "Doblar la espalda para levantar carga aumenta mucho la presión sobre los discos de la columna. | Acércate, separa los pies y dobla las rodillas. | Mantén la carga pegada al cuerpo: lejos del cuerpo pesa más para la espalda. | Levanta con la fuerza de las piernas y no gires el tronco; mueve los pies. | Si pesa demasiado, pide ayuda o usa una carretilla."),
 ("riesgos", "Por qué el casco no se quita ni un minuto en la obra", "obra", "casco chaleco", "objeto_cae", "Una herramienta pequeña que cae desde varios pisos llega con mucha energía. | La parte dura del casco reparte el golpe y las correas internas lo amortiguan. | Un casco que ya recibió un golpe fuerte debe cambiarse, aunque no se vea roto. | El sol y los químicos también lo desgastan; tiene fecha de vida útil. | Debe quedar ajustado para que no se caiga al agacharse."),
 ("riesgos", "Resbalones y caídas: el accidente más tonto y más común", "fabrica", "", "derrame", "Las caídas al mismo nivel están entre los accidentes de trabajo más frecuentes. | Un derrame pequeño basta para perder el agarre del zapato. | Quien ve el derrame lo señaliza y lo limpia o avisa; no lo deja para otro. | Los pasillos deben estar libres de cables y cajas. | Zapato cerrado con suela antideslizante y buena luz evitan muchas caídas."),
 ("riesgos", "Riesgo eléctrico: lo que no ves también te toca", "fabrica", "casco guantes gafas", "electricidad", "La electricidad busca el camino a tierra, y tu cuerpo puede ser ese camino. | El agua y la humedad bajan la resistencia de la piel. | Antes de reparar se corta la energía, se bloquea con candado, se etiqueta y se comprueba que no hay tensión. | Un cable pelado o un enchufe caliente se reporta y no se usa. | Si alguien queda pegado a la corriente, no lo toques: corta la energía y pide ayuda."),
 ("riesgos", "El ruido te roba el oído sin que duela", "fabrica", "casco orejeras chaleco", "engranajes", "La pérdida de audición por ruido suele ser lenta, no duele y es permanente. | Dentro del oído hay células diminutas que no vuelven a crecer cuando se dañan. | Si tienes que gritar para que te oigan a un metro, el ruido probablemente es dañino. | Los protectores solo sirven si se usan bien puestos todo el tiempo de exposición. | Alejarse de la máquina y descansar del ruido también protege."),
 ("riesgos", "Qué hacer si empieza un incendio en el trabajo", "oficina", "", "fuego alerta", "Avisar y activar la alarma es lo primero. | El humo es lo más peligroso: puede intoxicar antes de que llegue el fuego. | Se sale agachado, porque el aire más limpio está cerca del piso. | Nunca uses el ascensor; usa las escaleras y ve al punto de encuentro. | El extintor es solo para fuegos pequeños, con una salida a tu espalda y si sabes usarlo."),
 ("riesgos", "Cómo se usa un extintor en cuatro pasos", "fabrica", "casco", "fuego", "Hala el pasador de seguridad. | Apunta a la base del fuego, no a las llamas. | Aprieta la manija. | Mueve la boquilla de lado a lado. | Un extintor portátil dura pocos segundos; si el fuego crece, sal y llama a los bomberos."),
 ("riesgos", "Escaleras portátiles: la regla de los tres puntos", "obra", "casco chaleco", "caida", "Siempre tres puntos de contacto: dos pies y una mano, o dos manos y un pie. | Una escalera recta se apoya con un metro de separación por cada cuatro de altura. | Debe sobresalir cerca de un metro por encima del lugar al que subes. | Se sube y se baja de frente a la escalera, sin cargar cosas en las manos. | No uses los últimos peldaños ni te estires hacia los lados."),
 ("riesgos", "Productos químicos: lee la etiqueta antes que nada", "laboratorio", "gafas guantes bata", "alerta", "La etiqueta y sus pictogramas dicen cuál es el peligro. | Nunca pases un químico a una botella de bebida: causa intoxicaciones por confusión. | Mezclar blanqueador con amoniaco o con ácidos libera gases tóxicos. | Si cae en los ojos, se lava con abundante agua por al menos quince minutos y se busca atención. | La hoja de seguridad explica cómo guardarlo y qué hacer en una emergencia."),
 ("riesgos", "Cansancio al volante: el riesgo que cierra los ojos", "calle", "", "alerta", "Con sueño reaccionas más lento, parecido a haber bebido alcohol. | Puedes tener microsueños de pocos segundos sin darte cuenta. | A noventa kilómetros por hora, en cuatro segundos recorres cien metros. | Subir la música o abrir la ventana no quita el sueño. | Lo que funciona es parar, descansar y dormir bien antes de viajar."),
 ("riesgos", "Montacargas: por qué nunca debes ponerte detrás", "bodega", "casco chaleco", "alerta", "El conductor tiene puntos ciegos, sobre todo con carga alta. | La parte de atrás gira muy abierto y puede golpear a quien esté cerca. | Haz contacto visual con el conductor antes de cruzar. | Camina solo por las zonas demarcadas. | Nadie se sube a las horquillas ni pasa por debajo de la carga."),
 ("riesgos", "Reportar un casi accidente evita el siguiente", "fabrica", "casco chaleco", "objeto_cae idea", "Un casi accidente es un aviso gratis: pasó, pero nadie salió herido. | Detrás de muchos accidentes graves hubo avisos que nadie reportó. | Se reporta qué pasó, dónde y qué lo causó. | La meta es corregir la causa, no buscar culpables. | Lo que se corrige hoy no lastima a un compañero mañana."),
 # --- salud
 ("salud", "Pausas activas: cinco minutos que tu cuerpo agradece", "oficina", "corbata", "corazon", "Estar sentado muchas horas seguidas se asocia con más riesgo de enfermedades del corazón. | Los músculos quietos se tensan y el cuello y la espalda lo sienten. | Levantarte unos minutos cada hora ya ayuda. | Mueve cuello, hombros, muñecas y piernas con suavidad, sin dolor. | Mirar lejos por veinte segundos cada veinte minutos descansa los ojos."),
 ("salud", "Lavarse las manos bien: los veinte segundos que importan", "hospital", "", "microbios", "El jabón despega la grasa donde se agarran los microbios. | Se frota durante al menos veinte segundos. | Los olvidados son los pulgares, entre los dedos y debajo de las uñas. | Se hace antes de comer y después de ir al baño, toser o tocar superficies compartidas. | Secarse bien también cuenta: la humedad facilita que pasen gérmenes."),
 ("salud", "Qué le hace el estrés a tu cuerpo", "oficina", "corbata", "estres corazon", "El estrés es una alarma útil: acelera el corazón y prepara los músculos. | El problema es cuando la alarma no se apaga durante semanas. | Entonces afecta el sueño, la digestión, la concentración y las defensas. | Respirar lento, moverse, dormir y hablar con alguien ayudan a bajarla. | Si no te deja vivir con normalidad, busca ayuda profesional."),
 ("salud", "Por qué dormir bien es parte de tu trabajo", "noche", "", "ninguno", "La mayoría de adultos necesita al menos siete horas. | Mientras duermes, el cerebro ordena lo que aprendiste. | Con poco sueño hay más errores y más accidentes. | La luz brillante y las pantallas antes de dormir retrasan el sueño. | Acostarte y levantarte a la misma hora es de lo que más ayuda."),
 ("salud", "Tomar agua en el trabajo: tu cuerpo avisa tarde", "obra", "casco chaleco", "ninguno", "Cuando sientes sed, ya empezó a faltarte agua. | Con calor y esfuerzo se pierde mucha agua por el sudor. | La orina oscura suele ser señal de que falta agua. | Con calor es mejor tomar poco y seguido que mucho de una vez. | Mareo, confusión o dejar de sudar con mucho calor es una emergencia."),
 ("salud", "Golpe de calor: señales para actuar rápido", "campo", "", "alerta", "El golpe de calor ocurre cuando el cuerpo ya no logra enfriarse. | Señales: temperatura muy alta, confusión, piel caliente y a veces desmayo. | Es una emergencia: hay que llamar al servicio de emergencias. | Mientras llega la ayuda, lleva a la persona a la sombra y enfríala con agua y aire. | Se previene con sombra, agua y descansos, sobre todo los primeros días de calor."),
 ("salud", "Tu postura frente al computador, en un minuto", "oficina", "corbata", "ninguno", "La parte de arriba de la pantalla va a la altura de los ojos. | La pantalla queda a un brazo de distancia. | Codos cerca del cuerpo y doblados en ángulo recto. | Pies apoyados en el piso y espalda con apoyo. | La mejor postura es la siguiente: cambia de posición seguido."),
 ("salud", "Presión alta: el enemigo que no avisa", "hospital", "", "corazon", "La presión alta casi nunca da síntomas. | La única forma de saberlo es medirla. | Con los años daña arterias, corazón, cerebro y riñones. | Menos sal, más movimiento y no fumar ayudan a controlarla. | Los medicamentos los decide y los ajusta el médico."),
 ("salud", "Señales de un derrame cerebral que debes reconocer", "casa", "", "alerta", "La cara se cae de un lado al sonreír. | Un brazo pierde fuerza y no se sostiene arriba. | El habla se enreda o no sale. | Si ves una sola de estas señales, llama a emergencias de inmediato. | Anota la hora en que empezó: los tratamientos dependen del tiempo."),
 ("salud", "Qué hacer si alguien se atraganta", "cocina", "", "alerta", "Si puede toser o hablar, anímalo a seguir tosiendo. | Si no puede respirar ni hablar, llama a emergencias y actúa. | En adultos: cinco golpes firmes entre los omóplatos y cinco compresiones en el abdomen, alternados. | Si pierde el conocimiento, inicia reanimación mientras llega la ayuda. | Un curso de primeros auxilios enseña la técnica correcta."),
 # --- empresa
 ("empresa", "Qué es el flujo de caja y por qué quiebra negocios rentables", "oficina", "corbata", "dinero", "Ganancia no es lo mismo que dinero en la caja. | Puedes vender mucho a crédito y no tener con qué pagar la nómina. | El flujo de caja registra cuándo entra y cuándo sale el dinero. | Cobrar antes, negociar plazos y guardar una reserva lo mejora. | Revisarlo cada semana avisa del problema a tiempo."),
 ("empresa", "Cómo dar una mala noticia al equipo sin destruirlo", "oficina", "corbata", "estres", "Dilo pronto y de frente; el rumor siempre llega peor. | Explica qué pasó, por qué y qué sigue. | Escucha las reacciones antes de defenderte. | No prometas lo que no puedes cumplir. | Cierra con el próximo paso y una fecha para volver a hablar."),
 ("empresa", "La matriz de Eisenhower: urgente no es lo mismo que importante", "oficina", "corbata", "estres idea", "Urgente pide atención ya; importante acerca a tus metas. | Lo urgente e importante se hace ahora. | Lo importante y no urgente se agenda: ahí está el crecimiento. | Lo urgente y no importante se delega. | Lo que no es ni lo uno ni lo otro se elimina."),
 ("empresa", "Las cinco S: orden que se nota en el bolsillo", "bodega", "chaleco", "crecimiento", "Es un método japonés de cinco pasos. | Clasificar: sacar lo que no se usa. | Ordenar: un lugar para cada cosa. | Limpiar y estandarizar para que siempre quede igual. | Mantener la disciplina: ahí es donde la mayoría falla."),
 ("empresa", "Un cliente molesto es una segunda oportunidad", "oficina", "corbata", "corazon", "La mayoría de clientes molestos no reclama: simplemente no vuelve. | Escucha sin interrumpir y repite lo que entendiste. | Discúlpate por el problema sin buscar culpables. | Ofrece una solución clara con una fecha. | Haz seguimiento: ahí se gana la confianza de nuevo."),
 ("empresa", "Los cinco porqués: encuentra la causa y no el culpable", "fabrica", "casco chaleco", "engranajes idea", "Es una técnica usada en Toyota para llegar a la causa de un problema. | Se pregunta por qué varias veces, hasta llegar a algo que se pueda corregir. | Ejemplo: la máquina paró, se quemó el fusible, faltó aceite, la bomba falló, tenía el filtro sucio. | Cambiar el fusible solo aplaza la falla; poner el filtro la evita. | Cinco es una guía, no una regla fija."),
 ("empresa", "Delegar bien: por qué hacerlo todo tú frena la empresa", "oficina", "corbata", "estres crecimiento", "Si todo pasa por ti, la empresa va a tu velocidad. | Delegar es entregar el resultado esperado, no solo la tarea. | Explica qué, para cuándo y con qué autoridad cuenta la persona. | Acuerda momentos de revisión en vez de vigilar cada paso. | Al principio toma más tiempo; después libera el tuyo."),
 ("empresa", "Correos falsos: cómo roban a las empresas con un solo clic", "oficina", "corbata", "alerta", "El correo falso imita a un banco, un jefe o un proveedor. | Casi siempre mete prisa o miedo. | Revisa la dirección completa del remitente, no solo el nombre. | Nunca des claves ni cambies una cuenta de pago sin confirmar por otro canal. | Si ya hiciste clic, avisa de inmediato: el tiempo cuenta."),
 # --- educación
 ("educacion", "Por qué olvidas lo que estudias y cómo evitarlo", "escuela", "", "idea", "El cerebro olvida rápido lo que no vuelve a usar. | Repasar varias veces en días distintos funciona mejor que estudiar todo en una noche. | Intentar recordar sin mirar fija más que releer. | Explicarlo con tus palabras muestra lo que no has entendido. | Dormir después de estudiar ayuda a guardar lo aprendido."),
 ("educacion", "El interés compuesto explicado con una bola de nieve", "casa", "", "dinero crecimiento", "El interés compuesto es ganar intereses también sobre los intereses. | Al comienzo parece lento y después se acelera. | El tiempo pesa más que la cantidad con la que empiezas. | Con una deuda pasa lo mismo, pero en tu contra. | Una regla rápida: divide setenta y dos entre el interés anual y sabrás en cuántos años se duplica."),
 ("educacion", "Cómo funciona una vacuna dentro de tu cuerpo", "hospital", "", "microbios", "La vacuna le muestra a tus defensas una pista del microbio, sin causar la enfermedad. | El cuerpo fabrica anticuerpos y células de memoria. | Si llega el microbio real, lo reconoce y responde más rápido. | El dolor en el brazo o la fiebre leve suelen ser señal de esa respuesta. | Algunas necesitan refuerzo porque la memoria baja con el tiempo."),
 ("educacion", "Por qué vuela un avión tan pesado", "campo", "", "engranajes", "El motor empuja el avión hacia adelante y el aire pasa por las alas. | El ala desvía el aire hacia abajo, y el aire empuja el ala hacia arriba. | Esa fuerza se llama sustentación. | Mientras sea igual al peso, el avión se mantiene en el aire. | Por eso necesita velocidad para despegar."),
 ("educacion", "Qué pasa en tu cerebro cuando aprendes algo nuevo", "laboratorio", "bata", "electricidad idea", "Las neuronas se comunican con señales eléctricas y químicas. | Al practicar, las conexiones que usas se fortalecen. | Las que no usas se debilitan. | Equivocarse ayuda, porque el cerebro ajusta la conexión. | Esa capacidad de cambiar dura toda la vida."),
]
CAMPOS = ("categoria", "tema", "fondo", "accesorios", "sucesos", "hechos")
BANCO = [dict(zip(CAMPOS, x)) for x in T]
for b in BANCO:
    b["accesorios"], b["sucesos"] = b["accesorios"].split(), b["sucesos"].split()
    b["hechos"] = [h.strip() for h in b["hechos"].split("|")]


# ------------------------------------------------------------------ guiones completos (guiones/listos.txt)
from pathlib import Path  # noqa: E402

CIERRES = {"vida": ("Cuida a los tuyos", "Compártelo con tu familia. Puede evitar un mal momento."), "riesgos": ("Vuelve a casa", "Cuídate hoy, que en tu casa te esperan."), "salud": ("Cuídate", "Tu cuerpo te acompaña toda la vida. Cuídalo desde hoy."),
           "empresa": ("Ponlo en práctica", "Pruébalo esta semana en tu trabajo y cuéntanos cómo te fue."), "educacion": ("Compártelo", "Ahora ya lo sabes. Compártelo con alguien a quien le sirva.")}
AVISO = {"vida": " Información educativa general; en una emergencia llama al número de tu país y sigue las indicaciones médicas.", "salud": " Información educativa general; no reemplaza la consulta médica.", "riesgos": " Material educativo; sigue siempre los procedimientos y las normas de tu empresa y tu país."}


def _elementos(t):
    return [dict(zip(("dibujo", "texto"), x.split(":", 1))) for x in t.split(";") if ":" in x]


def listos():
    """{tema: guion completo}"""
    out, g = {}, None
    for l in (Path(__file__).resolve().parent.parent / "guiones" / "listos.txt").read_text(encoding="utf-8").splitlines():
        if l.startswith("# "):
            cat, tema, titulo, fondo, acc = [x.strip() for x in l[2:].split(" | ")]
            acc = [a for a in acc.split() if a != "-"]
            g = out[tema] = {"titulo": titulo, "descripcion": tema + "." + AVISO.get(cat, ""), "etiquetas": [cat, "aprende", "seguridad" if cat == "riesgos" else "educación"], "escenas": [], "_": (cat, fondo, acc)}
        elif l.strip():
            p = (l.split("|") + [""] * 5)[:6]
            tipo, tit, nar, els, ext = p[:5]
            e = {"tipo": tipo, "titulo": tit, "narracion": nar, "elementos": _elementos(els), "fondo": g["_"][1], "accesorios": g["_"][2]}
            if tipo == "dialogo":
                e["dialogo"] = [dict(zip(("quien", "texto"), x.split(":", 1))) for x in (ext or els).split(";")]
                e["elementos"] = []
            else:
                for kv in ext.split():
                    k, v = kv.split("=", 1)
                    e[k] = v.split(",") if k in ("accesorios", "actos") else v.replace("_", " ") if k == "cifra" else v
            g["escenas"].append(e)
    for g in out.values():
        cat, fondo, acc = g.pop("_")
        tit, fin = CIERRES[cat]
        g["escenas"].append({"tipo": "cierre", "titulo": tit, "narracion": fin, "elementos": [], "fondo": fondo, "accesorios": acc})
    import json
    out["Por qué el arnés salva vidas en trabajos en altura"] = json.loads((Path(__file__).resolve().parent.parent / "guiones" / "arnes.json").read_text(encoding="utf-8"))
    return out


# los temas que solo existen como guion completo también entran al banco
_ya = {b["tema"] for b in BANCO}
for _l in (Path(__file__).resolve().parent.parent / "guiones" / "listos.txt").read_text(encoding="utf-8").splitlines():
    if _l.startswith("# "):
        _c, _t, _, _f, _a = [x.strip() for x in _l[2:].split(" | ")]
        if _t not in _ya:
            BANCO.append(dict(categoria=_c, tema=_t, fondo=_f, accesorios=[a for a in _a.split() if a != "-"], sucesos=[], hechos=[]))
