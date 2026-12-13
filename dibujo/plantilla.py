# <NAME> · escenas.py del motor «dibujo» (estilo: <ESTILO>). Ver reference/dibujo.md.
# Flujo: dibujo.py pintar (pinta capas, con caché) → mirar <work>/dibujo/ilustraciones/ → dibujo.py stills → finish.sh
# Reglas: dibujá en coordenadas de LIENZO (CW×CH, con margen MX/MY para la cámara); px(x,y)/pts([...]) pasan de
# coordenadas de cuadro (FW×FH) a lienzo. Lo importante entre el 13 % y el 78 % del alto (abajo van los subtítulos).
from kit import *                       # escena, w, we, B, sfx, tratamiento, px, pts, COL, FW FH CW CH MX MY U TOTAL
import numpy as np
from <MODULO> import <CLASE>            # librería: vendor/claude-drawing/lib/<MODULO>.py (mirar examples/ del estilo)

tratamiento(idea='…', mundo='…', estilo='<ESTILO>', huella='concepto / n escenas / cómo abre / cómo cierra')


def lienzo():
    """un lienzo nuevo del estilo, del tamaño del lienzo (con margen). Mismo seed siempre: la caché depende de eso."""
    return <CLASE>(CW, CH, seed=7)


# ---------- motivos de este video (funciones que dibujan sobre un lienzo `c`) ----------
def protagonista(c, x, y, s=1.0, estado='bien'):
    pass   # dibujar con la API del estilo; reusar en varias escenas (continuidad)


# ---------- escena 1 ----------
s1 = escena('s1', 0, cam=((1.0, 0, 10), (1.05, 0, -20)), tono='light')


@s1.fondo
def _(c):
    # fondo completo; c.stage('nombre') guarda etapas que después "se van pintando"
    c.stage('papel')


@s1.capa('heroe', prof=1.0, pivote=(540, 1200), balanceo=(0.5, 3.6, 0))
def _(c):
    protagonista(c, *px(540, 1200))
    c.stage('boceto')


s1.pintando('fondo', 0.0, 0.8)                 # las etapas del fondo, repartidas
s1.pintando('heroe', w('palabra'), w('otra'))  # las etapas de la capa, sobre la frase
s1.rotulo('palabra', w('palabra'), y=330, fuente='acento', size=120)

# ---------- escena 2 (variantes y ciclos) ----------
# s2 = escena('s2', B('b03').s - .3, tr='push_up', tono='accent')
# @s2.capa('sano') … @s2.capa('marchito') …
# s2.siempre('sano'); s2.variante('sano', 'marchito', w('mal'), dur=.9)
# s2.ciclo(['gota0', 'gota1', 'gota2'], w('riega'), periodo=.12)

# ---------- sonidos (máx. config.sfx_max, sin 'boom') ----------
# sfx('whoosh', s2.inicio) · sfx('pop', w('florece'))
