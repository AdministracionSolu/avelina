#!/usr/bin/env python3
"""Genera todo el sitio. Uso: python3 fuente/build.py  (desde la raíz del repo).
Para agregar un video o una entrada del diario, edita VIDEOS."""
import html, json, os, re, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "fuente"))
import puertas  # ligas de entrada a las fijas y la libreta (sólo las secciones publicadas)
BASE = "https://avelina.com.mx"
# Foránea. ESTRENO = False: anuncio con la portada y la fecha. El 17-ene-2027 se cambia a True: video y botón para escucharla.
ESTRENO = "--estreno" in sys.argv
FORANEA = dict(video="pnHcsSLvybY", escuchar="https://distrokid.com/hyperfollow/avelina3/fornea")  # antes del estreno guarda la canción en Spotify; después lleva a escucharla
DM = "https://ig.me/m/avelinaa.mar"
YT = "https://www.youtube.com/@AvelinaMartinetMolina"
# Dónde se guardan los correos de las cartas. La llave es la publicable de Supabase:
# es pública por diseño y la tabla solo permite agregar. La secreta nunca va aquí.
CARTAS_DESTINO = "https://bgnonjbkowraazdepexx.supabase.co/rest/v1/cartas_avelina"
CARTAS_LLAVE = "sb_publishable_wSmKdiLmLPUJu9QUlLXasA_RiSUNbIY"
REDES = [("Instagram", "@avelinaa.mar", "https://www.instagram.com/avelinaa.mar/", "ave"),
         ("TikTok", "@avelinamm7", "https://www.tiktok.com/@avelinamm7", "estrella"),
         ("YouTube", "@AvelinaMartinetMolina", YT, "ola")]

# Sus palabras tal como están en YouTube (revisado contra el canal el 28-dic-2026: solo videos públicos). tipo: h = horizontal, v = vertical.
# musica = sale en Música y en la portada · pared = postal del baúl
VIDEOS = [
 dict(id="sloIacZsXZk", t="malabares", f="2026-12-27", tipo="h", txt="malabares, composición", musica=1, pared=1),
 dict(id="XKi9yCrlJ60", t="Cada vela es un deseo", f="2026-11-28", tipo="h", txt="cada vela es un deseo, la toma tal cual. composición mía", musica=1, pared=1),
 dict(id="pDgIMjKmaVM", t="Usted (cover)", f="2026-11-27", tipo="h", txt="usted, mi versión", musica=1, pared=1),
 dict(id="zqCjleQdUKI", t="Si te cuesta confiar", f="2026-11-26", tipo="v", txt="si te cuesta confiar, esta canción es para ti. el otro lado de la luna, composición mía"),
 dict(id="9FjuZ0K4L5I", t="El otro lado de la luna", f="2026-11-23", tipo="h", txt="cinco mudanzas, tres ciudades y una canción", musica=1, pared=1),
 dict(id="y8DExOnHrrY", t="sí", f="2026-11-20", tipo="v", txt="tarde 05. subiendo todas las tardes pedacitos de mis letras", musica=1, pared=1),
 dict(id="Y76Vq92kfMQ", t="probando tomas para grabar covers", f="2026-11-19", tipo="v", txt="la misma canción con luz de tarde y con luz de noche. ¿cuál te gusta más?", pared=1),
 dict(id="E0ZFECdfwIU", t="lo que pienso antes de dormir", f="2026-11-19", tipo="v", txt="tarde 04. canción mía", musica=1, pared=1),
 dict(id="VTtMi9Vo2EU", t="así nace una canción", f="2026-11-17", tipo="v", txt="la sesión, la toma y la mezcla", pared=1),
 dict(id="ZA5ZUcwM1IY", t="29", f="2026-11-12", tipo="v", txt="una canción que escribí hace un tiempo, cuando aún tenía el cabello largo y no sabía todo lo que iba a significar para mí. es de las que más quiero", musica=1, pared=1),
 dict(id="YaefwL4A84s", t="Country girl", f="2026-06-29", tipo="h", txt="I'm learning English, and this is the first song: Country Girl. Thanks for listening!", musica=1, pared=1),
 dict(id="iyS3ojI88Zc", t="Vlog: Creando mi primer sencillo :)", f="2025-09-28", tipo="h", txt=""),
 dict(id="anBe-FCImC4", t="corazón", f="2025-09-06", tipo="v", txt="", musica=1, pared=1),
 dict(id="suRrMCKqzBU", t="Dos almas", f="2025-09-02", tipo="v", txt="", musica=1, pared=1),
 dict(id="uRt5VXAh1xo", t="Valentina", f="2025-09-01", tipo="v", txt="", musica=1, pared=1),
 dict(id="Q__mG3J91r4", t="me encantaaaa esa canción", f="2025-08-25", tipo="v", txt="", musica=1, pared=1),
 dict(id="Yj5FoBnK1v4", t="estrellas y mar", f="2025-07-22", tipo="v", txt="", musica=1, pared=1),
 dict(id="FVlC9LQvT9w", t="Renunciación", f="2025-07-21", tipo="v", txt="", musica=1, pared=1),
 dict(id="aaX3qIqqdbk", t="Eso y más", f="2025-07-19", tipo="v", txt="", musica=1),
]
# Material de Ave (28-dic-2026): solo lo del campo (cámara digital, videoclip de Foránea) y las fotos con guitarra y botas. Nada más.
# (tipo, archivo, ancho, alto, texto en español, texto en inglés)
FOTOS = [("clip","rosa",720,900,"Avelina con suéter rosa de cuello alto en el campo","Avelina in a pink turtleneck in the fields"),
         ("foto","electrica-1",760,1560,"Avelina recargada en su guitarra eléctrica, con luz de sol en la pared","Avelina leaning on her electric guitar, sunlight on the wall"),
         ("clip","camina",1280,720,"Avelina junto a un mezquite con el sol detrás","Avelina by a mesquite tree with the sun behind her"),
         ("foto","mezclilla",2000,1125,"Avelina de mezclilla azul tocando una guitarra negra","Avelina in blue denim playing a black guitar"),
         ("clip","luz-suave",720,900,"Avelina con los ojos cerrados y la luz detrás","Avelina with her eyes closed, light behind her"),
         ("foto","electrica-4",760,1560,"Avelina de pie con su guitarra eléctrica y la sombra de un árbol","Avelina standing with her electric guitar and the shadow of a tree"),
         ("foto","mezquite",1600,1100,"Las ramas de un mezquite contra el cielo","Mesquite branches against the sky"),
         ("clip","perfil-campo",1280,720,"Avelina mira hacia los cerros","Avelina looking toward the hills"),
         ("foto","botas",2000,1125,"Las botas y el pantalón de mezclilla de Avelina sobre un piso de madera","Avelina's boots and jeans on a wooden floor"),
         ("clip","atardecer",840,560,"El último sol detrás del cerro","The last light behind the hill"),
         ("foto","electrica-2",760,1560,"Avelina con chaleco café y guitarra eléctrica","Avelina in a brown vest with her electric guitar"),
         ("clip","luna",840,560,"La luna llena","The full moon")]
LETRA = """Every time I pick up my guitar
and write a new song,
I wonder if anyone
will listen to me.

Every time I go back to my hometown
and see where I came from,
I wonder if I'll ever
be more than this

I don't belong in the city.
I belong to the countryside.

I'm a country girl trying to be a singer,
with fewer chances, but maybe more heart.
Learning how the world sounds
without horses and birds in the yard

I'm a daughter of the wind, wandering through New York,
the youngest of the family, miles away from home
It won't be long before I tell them I made it,
while I'm posting covers, the Grammys call my name

Every time I write to my mom
I ask her how she is
I wonder if I can help her
with all her pain"""

# Fragmento de su artículo en Substack, tal como ella lo escribió.
SUBSTACK = "https://avelinaa.substack.com/p/corazon-de-agua"
CORAZON = """Solo quiero ser profundamente yo.

Ya no me quiero tener miedo, o sentir que por expresar lo que siento tan fuertemente asustaré a las personas y se alejarán de mí. Sé que es demasiado vulnerable escribir esto y exponerme de esta manera, pero creo que es la única forma de aprender a aceptar que tal vez hay días en los que sí soy un poco rara, pero ¿quién no es raro? Y, sobre todo, aceptar que así es mi corazón, un corazón de agua, como lo llamo, siempre propenso a derramarse, de amor, de lágrimas, de sensibilidad."""

RUTAS = {"inicio": ("", "en/"), "musica": ("musica/", "en/music/"), "videos": ("videos/", "en/videos/"),
         "album": ("album/", "en/album/"),
         "quien": ("quien-soy/", "en/about/"), "contacto": ("contacto/", "en/contact/"), "privacidad": ("privacidad/", "en/privacy/")}
T = {
 "es": dict(html="es", otra="EN", otra_nombre="Read in English", nav=[("musica","Música"),("videos","Video/Diario"),("album","Fotos"),("quien","Quién soy"),("contacto","Contacto")],
  menu="Menú", quien="cantautora · nacida en sonora, foránea en mty", frase="canto lo que escribo",
  desc="Avelina, cantautora nacida en Sonora y foránea en Monterrey. Canto lo que escribo.",
  for_btn="Foránea", for_txt="Mi primer sencillo. Para quienes viven lejos de casa.", for_fecha="Sale el domingo 17 de enero", for_ya="Ya puedes escucharla", for_avisa="Avísame cuando salga", for_ver="Ver el video", for_oir="Escuchar", for_alt="Portada de Foránea, de Avelina",
  ver_videos="Ver videos", leer_diario="Leer el diario",
  hola="Hola, soy Avelina", hola_txt="Nací en un pueblo pequeño de Sonora y hoy soy foránea en Monterrey. Mis canciones nacen improvisando, sola con mi guitarra.", mas_quien="Conóceme",
  play="Reproducir video", libreta="Una página de la libreta", leer="Leer la página", leer_substack="Leer en Substack", cerrar="Cerrar",
  musica="Música", musica_txt="Estas canciones viven en video. Toca una para escucharla.", descubre="Escuchar en YouTube", avisame="Avísame cuando salga", toca_ave="Lo que viene", voltea="Ver",
  pared="Mi baúl de cartas", pared_txt="Aquí se va quedando lo que escribo y lo que canto, con su fecha. Cada postal te lleva directo al video.", todos="Todos en YouTube", ver="Ver en YouTube", ver_pared="Abrir todo el baúl",
  diario="Diario", diario_sub="Solo en línea", diario_txt="Casi siempre estoy grabando. Aquí se va quedando lo que escribo y lo que canto, con su fecha.", diario_mas="Abrir el diario", meses_t="Meses",
  album="Antes de que se meta el sol", album_txt="El campo al atardecer y la guitarra. Toca una para verla en grande.", abrir="Ver foto", album_nav="Fotos",
  quien_t="Quién soy", bio=["Nací en un pueblo pequeño de Sonora, en una familia de campo, caballos y vacas. Hoy soy foránea en Monterrey.", "La guitarra me acompaña desde niña. Mis momentos favoritos son cuando estoy sola con ella, improvisando y dejando salir lo que siento sin pensarlo demasiado.", "Me inspiran Kevin Kaarl, Ed Maverick, Carla Morrison, Sleeping At Last, Natalia Lafourcade y Silvana Estrada. Lo que busco es un universo propio, sin personajes ni alter egos."],
  cartas="Cartas de una foránea", cartas_txt="Cuando haya canción nueva, te escribo antes que a nadie.", cartas_btn="Quiero las cartas", cartas_label="Tu correo", cartas_ph="tu@correo.com", cartas_pie="Solo uso tu correo para mandarte las cartas.", cartas_ok="Ya vas en camino a la lista. Te escribo pronto.", cartas_error="No se pudo enviar. Inténtalo otra vez.", cartas_para="Para:", priv_t="Aviso de privacidad", priv=[("Quién soy","Avelina Martinet Molina es la responsable de los datos de este sitio."),("Qué guardo","Si te apuntas a las cartas: tu correo, la página de este sitio donde te apuntaste, la página por la que entraste y el nombre del sitio de donde venías (por ejemplo, google.com)."),("Para qué","Para escribirte sobre mi música. No lo vendo ni lo comparto con nadie."),("Dónde se guarda","En una base de datos de Supabase a mi nombre, con servidores en Estados Unidos."),("Cómo salir de la lista","Escríbeme por Instagram a @avelinaa.mar y borro tu correo."),("Videos","YouTube solo se carga si le das play a un video en esta página. Este sitio no usa cookies propias.")], priv_fecha="Actualizado el 15 de noviembre de 2026",
  redes="Donde me encuentras", contacto_t="Contacto", contacto_txt="Para hablar de música, colaboraciones o presentaciones, escríbeme por Instagram. Yo te contesto.", contacto_btn="Escribirme",
  no_hay="Esta página se fue volando", no_hay_btn="Volver al inicio", ave_t="Ir a las cartas", meses="enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()),
 "en": dict(html="en", otra="ES", otra_nombre="Leer en español", nav=[("musica","Music"),("videos","Video/Diary"),("album","Photos"),("quien","About"),("contacto","Contact")],
  menu="Menu", quien="singer-songwriter · born in sonora, far from home in monterrey", frase="i sing what i write",
  desc="Avelina, singer-songwriter born in Sonora, Mexico, living in Monterrey. I sing what I write.",
  for_btn="Foránea", for_txt="My first single. For everyone living far from home.", for_fecha="Out Sunday, January 17", for_ya="Out now", for_avisa="Tell me when it's out", for_ver="Watch the video", for_oir="Listen", for_alt="Cover of Foránea, by Avelina",
  ver_videos="Watch videos", leer_diario="Read the diary",
  hola="Hi, I'm Avelina", hola_txt="I was born in a small town in Sonora and now live far from home in Monterrey. My songs begin as improvisations, alone with my guitar.", mas_quien="Get to know me",
  play="Play video", libreta="A page from the notebook", leer="Read the page", leer_substack="Read on Substack", cerrar="Close",
  musica="Music", musica_txt="These songs live on video. Tap one to listen.", descubre="Listen on YouTube", avisame="Tell me when it's out", toca_ave="What's next", voltea="See",
  pared="My chest of letters", pared_txt="What I write and sing stays here, with its date. Every postcard takes you straight to the video.", todos="All on YouTube", ver="Watch on YouTube", ver_pared="Open the whole chest",
  diario="Diary", diario_sub="Only online", diario_txt="I am almost always filming. What I write and sing stays here, with its date.", diario_mas="Open the diary", meses_t="Months",
  album="Before the sun goes down", album_txt="The fields at dusk and the guitar. Tap one to see it larger.", abrir="See photo", album_nav="Photos",
  quien_t="About", bio=["I was born in a small town in Sonora, Mexico, in a family of fields, horses and cows. Now I live far from home in Monterrey.", "The guitar has been with me since I was little. My favorite moments are alone with it, improvising and letting out what I feel without overthinking.", "I am inspired by Kevin Kaarl, Ed Maverick, Carla Morrison, Sleeping At Last, Natalia Lafourcade and Silvana Estrada. What I am after is a world of my own, with no characters and no alter egos."],
  cartas="Letters from far from home", cartas_txt="When there is a new song, I will write to you before anyone else.", cartas_btn="I want the letters", cartas_label="Your email", cartas_ph="you@email.com", cartas_pie="I only use your email to send you the letters.", cartas_ok="You are on your way to the list. I will write soon.", cartas_error="It could not be sent. Please try again.", cartas_para="To:", priv_t="Privacy notice", priv=[("Who I am","Avelina Martinet Molina is responsible for the data on this site."),("What I keep","If you sign up for the letters: your email, the page of this site where you signed up, the page you arrived on and the name of the site you came from (for example, google.com)."),("What for","To write to you about my music. I do not sell it or share it with anyone."),("Where it is kept","In a Supabase database under my name, with servers in the United States."),("How to leave the list","Write to me on Instagram at @avelinaa.mar and I will delete your email."),("Videos","YouTube only loads if you press play on a video on this page. This site uses no cookies of its own.")], priv_fecha="Updated November 15, 2026",
  redes="Where to find me", contacto_t="Contact", contacto_txt="To talk about music, collaborations or shows, write to me on Instagram. I will answer you.", contacto_btn="Write to me",
  no_hay="This page flew away", no_hay_btn="Back to home", ave_t="Go to the letters", meses="January February March April May June July August September October November December".split()),
}
e = html.escape

# Letra a mano: cada palabra es un dibujo vectorial de Biro Script, no un archivo de fuente.
# La fuente nunca entra al repo (su licencia no deja distribuirla). Con BIRO_TTF apuntando a ella
# se dibujan las palabras nuevas; sin ella se usan las ya guardadas en fuente/palabras.json.
PALABRAS_JSON = os.path.join(RAIZ, "fuente/palabras.json")
PALABRAS = json.load(open(PALABRAS_JSON, encoding="utf-8")) if os.path.exists(PALABRAS_JSON) else {}
USADAS = {}
ARRIBA_B, ABAJO_B = 900, 350
MARCAS = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ñ": "n", "Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ñ": "N"}
TRAZOS = {".": ("M40 -6c22-12 44 8 30 28c-16 18-46 2-30-28z", 130), ",": ("M52 -8c20-8 34 10 22 34c-10 22-32 44-58 56c18-22 30-38 28-54c-12-6-6-30 8-36z", 130),
          ":": ("M40 -6c22-12 44 8 30 28c-16 18-46 2-30-28zM66 -250c22-12 44 8 30 28c-16 18-46 2-30-28z", 150), "·": ("M46 -230c22-12 44 8 30 28c-16 18-46 2-30-28z", 150),
          "'": ("M64 -640c20-6 32 8 24 30c-10 30-30 60-52 80c10-28 16-50 14-68c-10-8-2-36 14-42z", 120), "-": ("M20 -210c70-14 130-16 190-10l-4 22c-62-6-120-4-182 10z", 240),
          "!": ("M60 -620l40 4l-34 430l-24-2zM34 -6c20-12 40 8 28 26c-14 18-42 2-28-26z", 150), "?": ("M40 -560c60-70 190-50 180 40c-8 70-90 90-100 170l-30-2c6-90 90-110 96-170c6-60-90-70-130-20zM70 -6c20-12 40 8 28 26c-14 18-42 2-28-26z", 250),
          "(": ("M150 -640c-110 170-110 560 0 730l-22 12c-130-180-130-580 0-750z", 170), ")": ("M30 -640c110 170 110 560 0 730l22 12c130-180 130-580 0-750z", 170)}
def simplifica(pts, tol):
    """Douglas-Peucker: quita puntos que no cambian el trazo a la vista."""
    if len(pts) < 3: return pts
    pila, guarda = [(0, len(pts) - 1)], {0, len(pts) - 1}
    while pila:
        i, j = pila.pop(); (x0, y0), (x1, y1) = pts[i], pts[j]; dx, dy = x1 - x0, y1 - y0; n = (dx * dx + dy * dy)**.5 or 1; m, k = 0, None
        for q in range(i + 1, j):
            d = abs(dy * (pts[q][0] - x0) - dx * (pts[q][1] - y0)) / n
            if d > m: m, k = d, q
        if m > tol: guarda.add(k); pila += [(i, k), (k, j)]
    return [pts[i] for i in sorted(guarda)]
def contorno(gs, g, x):
    """Convierte la forma de una letra en una línea corta, ya colocada en la palabra."""
    from fontTools.pens.basePen import BasePen
    class Pluma(BasePen):
        def __init__(s, gs): super().__init__(gs); s.c = []
        def _moveTo(s, p): s.c.append([p])
        def _lineTo(s, p): s.c[-1].append(p)
        def _qCurveToOne(s, a, b_):
            p = s._getCurrentPoint()
            for i in range(1, 6):
                t = i / 5; s.c[-1].append(((1-t)**2*p[0] + 2*(1-t)*t*a[0] + t*t*b_[0], (1-t)**2*p[1] + 2*(1-t)*t*a[1] + t*t*b_[1]))
        def _curveToOne(s, a, b_, c):
            p = s._getCurrentPoint()
            for i in range(1, 7):
                t = i / 6; u = 1 - t; s.c[-1].append((u**3*p[0] + 3*u*u*t*a[0] + 3*u*t*t*b_[0] + t**3*c[0], u**3*p[1] + 3*u*u*t*a[1] + 3*u*t*t*b_[1] + t**3*c[1]))
    pl = Pluma(gs); gs[g].draw(pl); d = []
    for c in pl.c:
        lejos = max(range(len(c)), key=lambda i: (c[i][0] - c[0][0])**2 + (c[i][1] - c[0][1])**2)   # un contorno cerrado se simplifica en dos mitades
        q = simplifica(c[:lejos + 1], 1.3)[:-1] + simplifica(c[lejos:] + [c[0]], 1.3)[:-1]
        if len(q) < 3: continue
        px, py = round(q[0][0] + x), round(-q[0][1]); d.append(f"M{px} {py}l")
        for u, v in q[1:]:
            nx, ny = round(u + x), round(-v); d.append(f"{nx - px} {ny - py} "); px, py = nx, ny
        d[-1] = d[-1].rstrip(); d.append("z")
    return "".join(d).replace(" -", "-")
def dibuja_palabra(p):
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen
    global _F
    try: _F
    except NameError: _F = TTFont(os.environ["BIRO_TTF"])
    mapa, gs, hm = _F.getBestCmap(), _F.getGlyphSet(), _F["hmtx"]
    x, partes = 40, []
    for c in p:
        base = MARCAS.get(c, c)
        if c in TRAZOS:
            d, w = TRAZOS[c]; partes.append(f'<path transform="translate({x} 0)" d="{d}"/>'); x += w; continue
        if ord(base) not in mapa: return None
        g = mapa[ord(base)]; partes.append(f'<path d="{contorno(gs, g, x)}"/>')
        if c != base:
            bp = BoundsPen(gs); gs[g].draw(bp); x0, _, x1, y1 = bp.bounds; cx, y = x + (x0 + x1) / 2 + 34, -(y1 + (70 if base.islower() else 60))
            if base in "ñnN": partes.append(f'<path transform="translate({cx:.0f} {y:.0f})" d="M-92 12c30-46 58-46 92-18s54 22 84-16l16 12c-34 50-66 54-106 24s-50-26-72 10z"/>')
            else: partes.append(f'<path transform="translate({cx:.0f} {y:.0f})" d="M-46 22c44-46 86-92 118-126c16-14 38 4 24 22c-34 40-78 78-126 118z"/>')
        x += hm[g][0]
    return {"w": x + 40, "d": "".join(partes)}
def bi(texto):
    """Texto visible a mano, con el texto real oculto para buscadores y lectores de pantalla."""
    t = html.unescape(str(texto)); fuera = []
    for p in t.split():
        if p not in PALABRAS and os.environ.get("BIRO_TTF"):
            d = dibuja_palabra(p)
            if d: PALABRAS[p] = d
        if p in PALABRAS:
            USADAS[p] = PALABRAS[p]; n = list(PALABRAS).index(p)
            fuera.append(f'<svg class="biro" style="width:{PALABRAS[p]["w"] / 1000:.3f}em" aria-hidden="true"><use href="/img/palabras.svg#{id_palabra(p)}"/></svg>')
        else:
            fuera.append(f'<span class="plano" aria-hidden="true">{e(p)}</span>')
    return f'<span class="vh">{e(t)}</span>' + " ".join(fuera)
def id_palabra(p):
    import hashlib
    return "p" + hashlib.sha1(p.encode()).hexdigest()[:9]
def version(ruta):
    import hashlib
    return hashlib.sha1(open(os.path.join(RAIZ, ruta), "rb").read()).hexdigest()[:8]
V_CSS, V_JS = version("css/sitio.css"), version("js/sitio.js")
def url(l, k): return "/" + RUTAS[k][0 if l == "es" else 1]
def yt(i): return f"https://www.youtube.com/watch?v={i}"
def fecha(l, f):
    y, m, d = map(int, f.split("-")); mes = T[l]["meses"][m-1]
    return f"{d} de {mes} de {y}" if l == "es" else f"{mes} {d}, {y}"
def mes(l, f):
    y, m, _ = map(int, f.split("-")); mes_ = T[l]["meses"][m-1]
    return f"{mes_} {y}"
SIMBOLOS = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<path id="aro" d="M60 60m-43 0a43 43 0 1 1 86 0a43 43 0 1 1-86 0"/>
<symbol id="ola" viewBox="0 0 64 28"><path d="M3 18c7-10 13-10 20 0s13 10 20 0 12-9 18-1" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></symbol>
<symbol id="estrella" viewBox="0 0 40 40"><path d="M20 3l4 12.5L37 20l-13 4.500L20 37l-4-12.500L3 20l13-4.500z" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linejoin="round"/></symbol>
<symbol id="ave" viewBox="0 0 56 36"><path d="M4 23c9-9 16-9 22-3 5-10 14-14 26-10-8 3-12 8-15 14-9 4-21 3-33-1z" fill="none" stroke="currentColor" stroke-width="2.300" stroke-linejoin="round"/></symbol>
</defs></svg>'''
def ic(n, c=""): return f'<svg class="ic {c}" aria-hidden="true"><use href="#{n}"/></svg>'

# Postal ilustrada de cada video (fuente/generar_estampas.py). En el baúl nunca sale la cara de Ave.
ESTAMPAS = {"sloIacZsXZk": "malabares", "XKi9yCrlJ60": "cada-vela", "pDgIMjKmaVM": "usted", "9FjuZ0K4L5I": "otro-lado-luna", "y8DExOnHrrY": "si", "Y76Vq92kfMQ": "improvisando", "E0ZFECdfwIU": "antes-de-dormir",
            "VTtMi9Vo2EU": "diario", "ZA5ZUcwM1IY": "veintinueve", "YaefwL4A84s": "country-girl", "iyS3ojI88Zc": "pared", "anBe-FCImC4": "corazon", "suRrMCKqzBU": "dos-almas", "uRt5VXAh1xo": "valentina",
            "Q__mG3J91r4": "me-encantaaaa", "Yj5FoBnK1v4": "estrellas-y-mar", "FVlC9LQvT9w": "renunciacion", "aaX3qIqqdbk": "eso-y-mas"}
def baul(l):
    """Video/Diario: una postal por video, con su fecha y lo que Ave escribió."""
    out, anio = [], None
    for v in [x for x in VIDEOS if x["id"] in ESTAMPAS]:
        if v["f"][:4] != anio:
            if anio: out.append("</ul>")
            anio = v["f"][:4]; out.append(f'<h2 class="anio">{anio}</h2><ul class="baul">')
        t = "Creando mi primer sencillo" if v["t"].startswith("Vlog") else cancion(v)
        txt = f'<p lang="{"en" if re.search(r"\b(I|the|and)\b", v["txt"]) else "es"}">{e(v["txt"])}</p>' if v["txt"] else ""
        out.append(f'''<li><a href="{yt(v["id"])}" target="_blank" rel="noopener"><span class="timbre2"><img src="/img/estampas/{ESTAMPAS[v["id"]]}.webp" alt="" width="800" height="1000" loading="lazy"><b lang="es">{a_mano(t)}</b></span><time datetime="{v["f"]}">{fecha(l, v["f"])}</time>{txt}</a></li>''')
    return "".join(out) + "</ul>"

def letra_directa(h):
    """Las palabras de la primera pantalla van dentro de la página: antes los botones salían vacíos mientras bajaba palabras.svg."""
    fin = h.find("</section>"); ids = set(re.findall(r'/img/palabras\.svg#(p[0-9a-f]{9})', h[:fin]))
    simb = "".join(f'<symbol id="{id_palabra(p)}" viewBox="0 {-ARRIBA_B} {d["w"]} {ARRIBA_B + ABAJO_B}"><g fill="currentColor">{d["d"]}</g></symbol>' for p, d in USADAS.items() if id_palabra(p) in ids)
    for i in ids: h = h.replace(f"/img/palabras.svg#{i}", f"#{i}")
    return h.replace("</defs></svg>", simb + "</defs></svg>", 1)
def pagina(l, clave, titulo, cuerpo, ruta_es=None, ruta_en=None, ld=""):
    t = T[l]; otro = "en" if l == "es" else "es"
    es_r, en_r = RUTAS[clave] if clave in RUTAS else (ruta_es, ruta_en)
    mi = es_r if l == "es" else en_r; alt = en_r if l == "es" else es_r
    nav = "".join(f'<a href="{url(l,k)}"{" aria-current=page" if k==clave else ""}>{n}</a>' for k, n in t["nav"])
    full = "Avelina · " + ("cantautora" if l == "es" else "singer-songwriter") if clave == "inicio" else f"{titulo} · Avelina"
    return letra_directa(f'''<!doctype html>
<html lang="{t['html']}"><head><meta charset="utf-8"><script>if(location.protocol==="http:"&&location.hostname==="avelina.com.mx")location.replace("https://avelina.com.mx"+location.pathname+location.search+location.hash)</script><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title><meta name="description" content="{e(t['desc'])}">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(t['desc'])}"><meta property="og:image" content="{BASE}/img/compartir.jpg"><meta property="og:url" content="{BASE}/{mi}"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#5b201d"><link rel="icon" href="/img/favicon.png"><link rel="canonical" href="{BASE}/{mi}">
<link rel="alternate" hreflang="es" href="{BASE}/{es_r}"><link rel="alternate" hreflang="en" href="{BASE}/{en_r}">
<link rel="stylesheet" href="/css/avelina.css?v={version("css/avelina.css")}">{ld}
<script src="/js/sitio.js?v={V_JS}" defer></script><script src="/js/avelina.js?v={version("js/avelina.js")}" defer></script></head>
<body class="p-{clave}">{SIMBOLOS}
<header class="barra2"><a class="logo2" href="{url(l,'inicio')}"><img src="/img/marca/avelina-hilo.webp" alt="Avelina" width="1375" height="324"></a>
<nav class="ancho-nav" aria-label="{t['menu']}">{nav}</nav><details class="menu2"><summary>{t['menu']}</summary><nav>{nav}</nav></details>
<a class="otra" href="/{alt}" hreflang="{otro}" lang="{otro}" aria-label="{t['otra_nombre']}">{t['otra']}</a></header>
<main>{cuerpo}</main>
<footer><p class="firma2">{bi(t['frase'])}</p><nav class="redes2">{"".join(f'<a href="{h}" target="_blank" rel="noopener">{n}</a>' for n,u,h,i in REDES)}</nav>{puertas.pie()}<small>© 2026 Avelina Martinet Molina · {"Fundadora de" if l == "es" else "Founder of"} <a href="https://pilsi.art/">Pilsi</a> · <a href="{url(l,'privacidad')}">{t['priv_t']}</a></small></footer>
</body></html>
''')
# Portada (dic-2026): simple y enfocada en el lanzamiento. Fotos y clips reales de la cámara de Ave; la letra de atrás es de Foránea.
POSTALES = [("rosa", "Yo cada vez más soñadora, no sé cómo le haré"), ("camina", "Llevo tiempo siendo foránea en mí"), ("electrica-1", "Solo quiero tu felicidad"),
            ("vuelta", "La casa está vacía sin tu voz"), ("luna", "Te escondes de mí, ay mi estrella"), ("luz-suave", "Te llevo en mi corazón"),
            ("sonrisa", "Ayer me llamó mamá"), ("atardecer", "No hay lugar en el que pueda estar y lo llame hogar")]
TEXTO_FOTO = {f[1]: f[4:] for f in FOTOS} | {"sonrisa": ("Avelina sonríe en el campo al atardecer", "Avelina smiling in the fields at dusk"), "electrica-3": ("Avelina se ríe abrazada a su guitarra eléctrica", "Avelina laughing, holding her electric guitar"), "vuelta": ("Avelina voltea hacia la cámara en el campo", "Avelina turns to the camera in the fields")}
MEDIDA = {f[1]: f[2:4] for f in FOTOS} | {"sonrisa": (1600, 1200), "electrica-3": (760, 1560), "vuelta": (840, 560)}
CLIPS = {f[1] for f in FOTOS if f[0] == "clip"} | {"vuelta", "lejos"}
P = {"es": dict(fecha="17 de enero", sencillo="El sencillo", avisa="Avísame cuando salga", ver="Ver el video", oir="Escuchar", txt="Para quienes viven lejos de casa.", sale="Sale el domingo 17 de enero.", ya="Ya puedes escucharla.",
                postales="Postales", voltea="Toca una para leerla", voltear="Voltear la postal", canciones="Canciones", todas="Ver todos los videos", cartas="Cartas de una foránea", cartas_txt="Cuando haya canción nueva, te escribo antes que a nadie.",
                single="Mi primer single en Spotify", verso="No hay lugar en el que pueda estar y lo llame hogar", guarda="Guárdala en Spotify", correo="tu correo", manda="Avísame cuando salga", contacto="Shows, prensa y colaboraciones", escribe="Escríbeme", nav=[("#foranea","Foránea"),("#postales","Postales"),("quien","Quién soy"),("#contacto","Contacto")], portada="Portada de Foránea, de Avelina"),
     "en": dict(fecha="January 17", sencillo="The single", avisa="Tell me when it's out", ver="Watch the video", oir="Listen", txt="For everyone living far from home.", sale="Out Sunday, January 17.", ya="Out now.",
                postales="Postcards", voltea="Tap one to read it", voltear="Turn the postcard over", canciones="Songs", todas="See all videos", cartas="Letters from far from home", cartas_txt="When there is a new song, I will write to you before anyone else.",
                single="My first single on Spotify", verso="No hay lugar en el que pueda estar y lo llame hogar", guarda="Save it on Spotify", correo="your email", manda="Tell me when it's out", contacto="Shows, press and collaborations", escribe="Write to me", nav=[("#foranea","Foránea"),("#postales","Postcards"),("quien","About"),("#contacto","Contact")], portada="Cover of Foránea, by Avelina")}
def clip(n, alt="", clase=""):
    return f'<video class="{clase}" src="/video/{n}.mp4" poster="/img/real/{n}.webp" muted loop playsinline preload="none"{f" aria-label={chr(34)}{alt}{chr(34)}" if alt else ""}></video>'
def medio(l, n, clase="", carga="lazy", decora=False):
    """Un clip o una foto de Ave, según el archivo."""
    alt = "" if decora else e(TEXTO_FOTO[n][0 if l == "es" else 1])
    if n in CLIPS: return clip(n, alt, clase)
    w, h = MEDIDA[n]; return f'<img class="{clase}" src="/img/real/{n}.webp" alt="{alt}" loading="{carga}" width="{w}" height="{h}">'
def cancion(v): return v["t"].split(" (")[0]
def a_mano(x): return e(x) if re.search(r"[:()¿?!0-9]", x) else bi(x)  # la letra a mano no tiene esos signos
def tarjeta(l, v, con_fecha=False):
    f_ = f'<time datetime="{v["f"]}">{fecha(l, v["f"])}</time>' if con_fecha else ""
    return f'<li class="tema {"alto" if v["tipo"] == "v" else ""}"><a href="{yt(v["id"])}" target="_blank" rel="noopener"><img src="/img/videos/{v["id"]}.webp" alt="" loading="lazy"><b lang="es">{a_mano(cancion(v))}</b>{f_}</a></li>'
PALOMA = '<div class="vuelo2" aria-hidden="true"><img class="hebra" src="/img/real/hilo-vuelo.webp" alt="" width="1900" height="760" loading="lazy"><picture><source media="(prefers-reduced-motion:reduce)" srcset="/img/real/paloma-quieta.webp"><img class="ave2" src="/img/real/paloma-vuela.webp" alt="" width="440" height="310" loading="lazy"></picture></div>'
def seccion_cartas(l, paloma=False):
    t, p = T[l], P[l]; hilo = PALOMA if paloma else '<img class="hilo2" src="/img/real/hilo.webp" alt="" loading="lazy" width="2200" height="420">'
    return f'''<section class="cartas2{" con-paloma" if paloma else ""}" id="cartas">{hilo}<div><h2>{bi(p["cartas"])}</h2><p>{p["cartas_txt"]}</p>
<form class="sobre" data-destino="{CARTAS_DESTINO}" data-llave="{CARTAS_LLAVE}" data-idioma="{l}" data-ok="{t['cartas_ok']}" data-error="{t['cartas_error']}"><label class="vh" for="correo-cartas">{t['cartas_label']}</label><input id="correo-cartas" type="email" name="correo" required autocomplete="email" inputmode="email" placeholder="{p['correo']}"><input class="trampa" type="text" name="sitio" tabindex="-1" autocomplete="off" aria-hidden="true"><button class="b" type="submit">{p["manda"]}</button><p class="aviso-form" role="status"></p></form>
<p class="nota">{t['cartas_pie']} <a href="{url(l,'privacidad')}">{t['priv_t']}</a></p></div></section>'''
def abre(l, m, titulo, txt="", extra="", clase=""):
    """Entrada de página: una toma de Ave a todo lo ancho y el título encima."""
    return f'<section class="abre {clase}">{medio(l, m, "fondo", "eager", True)}<div><h1>{bi(titulo)}</h1>{f"<p>{txt}</p>" if txt else ""}{extra}</div></section>'
def parte(l, m, titulo, txt="", extra="", clase=""):
    """Entrada partida: papel de un lado y la foto vertical del otro."""
    return f'<section class="parte {clase}"><div class="lado"><h1>{bi(titulo)}</h1>{f"<p>{txt}</p>" if txt else ""}{extra}</div>{medio(l, m, "", "eager")}</section>'
def inicio(l):
    t, p = T[l], P[l]
    ld = '<script type="application/ld+json">' + json.dumps({"@context":"https://schema.org","@type":"MusicGroup","name":"Avelina","alternateName":"Avelina Martinet Molina","genre":"cantautora","url":BASE+"/","image":BASE+"/img/compartir.jpg","description":T["es"]["desc"],"sameAs":[r[2] for r in REDES]}, ensure_ascii=False) + '</script>'
    boton = f'<a class="b" href="#foranea">{p["ver"]}</a>' if ESTRENO else f'<a class="b" href="#cartas">{p["avisa"]}</a>'
    if ESTRENO:
        arte = f'''<div class="pantalla"><button class="lite" type="button" data-id="{FORANEA['video']}" aria-label="{t['play']}: Foránea"><img src="/img/foranea/video.webp" alt="" width="1280" height="720"><span class="play" aria-hidden="true"></span></button></div>'''
        accion = f'<a class="b" href="{FORANEA["escuchar"]}" target="_blank" rel="noopener">{p["oir"]}</a>' if FORANEA["escuchar"] else ""
    else:
        arte = f'<img class="disco" src="/img/foranea/portada.webp" width="1000" height="1000" alt="{p["portada"]}" loading="lazy">'; accion = f'<a class="b" href="{FORANEA["escuchar"]}" target="_blank" rel="noopener">{p["guarda"]}</a>'
    post = "".join(f'''<li style="--r:{'4/5' if MEDIDA[n][1] > MEDIDA[n][0] else '3/2'}" class="{'alta' if MEDIDA[n][1] > MEDIDA[n][0] else ''}"><button class="postal2" type="button" aria-pressed="false" aria-label="{p['voltear']}: {e(TEXTO_FOTO[n][0 if l == 'es' else 1])}"><span class="hoja2"><span class="frente">{medio(l, n, decora=True)}</span><span class="atras" lang="es"><span class="verso">{bi(v)}</span></span></span></button></li>''' for n, v in POSTALES)
    c = f'''<section class="entrada2"><video class="ancha" poster="/img/real/portada.webp" data-src="/video/portada.mp4" data-cel="/video/portada-cel.mp4" data-pcel="/img/real/portada-cel.webp" muted loop playsinline autoplay aria-hidden="true"></video>
<div class="titulo2"><h1><img src="/img/marca/avelina-hilo.webp" alt="Avelina" width="1375" height="324"></h1><p class="cuando"><b>Foránea</b> {p["fecha"] if not ESTRENO else ""}</p>{boton}</div></section>
<section class="sencillo" id="foranea">{medio(l, "camina", "fondo", decora=True)}<div class="arte">{arte}</div><div class="dice"><p class="chico">{p["sencillo"]}</p><h2 lang="es">{bi("Foránea")}</h2><p>{p["txt"]}<br>{p["ya"] if ESTRENO else p["sale"]}</p>{accion}</div></section>
<section class="hola2"><div class="uno">{medio(l, "electrica-2")}</div><div class="letras"><h2>{bi(t["hola"])}</h2><p class="mano">{bi(t["hola_txt"])}</p><a class="liga" href="{url(l,'quien')}">{t["mas_quien"]}</a></div><div class="otro">{medio(l, "electrica-1")}</div></section>
<section class="postales2" id="postales"><header><h2>{bi(p["postales"])}</h2><p>{p["voltea"]}</p></header><ul class="carrete" tabindex="0" aria-label="{p["postales"]}">{post}</ul></section>
<section class="canciones2">{medio(l, "mezclilla")}<div><p class="mano">{bi(p["single"])}</p><h2 lang="es">{bi("Foránea")}</h2><p class="mano" lang="es">{bi(p["verso"])}</p><p>{p["ya"] if ESTRENO else p["sale"]}</p>{accion}<a class="liga" href="{url(l,'musica')}">{t["musica"]}</a></div></section>
{seccion_cartas(l, True)}
<section class="abre corta" id="contacto">{medio(l, "botas", "fondo", decora=True)}<div><h2>{bi(t["contacto_t"])}</h2><p>{p["contacto"]}</p><a class="b" href="{DM}" target="_blank" rel="noopener">{p["escribe"]}</a></div></section>'''
    return pagina(l, "inicio", "Avelina", c, ld=ld)

def paginas(l):
    t, p = T[l], P[l]; out = {}
    # Música habla solo de Foránea (Ave, 28-dic-2026); las demás canciones viven en el baúl.
    boton = f'<a class="b" href="{FORANEA["escuchar"]}" target="_blank" rel="noopener">{p["oir"] if ESTRENO else p["guarda"]}</a>'
    video = f'''<section class="lista2 presenta"><div class="pantalla"><button class="lite" type="button" data-id="{FORANEA["video"]}" aria-label="{t["play"]}: Foránea"><img src="/img/foranea/video.webp" alt="" width="1280" height="720"><span class="play" aria-hidden="true"></span></button></div></section>''' if ESTRENO else ""
    out["musica"] = pagina(l, "musica", t["musica"], f'''<section class="parte volteada"><div class="lado"><p class="mano">{bi(p["single"])}</p><h1 lang="es">{bi("Foránea")}</h1><p>{p["txt"]}<br>{p["ya"] if ESTRENO else p["sale"]}</p>{boton}<img class="tapa" src="/img/foranea/portada.webp" alt="{p["portada"]}" width="1000" height="1000"></div><video src="/video/portada-cel.mp4" poster="/img/real/portada-cel.webp" muted loop playsinline preload="none" aria-hidden="true"></video></section>{video}
<section class="abre verso2">{medio(l, "lejos", "fondo", decora=True)}<div><h2 lang="es">{bi(p["verso"])}</h2></div></section>{seccion_cartas(l)}''')
    out["videos"] = pagina(l, "videos", t["pared"], f'{abre(l, "lejos", t["pared"], t["pared_txt"])}<section class="lista2">{baul(l)}<a class="b" href="{YT}" target="_blank" rel="noopener">{t["todos"]}</a></section>{seccion_cartas(l)}')
    hoja = "".join(f'<li>{f"<button type={chr(34)}button{chr(34)} data-grande={chr(34)}/img/real/{f[1]}.webp{chr(34)} aria-label={chr(34)}{t["abrir"]}: {e(f[4 if l == "es" else 5])}{chr(34)}>" if f[0] == "foto" else ""}{medio(l, f[1])}{"</button>" if f[0] == "foto" else ""}</li>' for f in FOTOS)
    out["album"] = pagina(l, "album", t["album_nav"], f'<section class="album2"><header><h1>{bi(t["album"])}</h1><p>{t["album_txt"]}</p></header><ul>{hoja}</ul></section>')
    bio = "".join(f"<p>{x}</p>" for x in t["bio"])
    red = "".join(f'<li><a href="{h}" target="_blank" rel="noopener"><b>{bi(n)}</b><span>{u}</span></a></li>' for n, u, h, i in REDES)
    donde = f'<section class="donde"><h2>{bi(t["redes"])}</h2><ul>{red}</ul></section>'
    out["quien"] = pagina(l, "quien", t["quien_t"], f'{parte(l, "rosa", t["hola"], "", f"<div class={chr(34)}bio2{chr(34)}>{bio}</div>", "volteada")}<section class="ancha2">{medio(l, "mezclilla")}</section>{donde}')
    out["contacto"] = pagina(l, "contacto", t["contacto_t"], f'{abre(l, "botas", t["contacto_t"], t["contacto_txt"], f"<a class={chr(34)}b{chr(34)} href={chr(34)}{DM}{chr(34)} target={chr(34)}_blank{chr(34)} rel={chr(34)}noopener{chr(34)}>{t["contacto_btn"]}</a>")}{donde}{seccion_cartas(l)}')
    secc = "".join(f"<h2>{a}</h2><p>{b}</p>" for a, b in t["priv"])
    out["privacidad"] = pagina(l, "privacidad", t["priv_t"], f'<section class="legal2"><h1>{bi(t["priv_t"])}</h1>{secc}<p><i>{t["priv_fecha"]}</i></p></section>')
    return out

def escribe(ruta, txt):
    p = os.path.join(RAIZ, ruta); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(txt)
for l in ("es", "en"):
    r = 0 if l == "es" else 1
    escribe(RUTAS["inicio"][r] + "index.html", inicio(l))
    for k, h in paginas(l).items(): escribe(RUTAS[k][r] + "index.html", h)
for viejo, nuevo, n in (("diario/", "videos/", "Mi baúl de cartas"), ("en/diary/", "en/videos/", "My chest of letters")):  # el diario ahora vive en el baúl
    escribe(viejo + "index.html", f'<!doctype html><html lang="{"en" if viejo[:2] == "en" else "es"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{n} · Avelina</title><link rel="canonical" href="{BASE}/{nuevo}"><meta http-equiv="refresh" content="0;url=/{nuevo}"></head><body><h1><a href="/{nuevo}">{n}</a></h1></body></html>')
bi("Video Diario Fotos")  # menú de las guías
escribe("404.html", pagina("es", "404", T["es"]["no_hay"], abre("es", "camina", T["es"]["no_hay"], "", f'<a class="b" href="/">{T["es"]["no_hay_btn"]}</a>'), "", "en/"))
urls = "".join(f"<url><loc>{BASE}/{r}</loc></url>" for par in RUTAS.values() for r in par)
# Las fijas publicadas (fuente/fijas/generar.py) también van al sitemap; los borradores nunca.
_fijas = os.path.join(RAIZ, "fuente/fijas/fijas_sitemap.txt")
for _f in (_fijas, os.path.join(RAIZ, "fuente/diarias/diarias_sitemap.txt"), os.path.join(RAIZ, "fuente/paginas-web/paginas_sitemap.txt")):  # fijas, diarias (la libreta) y páginas para artistas (fuente/paginas-web) publicadas
    if os.path.exists(_f): urls += "".join(f"<url><loc>{u}</loc><lastmod>{f}</lastmod></url>" for u, f in (l.split("\t") for l in open(_f, encoding="utf-8").read().split("\n") if l))
palabras = PALABRAS | USADAS; palabras = {p: palabras[p] for p in sorted(palabras)}  # nunca se quita una: las guías, canciones y la libreta también las usan
json.dump(palabras, open(PALABRAS_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
escribe("img/palabras.svg", '<svg xmlns="http://www.w3.org/2000/svg">' + "".join(f'<symbol id="{id_palabra(p)}" viewBox="0 {-ARRIBA_B} {d["w"]} {ARRIBA_B + ABAJO_B}"><g fill="currentColor">{d["d"]}</g></symbol>' for p, d in palabras.items()) + "</svg>")
escribe("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
escribe("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
print("listo")
