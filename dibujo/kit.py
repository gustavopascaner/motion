"""kit del motor «dibujo»: video ilustrado con los 83 estilos de claude-drawing (numpy + Pillow).

Dos fases:
- pintar: cada escena tiene un fondo y capas. El fondo se pinta con el estilo; cada capa se pinta ENCIMA de una
  copia del fondo y se recorta por diferencia (lo que cambió respecto del fondo = la capa, con su alfa). Así sirve
  con cualquier estilo. Las etapas (`c.stage('nombre')` del propio estilo) quedan como pasos de "se va pintando".
- componer: cada cuadro se arma con las capas pintadas (cámara con paralaje, balanceo, variantes con fundido,
  ciclos, transiciones), rótulos, subtítulos y un grano de pantalla fijo. Es función pura del tiempo.

escenas.py hace `from kit import *` (ver plantilla.py y reference/dibujo.md).
"""
import os, sys, json, math, hashlib, inspect, copy, glob, shutil, tempfile, importlib.util, unicodedata, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

KIT = os.path.dirname(os.path.abspath(__file__))
SK = os.path.dirname(KIT)
LIB = os.path.join(SK, 'vendor', 'claude-drawing', 'lib')
if LIB not in sys.path:
    sys.path.insert(0, LIB)
sys.path.insert(0, os.path.join(SK, 'scripts'))
KIT_VERSION = '1'
FORMATS = {'9:16': (1080, 1920), '1:1': (1080, 1080), '4:5': (1080, 1350), '16:9': (1920, 1080)}

# ------------------------------------------------------------------ estado global (lo arma configurar())
WD = None; CFG = {}; VO = {}; BRAND = {}; BDIR = None
FW, FH, FPS, TOTAL, VOZ_FIN = 1080, 1920, 30, 10.0, 8.0
MARGEN = 0.055
MX = MY = 0; CW = CH = 0; U = 1.0
COL = {}
ESCENAS = []          # en orden
SFX = []              # [[spec, t, {gain}]]
TRATAMIENTO = {}
# Grano de pantalla: apagado por defecto. Medido (9:16, crf 20, 5 s con cámara y balanceo): capas sin suavizar 15,8 MB;
# suavizadas 0,5 px 10 MB; 0,8 px 4,7 MB; 1 px 2,9 MB; y un grano FIJO encima vuelve a ~10–16 MB, porque la imagen se
# mueve debajo de él. La textura la pone el estilo; config.json → "grain": "estatico" | 12 lo activa igual.
GRANO = {'tipo': 0, 'cantidad': 0.03}
SUAVE = 0.8           # desenfoque (px) de las capas al componer: el grano fino del estilo no "hierve" con la cámara


def _rj(f):
    return json.load(open(f, encoding='utf-8'))


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def configurar(work, cargar=True):
    """lee config/words/marca del work y (si cargar) ejecuta <work>/escenas.py"""
    global WD, CFG, VO, BRAND, BDIR, FW, FH, FPS, TOTAL, VOZ_FIN, MX, MY, CW, CH, U, COL
    WD = os.path.abspath(work)
    CFG = _rj(os.path.join(WD, 'config.json'))
    VO = _rj(os.path.join(WD, 'words.json'))
    FW, FH = FORMATS.get(CFG.get('format', '9:16'), tuple(CFG.get('size', (1080, 1920))))
    FPS = CFG.get('fps', 30)
    VOZ_FIN = VO['voice_end']
    TOTAL = round(VOZ_FIN + CFG.get('tail', 1.6), 3)
    MX, MY = round(FW * MARGEN), round(FH * MARGEN)
    CW, CH = FW + 2 * MX, FH + 2 * MY
    U = FW / 1080 if FH >= FW else FH / 1080
    from brand import bdir
    BDIR = bdir(CFG.get('brand', 'editorial'))
    BRAND = _rj(os.path.join(BDIR, 'brand.json'))
    COL = {k: v for k, v in BRAND.get('colors', {}).items()}
    del ESCENAS[:]; del SFX[:]; TRATAMIENTO.clear()
    g = CFG.get('grain')
    GRANO['tipo'] = g if g in ('estatico', 12, 6, 8) else 0
    global SUAVE
    SUAVE = float(CFG.get('suavizar', 0.8))
    if cargar:
        f = os.path.join(WD, 'escenas.py')
        spec = importlib.util.spec_from_file_location('escenas', f)
        mod = importlib.util.module_from_spec(spec)
        sys.modules['escenas'] = mod
        spec.loader.exec_module(mod)
        _cerrar_escenas()
        if TRATAMIENTO:     # tratamiento(...) en escenas.py → tratamiento.json (historial y avisos de stills)
            f2 = os.path.join(WD, 'tratamiento.json')
            new = dict(TRATAMIENTO); new.setdefault('estilo', estilo_slug())
            if not os.path.exists(f2) or _rj(f2) != new:
                json.dump(new, open(f2, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        return mod


def estilo_slug():
    return CFG.get('estilo') or (BRAND.get('motion') or {}).get('estilo')


# ------------------------------------------------------------------ voz
def _norm(s):
    s = unicodedata.normalize('NFD', str(s))
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower())


def w(palabra, desde=0.0):
    """segundo en que se dice `palabra` (primera aparición desde `desde`); busca lo escrito y lo pronunciado"""
    n = _norm(palabra)
    for strict in (True, False):
        for o in VO['words']:
            if o['s'] < desde - 0.05:
                continue
            a, d = _norm(o['w']), _norm(o.get('d', ''))
            if (a == n or d == n) if strict else (a.startswith(n) or (d and d.startswith(n))):
                return o['s']
    raise ValueError(f'palabra "{palabra}" no encontrada después de {desde} s')


def we(palabra, desde=0.0):
    s = w(palabra, desde)
    return next(o['e'] for o in VO['words'] if o['s'] == s)


class _Beat(dict):
    __getattr__ = dict.get


def B(bid):
    for b in VO['beats']:
        if b['id'] == bid:
            return _Beat(b)
    raise ValueError('beat ' + bid)


def sfx(spec, t, **o):
    """sonido: sfx('whoosh'|'pop'|'click'|'ding'|<id>, t, gain=…) (máx. config.sfx_max)"""
    SFX.append([spec, round(float(t), 3), o])


def tratamiento(**kw):
    TRATAMIENTO.update(kw)


def px(x, y):
    """coordenadas de cuadro → lienzo (el lienzo tiene margen para la cámara)"""
    return (x + MX, y + MY)


def pts(lista):
    return [(x + MX, y + MY) for x, y in lista]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def eo(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


# ------------------------------------------------------------------ escenas
class Capa:
    def __init__(self, esc, nombre, fn, prof=1.0, pivote=None, balanceo=None, deriva=None, modo='sobre', sobre=(), umbral=(0.035, 0.11)):
        self.esc, self.nombre, self.fn = esc, nombre, fn
        self.prof, self.pivote, self.balanceo, self.deriva = prof, pivote, balanceo, deriva
        self.modo, self.sobre, self.umbral = modo, tuple(sobre), umbral
        self.claves = None        # [(t, etapa, fundido)]
        self.spec = None          # ('pintando', desde, hasta, fundido)


class Escena:
    def __init__(self, nombre, inicio, fin=None, cam=None, tr='fade', tr_dur=0.8, tono='light', lienzo=None):
        self.nombre, self.inicio, self.fin = nombre, float(inicio), fin
        self.cam = cam or ((1.0, 0, 0), (1.04, 0, -15))
        self.tr, self.tr_dur, self.tono = tr, tr_dur, tono
        self.lienzo = lienzo
        self.fondo_fn = None
        self.fondo_claves = None
        self.capas = []
        self.ciclos = []
        self.rotulos = []
        ESCENAS.append(self)

    # --- definición
    def fondo(self, fn):
        self.fondo_fn = fn
        return fn

    def capa(self, nombre, prof=1.0, pivote=None, balanceo=None, deriva=None, modo='sobre', sobre=(), umbral=(0.035, 0.11)):
        """decorador: la función recibe el lienzo con el fondo ya pintado y pinta solo el elemento.
        pivote=(x,y) en coords de cuadro para balanceo=(grados, período s, fase); deriva=(dx,dy) px a lo largo de la escena;
        modo='multiplicar' para tintas translúcidas (sombras, tramas); sobre=('otra',) la pinta encima de esas capas."""
        def deco(fn):
            self.capas.append(Capa(self, nombre, fn, prof, pivote, balanceo, deriva, modo, sobre, umbral))
            return fn
        return deco

    def _c(self, nombre):
        for c in self.capas:
            if c.nombre == nombre:
                return c
        raise ValueError(f'escena {self.nombre}: no hay capa "{nombre}"')

    # --- tiempo
    def claves(self, nombre, lista, fundido=0.5):
        """lista [(t, etapa)]: etapa = índice, 'final' o -1 (vacía). nombre='fondo' para el fondo."""
        L = [(float(t), e, fundido) for t, e in lista]
        if nombre == 'fondo':
            self.fondo_claves = L
        else:
            self._c(nombre).claves = L

    def pintando(self, nombre, desde, hasta, fundido=0.45):
        """reparte las etapas de la capa (o del fondo) entre desde y hasta: se va pintando sobre la frase"""
        if nombre == 'fondo':
            self.fondo_claves = ('pintando', float(desde), float(hasta), fundido)
        else:
            self._c(nombre).spec = ('pintando', float(desde), float(hasta), fundido)

    def desde(self, nombre, t, fundido=0.5):
        self.claves(nombre, [(t, 'final')], fundido)

    def siempre(self, *nombres):
        for n in nombres:
            self.claves(n, [(-99, 'final')])

    def variante(self, a, b, t, dur=0.8, a_desde=-99):
        """fundido de la capa a a la capa b en t (dos dibujos de lo mismo: sano → marchito)"""
        ca = self._c(a)
        if ca.claves is None and ca.spec is None:
            ca.claves = [(a_desde, 'final', 0.5)]
        if ca.claves is not None:
            ca.claves = list(ca.claves) + [(float(t), -1, dur)]
        else:
            ca.spec = ca.spec + (float(t), dur)          # pintando y después se va
        self.claves(b, [(t, 'final')], dur)

    def ciclo(self, nombres, desde, periodo=0.12, hasta=None):
        """alterna 2–3 dibujos (gotas, llama, parpadeo) cada `periodo` s"""
        self.ciclos.append((list(nombres), float(desde), periodo, hasta))

    def rotulo(self, texto, t, hasta=None, x=None, y=None, fuente='acento', size=110, col='accent', subrayado=None, align='center'):
        """texto con tipografía de la marca. x,y en coords de cuadro (y = centro). Medidas en px de un cuadro de 1080 de ancho."""
        self.rotulos.append(dict(texto=texto, t=float(t), hasta=hasta, x=x, y=y, fuente=fuente, size=size, col=col,
                                 subrayado=(fuente == 'acento') if subrayado is None else subrayado, align=align))


def escena(nombre, inicio, fin=None, **kw):
    return Escena(nombre, inicio, fin, **kw)


def _cerrar_escenas():
    for i, e in enumerate(ESCENAS):
        if e.fin is None:
            e.fin = ESCENAS[i + 1].inicio if i + 1 < len(ESCENAS) else TOTAL + 0.1
        e.fin = float(e.fin)
        if e.fondo_fn is None:
            raise ValueError(f'escena {e.nombre}: falta @{e.nombre}.fondo')


# ------------------------------------------------------------------ pintar
def _helpers_hash(mod):
    """hash de todo lo de escenas.py que no es una capa/fondo (helpers, constantes): si cambia, se repinta todo"""
    src = open(os.path.join(WD, 'escenas.py'), encoding='utf-8').read()
    fns = set()
    for e in ESCENAS:
        fns.add(e.fondo_fn)
        fns.update(c.fn for c in e.capas)
    for f in fns:
        try:
            src = src.replace(inspect.getsource(f), '')
        except Exception:
            pass
    return hashlib.sha1((src + KIT_VERSION + f'{FW}x{FH}').encode()).hexdigest()[:12]


def _src(f):
    try:
        return inspect.getsource(f)
    except Exception:
        return repr(f)


def capa_hash(e, c, hh):
    base = _src(e.fondo_fn) + ''.join(_src(e._c(n).fn) for n in c.sobre) + hh
    return hashlib.sha1((base + _src(c.fn) + c.modo + str(c.umbral)).encode()).hexdigest()[:12]


def fondo_hash(e, hh):
    return hashlib.sha1((_src(e.fondo_fn) + hh).encode()).hexdigest()[:12]


def _nuevo_lienzo(e):
    mod = sys.modules['escenas']
    fn = e.lienzo or getattr(mod, 'lienzo', None)
    if fn is None:
        raise ValueError('escenas.py tiene que definir lienzo() (devuelve el lienzo del estilo, de CW×CH)')
    return fn()


def _guardar(c, tmp):
    """usa el save(path, stages_dir) que tienen todos los estilos → (final, [etapas en orden])"""
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    fin = os.path.join(tmp, '_final.png')
    c.save(fin, os.path.join(tmp, 'st'))
    st = sorted(glob.glob(os.path.join(tmp, 'st', '*.png')) + glob.glob(os.path.join(tmp, 'st', '*.jpg')))
    def ld(p):
        im = Image.open(p).convert('RGB')
        if im.size != (CW, CH):
            im = im.resize((CW, CH), Image.LANCZOS)
        return np.asarray(im, np.float32) / 255
    return ld(fin), [(os.path.basename(p), ld(p)) for p in st]


def _alfa(C, Bm, umbral):
    d = np.abs(C - Bm).max(axis=2)
    d = np.asarray(Image.fromarray((d * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
    a0, a1 = umbral
    t = np.clip((d - a0) / (a1 - a0), 0, 1)
    return t * t * (3 - 2 * t)


def _rgba(C, a):
    return Image.fromarray(np.dstack([(np.clip(C, 0, 1) * 255).astype(np.uint8), (a * 255).astype(np.uint8)]), 'RGBA')


def pintar_item(esc_nombre, item, outdir):
    """pinta el fondo ('__fondo__') o una capa de una escena; escribe PNGs y <item>.json. Devuelve segundos."""
    import time
    t0 = time.time()
    e = next(x for x in ESCENAS if x.nombre == esc_nombre)
    tmp = tempfile.mkdtemp(prefix='dib_')
    try:
        base = _nuevo_lienzo(e)
        e.fondo_fn(base)
        if item == '__fondo__':
            fin, st = _guardar(base, tmp)
            files = []
            for i, (n, im) in enumerate([x for x in st if not x[0].endswith('final.png')] + [('final', fin)]):
                fn = f'fondo_{i:02d}.png'
                Image.fromarray((im * 255).astype(np.uint8)).save(os.path.join(outdir, fn))
                files.append(fn)
            meta = {'tipo': 'fondo', 'etapas': files}
        else:
            c = e._c(item)
            for n in c.sobre:
                e._c(n).fn(base)
            try:
                elem = copy.deepcopy(base)
            except Exception:
                elem = _nuevo_lienzo(e); e.fondo_fn(elem)
                for n in c.sobre:
                    e._c(n).fn(elem)
            Bfin, Bst = _guardar(base, tmp + '_b')
            elem.stage('_kit_base')
            c.fn(elem)
            fin, st = _guardar(elem, tmp)
            k = next((i for i, (n, _) in enumerate(st) if '_kit_base' in n), None)
            ref = st[k][1] if k is not None else Bfin
            seq = [(n, im, ref) for (n, im) in (st[k + 1:] if k is not None else []) if not n.endswith('final.png')]
            seq.append(('final', fin, Bfin))
            files = []
            for i, (n, im, R) in enumerate(seq):
                fn = f'{item}_{i:02d}.png'
                if c.modo == 'multiplicar':
                    M = np.clip(im / np.maximum(R, 1e-3), 0, 1)
                    _rgba(M, np.ones(M.shape[:2], np.float32)).save(os.path.join(outdir, fn))
                else:
                    _rgba(im, _alfa(im, R, c.umbral)).save(os.path.join(outdir, fn))
                files.append(fn)
            meta = {'tipo': 'capa', 'modo': c.modo, 'etapas': files}
        meta['seg'] = round(time.time() - t0, 1)
        json.dump(meta, open(os.path.join(outdir, f'{item}.json'), 'w'))
        return meta['seg']
    finally:
        shutil.rmtree(tmp, ignore_errors=True); shutil.rmtree(tmp + '_b', ignore_errors=True)


# ------------------------------------------------------------------ componer
_cache = {}
_meta = {}


def capas_dir(esc):
    return os.path.join(WD, 'dibujo', 'capas', esc)


def meta(esc, item):
    k = (esc, item)
    if k not in _meta:
        f = os.path.join(capas_dir(esc), f'{item}.json')
        if not os.path.exists(f):
            raise FileNotFoundError(f'falta pintar {esc}/{item}: correr dibujo.py pintar')
        _meta[k] = _rj(f)
    return _meta[k]


def _load(esc, fn, escala):
    k = (esc, fn, escala)
    if k not in _cache:
        if len(_cache) > 70:
            for kk in list(_cache)[:25]:
                del _cache[kk]
        im = Image.open(os.path.join(capas_dir(esc), fn))
        if SUAVE > 0:
            im = im.filter(ImageFilter.GaussianBlur(SUAVE))
        if escala != 1:
            im = im.resize((max(1, round(CW * escala)), max(1, round(CH * escala))), Image.BILINEAR)
        _cache[k] = im.convert('RGBA') if im.mode == 'RGBA' else im.convert('RGB')
    return _cache[k]


def _resolver(claves_o_spec, n):
    """→ [(t, idx|-1, fundido)] con índices resueltos"""
    if claves_o_spec is None:
        return None
    if isinstance(claves_o_spec, tuple) and claves_o_spec and claves_o_spec[0] == 'pintando':
        _, a, b, f = claves_o_spec[:4]
        ks = [(a + (b - a) * (i / max(1, n - 1)), i, f) for i in range(n)]
        if len(claves_o_spec) > 4:
            ks.append((claves_o_spec[4], -1, claves_o_spec[5]))
        return ks
    out = []
    for t, e, f in claves_o_spec:
        out.append((t, (n - 1) if e == 'final' else (n + e if isinstance(e, int) and e < -1 else e), f))
    return out


def _estado(ks, t):
    """(idx_prev, idx_cur, a) con -1 = vacía"""
    prev, cur, tk, fd = -1, -1, -1e9, 0.5
    for (tt, idx, f) in ks:
        if tt <= t:
            prev, cur, tk, fd = cur, idx, tt, f
    if tk < -50:
        return -1, cur, 1.0
    return prev, cur, ease((t - tk) / max(fd, 1e-3))


def _cam(e, t):
    cam = e.cam
    if cam and len(cam[0]) == 4:               # [(t, zoom, dx, dy), …] tiempos absolutos
        ks = sorted(cam)
        if t <= ks[0][0]: return ks[0][1:]
        for a, b in zip(ks, ks[1:]):
            if t <= b[0]:
                u = ease((t - a[0]) / (b[0] - a[0]))
                return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
        return ks[-1][1:]
    (z0, x0, y0), (z1, x1, y1) = cam
    u = ease((t - e.inicio) / max(0.1, e.fin - e.inicio))
    return (z0 + (z1 - z0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)


def _coefs(e, cap, t, escala):
    z, ox, oy = _cam(e, t)
    dep = cap.prof if cap else 1.0
    ze = 1 + (z - 1) * dep
    dx, dy = ox * dep * U, oy * dep * U
    if cap and cap.deriva:
        u = ease((t - e.inicio) / max(0.1, e.fin - e.inicio))
        dx += cap.deriva[0] * u * U; dy += cap.deriva[1] * u * U
    th = 0.0
    if cap and cap.balanceo:
        amp, per, ph = cap.balanceo
        th = math.radians(amp * math.sin(2 * math.pi * t / per + ph))
    s = escala
    Cx, Cy = (CW / 2 + dx) * s, (CH / 2 + dy) * s
    bx, by = Cx - (FW * s / 2) / ze, Cy - (FH * s / 2) / ze
    if cap and cap.pivote and th:
        Px, Py = (cap.pivote[0] + MX) * s, (cap.pivote[1] + MY) * s
        c, sn = math.cos(-th), math.sin(-th)
        return (c / ze, -sn / ze, c * (bx - Px) - sn * (by - Py) + Px, sn / ze, c / ze, sn * (bx - Px) + c * (by - Py) + Py)
    return (1 / ze, 0, bx, 0, 1 / ze, by)


def _warp(im, co, size):
    return im.transform(size, Image.AFFINE, co, resample=Image.BILINEAR,
                        fillcolor=(0, 0, 0, 0) if im.mode == 'RGBA' else (255, 255, 255))


def _mezcla(A, Bm, a):
    if a >= 1: return Bm
    return Image.blend(A, Bm, a)


class _FondoCam:
    prof, deriva, balanceo, pivote = 0.6, None, None, None


_FONDO = _FondoCam()


def componer_escena(e, t, escala=1.0):
    size = (round(FW * escala), round(FH * escala))
    fm = meta(e.nombre, '__fondo__')
    nf = len(fm['etapas'])
    ks = _resolver(e.fondo_claves, nf) or [(-99, nf - 1, 0.5)]
    p, c, a = _estado(ks, t)
    c = max(c, 0); p = max(p, 0)
    co = _coefs(e, _FONDO, t, escala)
    img = _warp(_load(e.nombre, fm['etapas'][c], escala), co, size)
    if a < 1 and p != c:
        img = Image.blend(_warp(_load(e.nombre, fm['etapas'][p], escala), co, size), img, a)
    img = img.convert('RGB')
    activos = {}
    for (noms, t0, per, hasta) in e.ciclos:
        if t >= t0 and (hasta is None or t < hasta):
            activos.update({n: (n == noms[int((t - t0) / per) % len(noms)], ease((t - t0) / 0.3)) for n in noms})
        else:
            activos.update({n: (False, 0) for n in noms})
    for cap in e.capas:
        m = meta(e.nombre, cap.nombre)
        n = len(m['etapas'])
        if cap.nombre in activos:
            on, a = activos[cap.nombre]
            if not on: continue
            cur, ip = n - 1, -1
        else:
            ks = _resolver(cap.claves if cap.claves is not None else cap.spec, n)
            if not ks: continue
            ip, cur, a = _estado(ks, t)
            if cur == -1 and (ip == -1 or a >= 1): continue
        co = _coefs(e, cap, t, escala)
        def get(i):
            if i == -1:
                return None
            return _load(e.nombre, m['etapas'][i], escala)
        Bi, Ai = get(cur), get(ip)
        if a >= 1 or Ai is Bi:
            L = Bi; fa = 1.0
        elif Ai is None:
            L, fa = Bi, a
        elif Bi is None:
            L, fa = Ai, 1 - a
        else:
            L, fa = Image.blend(Ai, Bi, a), 1.0
        if L is None: continue
        Lw = _warp(L, co, size)
        if m.get('modo') == 'multiplicar':
            M = np.asarray(Lw.convert('RGB'), np.float32) / 255
            al = np.asarray(Lw.getchannel('A'), np.float32)[..., None] / 255 * fa
            base = np.asarray(img, np.float32) / 255
            img = Image.fromarray((np.clip(base * (1 - al + al * M), 0, 1) * 255).astype(np.uint8))
        else:
            if fa < 1:
                al = Lw.getchannel('A').point(lambda v, f=fa: int(v * f))
                Lw.putalpha(al)
            img.paste(Lw, (0, 0), Lw)
    return img


def escenas_en(t):
    act = []
    for i, e in enumerate(ESCENAS):
        d0 = e.tr_dur / 2 if i > 0 and e.tr != 'cut' else 0
        nx = ESCENAS[i + 1] if i + 1 < len(ESCENAS) else None
        d1 = nx.tr_dur / 2 if nx and nx.tr != 'cut' else 0
        if e.inicio - d0 <= t < e.fin + d1:
            act.append(e)
    return act[:2]


def _transicion(A, Bm, modo, a, escala):
    Wd, Hd = A.size
    if modo == 'fade':
        return Image.blend(A, Bm, a)
    if modo in ('push_up', 'push_down', 'push_left', 'push_right'):
        out = Image.new('RGB', A.size)
        if modo == 'push_up':
            s = round(Hd * a); out.paste(A, (0, -s)); out.paste(Bm, (0, Hd - s))
        elif modo == 'push_down':
            s = round(Hd * a); out.paste(A, (0, s)); out.paste(Bm, (0, s - Hd))
        elif modo == 'push_left':
            s = round(Wd * a); out.paste(A, (-s, 0)); out.paste(Bm, (Wd - s, 0))
        else:
            s = round(Wd * a); out.paste(A, (s, 0)); out.paste(Bm, (s - Wd, 0))
        return out
    # wipe: barrido suave de izquierda a derecha
    xx = np.arange(Wd, dtype=np.float32)[None, :]
    soft = 120 * escala * U
    edge = a * (Wd + 2 * soft) - soft
    m = np.clip((edge - xx) / soft + 0.5, 0, 1)
    m = np.repeat(m, Hd, axis=0)
    return Image.composite(Bm, A, Image.fromarray((m * 255).astype(np.uint8)))


def tono_en(t):
    act = escenas_en(t)
    if not act: return 'light'
    e = act[-1] if len(act) > 1 and t >= act[-1].inicio else act[0]
    return e.tono(t) if callable(e.tono) else e.tono


# ------------------------------------------------------------------ texto
_fonts = {}


def _font_file(kind):
    F = BRAND.get('fonts', {})
    key = {'acento': 'accent', 'display': 'display', 'body': 'body', 'bold': 'body', 'mono': 'mono'}.get(kind, kind)
    f = F.get(key) or F.get('display') or F.get('body')
    files = f.get('files', [])
    want = '700' if kind == 'bold' else str(f.get('weight', 400)) if kind == 'display' else '400'     # los títulos van en el peso de la marca
    pick = next((x for x in files if str(x.get('weight')) == want), files[-1] if kind == 'bold' else files[0])
    p = pick['file']
    return p if os.path.isabs(p) else os.path.join(BDIR, p), bool(f.get('upper')) and kind == 'display'


def fuente(kind, size):
    k = (kind, round(size))
    if k not in _fonts:
        p, up = _font_file(kind)
        _fonts[k] = (ImageFont.truetype(p, max(6, round(size))), up)
    return _fonts[k]


def _col(c):
    if isinstance(c, str) and not c.startswith('#'):
        c = COL.get(c, '#000000')
    return tuple(int(v * 255) for v in hexc(c))


def _rotulos(d, t, escala, info):
    for e in escenas_en(t):
        for r in e.rotulos:
            hasta = r['hasta'] if r['hasta'] is not None else e.fin
            nx = next((x for x in ESCENAS if x.inicio >= e.fin - 1e-6 and x is not e), None)
            t_out = min(hasta, e.fin - (nx.tr_dur / 2 if nx and nx.tr != 'cut' else 0))
            if not (r['t'] <= t < t_out + 0.01):
                continue
            a = ease((t - r['t']) / 0.45) * ease((t_out - t) / 0.3)
            if a <= 0: continue
            size = r['size'] * U * escala
            f, up = fuente(r['fuente'], size)
            s = r['texto'].upper() if up else r['texto']
            x = (r['x'] if r['x'] is not None else FW / 2) * escala
            y = ((r['y'] if r['y'] is not None else FH * 0.17) + (1 - a) * 26) * escala
            anchor = {'center': 'mm', 'left': 'lm', 'right': 'rm'}[r['align']]
            bb = d.textbbox((x, y), s, font=f, anchor=anchor)
            info['textos'].append({'texto': s, 'bbox': [v / escala for v in bb], 'size': r['size'] * U, 'palabras': len(s.split())})
            c = _col(r['col'])
            u = ease((t - r['t'] - 0.25) / 0.5)
            if r['subrayado'] and u > 0:
                uy = bb[3] + 2 * escala * U
                lw = max(2, round(size / 14))
                d.line((bb[0] + 8 * escala, uy, bb[0] + 8 * escala + (bb[2] - bb[0] - 16 * escala) * u, uy - 4 * u * escala),
                       fill=_col('accent2') + (int(235 * a),), width=lw)
            d.text((x, y), s, font=f, fill=c + (int(255 * a),), anchor=anchor)


def _chunks():
    ws = [dict(o, t=o.get('d', o['w'])) for o in VO['words']]
    ws = [o for o in ws if o['t'] != '']
    out, cur = [], []
    for i, o in enumerate(ws):
        pv = ws[i - 1] if i else None
        if cur and (len(cur) >= 3 or o['beat'] != pv['beat'] or o['s'] - pv['e'] > 0.3 or len(o['t']) > 12 or any(len(y['t']) > 12 for y in cur)):
            out.append(cur); cur = []
        cur.append(o)
    if cur: out.append(cur)
    return [dict(ws=c, s=c[0]['s'] - 0.04, e=min(c[-1]['e'] + 0.4, out[k + 1][0]['s'] - 0.04 if k + 1 < len(out) else 1e9)) for k, c in enumerate(out)]


_CH = None


def _subtitulos(d, t, escala):
    """como libre/kit.js: tipografía de lectura en negrita, palabra actual resaltada, lo no dicho al 55 %"""
    global _CH
    cap = dict({'on': True, 'size': 62, 'upper': False}, **(BRAND.get('captions') or {}))
    if CFG.get('captions') is False or not cap['on']:
        return
    if _CH is None: _CH = _chunks()
    c = next((c for c in _CH if c['s'] <= t < c['e']), None)
    if not c: return
    tn = tono_en(t); dark = tn in ('dark', 'accent')
    base = _col('light' if dark else 'dark'); act = _col('accent2' if dark else 'accent')
    ws = [re.sub(r'[.,:;]+$', '', o['t']) for o in c['ws']]
    if cap['upper']: ws = [x.upper() for x in ws]
    size = cap['size'] * U * escala
    f, _ = fuente('bold', size)
    sp = d.textlength(' ', font=f); wd = [d.textlength(x, font=f) for x in ws]
    Wd = FW * escala
    lw = lambda a, b: sum(wd[a:b]) + sp * (b - a - 1)
    fit = Wd * 0.84; tot = lw(0, len(ws)); cut = len(ws); k = min(1, fit / tot)
    if k < 0.75 and len(ws) > 1:
        cut = 1
        for i in range(2, len(ws)):
            if max(lw(0, i), lw(i, len(ws))) < max(lw(0, cut), lw(cut, len(ws))): cut = i
        k = min(1, fit / max(lw(0, cut), lw(cut, len(ws))))
    if k < 1:
        f, _ = fuente('bold', size * k)
    lines = [(0, cut), (cut, len(ws))] if cut < len(ws) else [(0, len(ws))]
    p = eo((t - c['s']) / 0.18)
    capy = FH * (0.871 if FH > FW else 0.9) * escala + (1 - p) * 14 * U * escala
    for j, (a, b) in enumerate(lines):
        x = Wd / 2 - lw(a, b) * k / 2
        y = capy - (len(lines) - 1 - j) * size * k * 1.1
        for i in range(a, b):
            on = t >= c['ws'][i]['s']
            curw = on and (i == len(ws) - 1 or t < c['ws'][i + 1]['s'])
            col = act if curw else base
            d.text((x, y), ws[i], font=f, fill=col + (int(255 * p * (1 if on else 0.55)),), anchor='ls')
            x += (wd[i] + sp) * k


_GR = {}


def _grano(img, t):
    if not GRANO['tipo'] or GRANO['cantidad'] <= 0:
        return img
    k = 0 if GRANO['tipo'] == 'estatico' else int(t * float(GRANO['tipo']))
    key = (img.size, k % 8)
    if key not in _GR:
        r = np.random.default_rng(11 + key[1])
        g = r.normal(0, 1, (img.size[1], img.size[0])).astype(np.float32)
        _GR[key] = g * GRANO['cantidad'] * 255
    a = np.asarray(img, np.float32) + _GR[key][..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cuadro(t, escala=1.0, quieto=False, info=None):
    """compone el cuadro del segundo t. quieto=True: sin subtítulos ni grano (para medir movimiento)"""
    info = info if info is not None else {'textos': []}
    act = escenas_en(t)
    if not act:
        raise ValueError(f'ninguna escena cubre {t:.2f} s')
    if len(act) == 1:
        img = componer_escena(act[0], t, escala)
    else:
        A, Bn = act
        a = ease((t - (Bn.inicio - Bn.tr_dur / 2)) / Bn.tr_dur)
        img = _transicion(componer_escena(A, t, escala), componer_escena(Bn, t, escala), Bn.tr, a, escala)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    _rotulos(d, t, escala, info)
    if not quieto:
        _subtitulos(d, t, escala)
    img = Image.alpha_composite(img.convert('RGBA'), ov).convert('RGB')
    if not quieto:
        img = _grano(img, t)
    return img


def vista_capas(esc):
    """hoja con cada capa (etapa final) sobre un damero, para revisar los recortes"""
    e = next(x for x in ESCENAS if x.nombre == esc)
    items = ['__fondo__'] + [c.nombre for c in e.capas]
    tw = 240; th = round(tw * CH / CW)
    out = Image.new('RGB', (tw * min(6, len(items)), (th + 26) * math.ceil(len(items) / 6)), (40, 40, 40))
    d = ImageDraw.Draw(out)
    yy, xx = np.mgrid[0:th, 0:tw]
    chk = Image.fromarray(np.where(((yy // 12 + xx // 12) % 2)[..., None] == 0, 205, 160).repeat(3, 2).astype(np.uint8))
    for i, it in enumerate(items):
        m = meta(esc, it)
        im = Image.open(os.path.join(capas_dir(esc), m['etapas'][-1])).resize((tw, th))
        tile = chk.copy()
        if im.mode == 'RGBA': tile.paste(im, (0, 0), im)
        else: tile = im.convert('RGB')
        x, y = (i % 6) * tw, (i // 6) * (th + 26)
        out.paste(tile, (x, y + 26))
        d.text((x + 6, y + 6), f"{'fondo' if it == '__fondo__' else it} · {len(m['etapas'])} et.", fill=(255, 255, 255))
    return out
