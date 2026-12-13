#!/usr/bin/env python3
"""Motor «dibujo»: video ilustrado con los estilos de claude-drawing (vendor/claude-drawing), numpy + Pillow.
uso: $PY dibujo.py init <work> [--estilo=<slug>]   → <work>/escenas.py (plantilla, si no existe) + <work>/dibujo/
     $PY dibujo.py pintar <work> [--solo=s2,s4] [--par=N] [--todo]
                                                   → capas/etapas en <work>/dibujo/capas/ (con caché) + <work>/dibujo/ilustraciones/
     $PY dibujo.py stills <work> [--at=1,5.2]      → recorre el video (errores/avisos) + <work>/stills/NN.jpg + <work>/sheet.jpg
     $PY dibujo.py render <work> [--par=N]         → <work>/video.mp4 + timeline.json + sfx.json (después mix.py y qc.py)
     $PY dibujo.py log <work>                      → guarda tratamiento.json en ~/.config/motion/dibujo/<marca>.json
     $PY dibujo.py history <marca>                 → últimos tratamientos de la marca en modo dibujo
     $PY dibujo.py estilos [filtro]                → los 83 estilos (slug · módulo · descripción)
"""
import os as _o, sys as _s, subprocess as _sp
if _o.name == 'nt' and __name__ == '__main__' and not _s.flags.utf8_mode:
    _s.exit(_sp.run([_s.executable, '-X', 'utf8', '-I', _o.path.abspath(__file__), *_s.argv[1:]]).returncode)
import os, sys, json, time, math, shutil, subprocess
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SK, 'dibujo'))
sys.path.insert(0, HERE)
HIST = os.path.expanduser('~/.config/motion/dibujo')
ESTILOS = os.path.join(SK, 'dibujo', 'estilos.json')


def rj(f):
    return json.load(open(f, encoding='utf-8'))


def opts(argv):
    o, pos = {}, []
    for a in argv:
        if a.startswith('--'):
            k, _, v = a[2:].partition('=')
            o[k] = v if v else True
        else:
            pos.append(a)
    return o, pos


def _env1():
    for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
        os.environ[k] = '1'


def estilos():
    return rj(ESTILOS)


def estilo_info(slug):
    for e in estilos():
        if e['slug'] == slug or e['modulo'] == slug:
            return e
    return None


# ------------------------------------------------------------------ init
def cmd_init(WD, o):
    import kit
    kit.configurar(WD, cargar=False)
    slug = o.get('estilo') if o.get('estilo') not in (None, True) else kit.estilo_slug()
    if not slug:
        sys.exit('✗ falta el estilo: --estilo=<slug>, config.json → "estilo" o brand.json → motion.estilo (ver `dibujo.py estilos`)')
    info = estilo_info(slug)
    if not info:
        sys.exit(f'✗ estilo desconocido: {slug} (ver `dibujo.py estilos`)')
    cfgf = os.path.join(WD, 'config.json'); cfg = rj(cfgf)
    if cfg.get('estilo') != info['slug'] or cfg.get('modo') != 'dibujo':
        cfg['estilo'] = info['slug']; cfg['modo'] = 'dibujo'
        json.dump(cfg, open(cfgf, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    os.makedirs(os.path.join(WD, 'dibujo'), exist_ok=True)
    f = os.path.join(WD, 'escenas.py')
    if not os.path.exists(f):
        src = open(os.path.join(SK, 'dibujo', 'plantilla.py'), encoding='utf-8').read()
        src = (src.replace('<NAME>', cfg.get('name', 'VIDEO')).replace('<MODULO>', info['modulo'])
               .replace('<CLASE>', info['clase']).replace('<ESTILO>', info['slug']))
        open(f, 'w', encoding='utf-8').write(src)
    lib = os.path.join(SK, 'vendor', 'claude-drawing', 'lib', info['modulo'] + '.py')
    ej = ', '.join(os.path.join(SK, 'vendor', 'claude-drawing', 'examples', x) for x in info.get('ejemplos', []))
    print(f'✓ {f} · {kit.FW}×{kit.FH} (lienzo {kit.CW}×{kit.CH}, margen {kit.MX}/{kit.MY}) · {kit.TOTAL:.1f} s · {kit.FPS} fps')
    print(f'  estilo {info["slug"]}: {info["nombre"]} → {lib} (clase {info["clase"]})')
    if ej: print(f'  ejemplos: {ej}')
    if info.get('notas'): print(f'  ojo: {info["notas"]}')


# ------------------------------------------------------------------ pintar
_W = None


def _init_worker(WD):
    global _W
    _env1()
    import kit
    kit.configurar(WD)
    _W = WD


def _job(args):
    esc, item, outdir, h = args
    import kit
    seg = kit.pintar_item(esc, item, outdir)
    m = os.path.join(outdir, f'{item}.json')
    d = rj(m); d['hash'] = h; json.dump(d, open(m, 'w'))
    return esc, item, seg


def cmd_pintar(WD, o):
    import kit
    t0 = time.time()
    mod = kit.configurar(WD)
    hh = kit._helpers_hash(mod)
    solo = set(str(o['solo']).split(',')) if o.get('solo') not in (None, True) else None
    jobs = []
    for e in kit.ESCENAS:
        if solo and e.nombre not in solo:
            continue
        od = kit.capas_dir(e.nombre); os.makedirs(od, exist_ok=True)
        items = [('__fondo__', kit.fondo_hash(e, hh))] + [(c.nombre, kit.capa_hash(e, c, hh)) for c in e.capas]
        for it, h in items:
            mf = os.path.join(od, f'{it}.json')
            ok = False
            if os.path.exists(mf) and not o.get('todo'):
                m = rj(mf)
                ok = m.get('hash') == h and all(os.path.exists(os.path.join(od, x)) for x in m['etapas'])
            if not ok:
                jobs.append((e.nombre, it, od, h))
    par = max(1, min(int(o.get('par') or max(1, (os.cpu_count() or 4) - 2)), 8, len(jobs) or 1))
    print(f'{len(jobs)} capa(s) para pintar en {par} proceso(s){"" if jobs else " (todo en caché)"}', flush=True)
    seg = {}
    if jobs:
        with ProcessPoolExecutor(par, initializer=_init_worker, initargs=(WD,)) as ex:
            for esc, it, s in ex.map(_job, jobs):
                seg.setdefault(esc, []).append((it, s))
                print(f'  {esc}/{"fondo" if it == "__fondo__" else it}: {s:.1f} s', flush=True)
    # vistas para revisar
    ID = os.path.join(WD, 'dibujo', 'ilustraciones'); os.makedirs(ID, exist_ok=True)
    kit._meta.clear(); kit._cache.clear()
    for e in kit.ESCENAS:
        if solo and e.nombre not in solo:
            continue
        try:
            kit.componer_escena(e, e.fin - 0.05).save(os.path.join(ID, f'{e.nombre}.png'))
            mid = [c for c in e.capas if c.claves and any(k[1] == -1 for k in c.claves)]
            if mid:   # hay variantes que se van: también el estado antes del primer cambio
                tt = min(k[0] for c in mid for k in c.claves if k[1] == -1) - 0.05
                kit.componer_escena(e, tt).save(os.path.join(ID, f'{e.nombre}_antes.png'))
            kit.vista_capas(e.nombre).save(os.path.join(ID, f'{e.nombre}_capas.jpg'), quality=85)
        except Exception as x:
            print(f'⚠️  {e.nombre}: no pude componer la vista ({x})')
    dt = time.time() - t0
    try:
        import timing; timing.log(WD, 'Pintar (modo dibujo)', dt)
    except Exception:
        pass
    for esc, l in seg.items():
        print(f'  {esc}: {sum(s for _, s in l):.0f} s de pintura ({len(l)} capa/s)')
    print(f'✓ ilustraciones en {ID} ({dt:.0f} s)')


# ------------------------------------------------------------------ stills
def _said(VO, t):
    return ' '.join(w['w'] for w in VO['words'] if w['s'] <= t + 0.4 and w['e'] >= t - 0.8)


def cmd_stills(WD, o):
    import kit
    import numpy as np
    kit.configurar(WD)
    errs, warn, direc = [], {}, []
    # capas sin pintar o desactualizadas
    mod = sys.modules['escenas']; hh = kit._helpers_hash(mod)
    for e in kit.ESCENAS:
        od = kit.capas_dir(e.nombre)
        for it, h in [('__fondo__', kit.fondo_hash(e, hh))] + [(c.nombre, kit.capa_hash(e, c, hh)) for c in e.capas]:
            mf = os.path.join(od, f'{it}.json')
            if not os.path.exists(mf):
                errs.append(f'{e.nombre}/{it}: sin pintar (correr dibujo.py pintar)')
            elif rj(mf).get('hash') != h:
                errs.append(f'{e.nombre}/{it}: cambió el código y no se volvió a pintar (dibujo.py pintar)')
        cic = {n for (ns, *_r) in e.ciclos for n in ns}
        for c in e.capas:
            if c.claves is None and c.spec is None and c.nombre not in cic:
                warn[f'{e.nombre}/{c.nombre}: la capa no aparece nunca (falta claves/pintando/desde/variante/ciclo)'] = 99
    if errs:
        for x in errs: print('✗ ' + x)
        sys.exit(1)
    # recorrido: 6 cuadros por segundo a escala chica
    dt, prev, st, sa = 1 / 6, None, 0, 0
    quiet, busy, dark, n, bn, ba, bm = [], [], 0, 0, 0, 0, 0
    def endq(t):
        nonlocal st
        if st >= 15 and sa < kit.VOZ_FIN - 0.5: quiet.append((sa, min(t, kit.VOZ_FIN)))
        st = 0
    t = 0.0
    while t <= kit.TOTAL:
        info = {'textos': []}
        try:
            im = kit.cuadro(t, escala=0.1, quieto=True, info=info)
        except Exception as x:
            errs.append(f'{t:.2f} s: {x}'); t += dt
            if len(errs) > 5: break
            continue
        a = np.asarray(im, np.float32)
        if prev is not None:
            if np.abs(a - prev).mean() < 0.05:
                if not st: sa = t - dt
                st += 1
            else:
                endq(t - dt)
        prev = a
        nw = sum(x['palabras'] for x in info['textos'])
        if nw > 14:
            if not bn: ba = t
            bn += 1; bm = max(bm, nw)
        else:
            if bn >= 6: busy.append((ba, t, bm))
            bn = 0; bm = 0
        for x in info['textos']:
            x0, y0, x1, y1 = x['bbox']
            if x0 < 0 or y0 < 0 or x1 > kit.FW or y1 > kit.FH:
                warn[f'texto fuera de cuadro: "{x["texto"]}"'] = warn.get(f'texto fuera de cuadro: "{x["texto"]}"', 0) + 1
            elif min(x0, kit.FW - x1) < 40 * kit.U:
                k = f'texto pegado al borde (< 40 px): "{x["texto"]}"'; warn[k] = warn.get(k, 0) + 1
            if x['size'] < 30:
                k = f'texto chico ({x["size"]:.0f} px < 30): "{x["texto"]}"'; warn[k] = warn.get(k, 0) + 1
        if kit.tono_en(t) == 'dark': dark += 1
        n += 1; t += dt
    endq(kit.TOTAL)
    f1 = lambda x: f'{x:.1f}'
    for a_, b_ in quiet:
        direc.append(f'casi quieto {f1(b_ - a_)} s (de {f1(a_)} a {f1(b_)} s): que algo viva (balanceo, ciclo, etapa, cámara)')
    for a_, b_, m in busy:
        direc.append(f'mucho texto en pantalla ({m} palabras, de {f1(a_)} a {f1(b_)} s): dejar solo la palabra clave')
    if n and dark / n > 0.35:
        direc.append(f'fondo oscuro el {round(dark / n * 100)} % del video: predominan los claros')
    E = kit.ESCENAS
    for i, e in enumerate(E):
        d = (E[i + 1].inicio if i + 1 < len(E) else kit.VOZ_FIN) - e.inicio
        if d > 14: direc.append(f'escena {e.nombre} dura {f1(d)} s: partirla o cambiar de encuadre adentro (4–12 s)')
    trs = [e.tr for e in E[1:]]
    if len(trs) >= 3 and len(set(trs)) == 1 and trs[0] != 'cut':
        direc.append(f"todas las transiciones son '{trs[0]}': variar o cortar en seco")
    if trs.count('fade') >= 3:
        direc.append(f"{trs.count('fade')} transiciones 'fade': usar push/wipe o corte")
    if kit.TOTAL > 20 and len(E) < math.floor(kit.VOZ_FIN / 14):
        direc.append(f'{len(E)} escenas para {f1(kit.TOTAL)} s: faltan cambios de lugar')
    for e in E:
        if e.tr_dur < 0.6 and e.tr.startswith('push') and e is not E[0]:
            direc.append(f'escena {e.nombre}: paneo de {e.tr_dur} s, se siente brusco (0,8–1,1 s)')
    trf = os.path.join(WD, 'tratamiento.json')
    if not os.path.exists(trf):
        direc.append('falta tratamiento.json (idea, mundo, estilo, huella)')
    else:
        tr = rj(trf); h = os.path.join(HIST, (kit.CFG.get('brand') or 'editorial') + '.json')
        prevs = [x for x in (rj(h) if os.path.exists(h) else []) if x.get('work') != WD]
        if not tr.get('huella') or not tr.get('estilo'):
            direc.append('tratamiento.json sin "estilo" o "huella"')
        elif prevs and prevs[-1].get('estilo') == tr.get('estilo') and prevs[-1].get('huella') == tr.get('huella'):
            direc.append(f'mismo estilo y huella que el video anterior de la marca ({prevs[-1].get("name")})')
    # cuadros clave
    if o.get('at') not in (None, True):
        ts = [float(x) for x in str(o['at']).split(',')]
    else:
        ts = [b['s'] + (b['e'] - b['s']) * 0.6 for b in kit.VO['beats']] + [e.inicio for e in E[1:]] + [kit.TOTAL - 0.2]
    ts = sorted(set(round(max(0, min(kit.TOTAL - 0.04, x)), 2) for x in ts))
    SD = os.path.join(WD, 'stills'); shutil.rmtree(SD, ignore_errors=True); os.makedirs(SD)
    for i, x in enumerate(ts):
        kit.cuadro(x).save(os.path.join(SD, f'{i + 1:02d}.jpg'), quality=85)
    port = kit.FH > kit.FW; cols = 8 if port else 5; cw = 170 if port else 270
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(SD, '%02d.jpg'), '-vf',
                    f'scale={cw}:-1,tile={cols}x{math.ceil(len(ts) / cols)}:padding=4:color=black', '-frames:v', '1', os.path.join(WD, 'sheet.jpg')])
    print(f'{len(E)} escenas · {kit.TOTAL:.1f} s · {kit.FW}×{kit.FH}')
    for i, x in enumerate(ts):
        print(f'{i + 1:2d}  {x:6.2f} s  {_said(kit.VO, x)}')
    for x in errs: print('✗ ' + x)
    for k, v in warn.items():
        if v >= 5: print('⚠️  ' + k)
    if direc:
        print('Dirección:')
        for d in direc: print('⚠️  ' + d)
    print(f'hoja: {os.path.join(WD, "sheet.jpg")} ({len(ts)} cuadros, en orden; {cols} por fila)')
    if errs: sys.exit(1)


# ------------------------------------------------------------------ render
def _chunk(args):
    WD, a, b, path = args
    _env1()
    import kit
    kit.configurar(WD)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{kit.FW}x{kit.FH}', '-r', str(kit.FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(kit.FPS), path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(kit.cuadro(i / kit.FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError(f'ffmpeg falló en el tramo {a}-{b}')
    return b - a


def cmd_render(WD, o):
    import kit
    t0 = time.time()
    kit.configurar(WD)
    N = math.ceil(kit.TOTAL * kit.FPS)
    K = max(1, min(int(o.get('par') or 8), os.cpu_count() or 4, N))
    tmp = os.path.join(WD, 'dibujo', 'chunks'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    bounds = [round(N * k / K) for k in range(K + 1)]
    jobs = [(WD, bounds[k], bounds[k + 1], os.path.join(tmp, f'c{k:02d}.mp4')) for k in range(K) if bounds[k] < bounds[k + 1]]
    with ProcessPoolExecutor(len(jobs)) as ex:
        list(ex.map(_chunk, jobs))
    lf = os.path.join(tmp, 'list.txt')
    open(lf, 'w').write(''.join(f"file '{j[3]}'\n" for j in jobs))
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lf, '-c', 'copy', os.path.join(WD, 'video.mp4')])
    if r.returncode: sys.exit('✗ falló la unión de segmentos')
    shutil.rmtree(tmp, ignore_errors=True)
    lst = os.path.join(WD, 'dibujo', 'sfx_lista.json')
    json.dump(kit.SFX, open(lst, 'w'))
    mx = kit.CFG.get('sfx_max', 6)
    r = subprocess.run(['node', os.path.join(HERE, 'sfxres.js'), WD, lst, str(mx)], capture_output=True, text=True)
    if r.returncode: print('⚠️  sfxres.js: ' + (r.stderr or r.stdout).strip()); json.dump([], open(os.path.join(WD, 'sfx.json'), 'w'))
    elif r.stderr.strip(): print(r.stderr.strip())
    json.dump({'modo': 'dibujo', 'total': kit.TOTAL, 'W': kit.FW, 'H': kit.FH, 'fps': kit.FPS, 'frames': N},
              open(os.path.join(WD, 'timeline.json'), 'w'), indent=1)
    s = time.time() - t0
    try:
        import timing; timing.log(WD, 'Render (modo dibujo)', s)
    except Exception:
        pass
    nsfx = len(rj(os.path.join(WD, 'sfx.json')))
    mb = os.path.getsize(os.path.join(WD, 'video.mp4')) / 1e6
    print(f'✓ {os.path.join(WD, "video.mp4")} · {N} cuadros · {nsfx} SFX · {mb:.0f} MB · {s:.0f} s')


# ------------------------------------------------------------------ historial
def cmd_log(WD):
    cfg = rj(os.path.join(WD, 'config.json')); f = os.path.join(WD, 'tratamiento.json')
    if not os.path.exists(f):
        print('⚠️  sin tratamiento.json: no se guarda historial'); return
    os.makedirs(HIST, exist_ok=True); h = os.path.join(HIST, (cfg.get('brand') or 'editorial') + '.json')
    allh = rj(h) if os.path.exists(h) else []
    e = dict(name=cfg.get('name'), work=WD, date=time.strftime('%Y-%m-%d'), **rj(f))
    e.setdefault('estilo', cfg.get('estilo'))
    i = next((k for k, x in enumerate(allh) if x.get('work') == WD), None)
    if i is None: allh.append(e)
    else: allh[i] = e
    json.dump(allh, open(h, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(f'✓ historial dibujo de {cfg.get("brand")}: {len(allh)} video(s)')


def cmd_history(slug):
    h = os.path.join(HIST, slug + '.json')
    if not os.path.exists(h):
        print(f'(sin videos en modo dibujo para {slug})'); return
    for x in rj(h)[-5:]:
        print(f"- {x.get('date')} {x.get('name')}: {x.get('idea', '')} · mundo: {x.get('mundo', '')} · estilo: {x.get('estilo', '')} · huella: {x.get('huella', '')}")


def cmd_estilos(filtro=None):
    L = estilos()
    f = (filtro or '').lower()
    n = 0
    for e in L:
        line = f"{e['slug']:<16} lib/{e['modulo']}.py · {e['clase']:<18} {e['desc']}"
        if not f or f in line.lower() or f in e.get('sirve', '').lower():
            print(line); n += 1
    print(f'({n} de {len(L)} estilos · detalle en reference/dibujo-estilos.md)')


if __name__ == '__main__':
    o, pos = opts(sys.argv[1:])
    if not pos:
        print(__doc__); sys.exit(0)
    cmd = pos[0]
    if cmd == 'estilos':
        cmd_estilos(pos[1] if len(pos) > 1 else None); sys.exit(0)
    if len(pos) < 2:
        print(__doc__); sys.exit(1)
    if cmd == 'history':
        cmd_history(pos[1]); sys.exit(0)
    WD = os.path.abspath(pos[1])
    try:
        {'init': lambda: cmd_init(WD, o), 'pintar': lambda: cmd_pintar(WD, o), 'stills': lambda: cmd_stills(WD, o),
         'render': lambda: cmd_render(WD, o), 'log': lambda: cmd_log(WD)}.get(cmd, lambda: sys.exit(f'comando desconocido: {cmd}'))()
    except SystemExit:
        raise
    except Exception as x:
        import traceback; traceback.print_exc()
        print(f'✗ {x}'); sys.exit(1)
