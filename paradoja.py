"""
paradoja.py
─────────────────────────────────────────────────────────────────────────────
Visualiza y hace sonar las paradojas.

Toma una paradoja (o cualquier frase con contradicción interna) y:

  VISUAL  — Cada mitad de la paradoja genera una curva paramétrica.
             Las dos curvas orbitan intentando encontrarse.
             Nunca cierran. Nunca resuelven.
             En el punto de máxima cercanía: destello — el colapso lógico.

  SONORO  — La primera mitad genera una melodía (entropía → notas).
             La segunda mitad genera su inversión exacta en espejo.
             Suenan simultáneas con FoxDot. Sin cadencia final.
             La música queda suspendida como la lógica de la paradoja.

Uso:
    python paradoja.py
    python paradoja.py --paradoja "Esta frase es falsa"
    python paradoja.py --file mis_paradojas.txt
    python paradoja.py --solo-visual
    python paradoja.py --solo-sonido
    python paradoja.py --velocidad 0.5
─────────────────────────────────────────────────────────────────────────────
"""

import argparse
import math
import re
import sys
import time
import threading
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Circle
from collections import Counter

# ── FoxDot ──────────────────────────────────────────────────────────────────
try:
    from foxdot import *
    FOXDOT_AVAILABLE = True
except ImportError:
    FOXDOT_AVAILABLE = False

# ── Paradojas internas ───────────────────────────────────────────────────────
PARADOJAS = [
    "Esta frase es falsa.",
    "Soy el mentiroso más honesto que existe.",
    "Solo sé que no sé nada.",
    "Nadie va ya a ese lugar porque está demasiado lleno.",
    "La única constante es el cambio.",
    "Cuanto más libre soy, más esclavo soy de mi libertad.",
    "El silencio grita más fuerte que cualquier palabra.",
    "Soy invisible para todos los que me ven.",
    "Este momento nunca existió pero siempre existirá.",
    "La paradoja de la paradoja es que no es una paradoja.",
]

# ── Escalas ──────────────────────────────────────────────────────────────────
ESCALA_BASE = [0, 2, 3, 5, 7, 8, 10]  # menor natural

# ── Utilidades lingüísticas ──────────────────────────────────────────────────

def shannon_entropy(texto: str) -> float:
    if not texto:
        return 0.0
    freq = Counter(texto.lower())
    total = len(texto)
    return -sum((c / total) * math.log2(c / total) for c in freq.values())


def partir_paradoja(texto: str) -> tuple[str, str]:
    """
    Divide la paradoja en dos mitades semánticas.
    Intenta cortar por conjunciones adversativas, comas o punto medio.
    """
    conectores = [
        r'\bpero\b', r'\bsino\b', r'\baunque\b', r'\bsin embargo\b',
        r'\bno obstante\b', r'\ba pesar\b', r'\bcuando\b', r'\bporque\b',
        r'\bpues\b', r'\bsi\b', r',', r';'
    ]
    for patron in conectores:
        partes = re.split(patron, texto, maxsplit=1, flags=re.IGNORECASE)
        if len(partes) == 2 and len(partes[0].strip()) > 3 and len(partes[1].strip()) > 3:
            return partes[0].strip(), partes[1].strip()

    # Fallback: cortar por la mitad de palabras
    palabras = texto.split()
    mitad = len(palabras) // 2
    return " ".join(palabras[:mitad]), " ".join(palabras[mitad:])


def texto_a_notas(texto: str, n: int = 8) -> list[int]:
    """
    Convierte texto en lista de n notas usando entropía por fragmento.
    """
    palabras = texto.split() or [texto]
    notas = []
    for i in range(n):
        palabra = palabras[i % len(palabras)]
        ent = shannon_entropy(palabra)
        # Normalizar a índice de escala
        idx = int((ent / 3.5) * (len(ESCALA_BASE) - 1))
        idx = max(0, min(idx, len(ESCALA_BASE) - 1))
        notas.append(ESCALA_BASE[idx])
    return notas


def invertir_melodia(notas: list[int]) -> list[int]:
    """
    Inversión melódica exacta: cada intervalo se refleja en espejo.
    """
    if len(notas) < 2:
        return notas
    invertidas = [notas[0]]
    for i in range(1, len(notas)):
        intervalo = notas[i] - notas[i - 1]
        invertidas.append(invertidas[-1] - intervalo)
    # Mantener en rango MIDI razonable
    min_n = min(invertidas)
    if min_n < 0:
        invertidas = [n - min_n for n in invertidas]
    return invertidas


# ── Motor visual ─────────────────────────────────────────────────────────────

def generar_curva_paradoja(notas: list[int], fase: float, radio: float = 1.0,
                            offset: tuple = (0, 0)) -> tuple[np.ndarray, np.ndarray]:
    """
    Genera una curva paramétrica cuya forma está determinada por las notas.
    Cada nota modula la amplitud de un armónico de la curva.
    La fase hace que la curva rote continuamente.
    """
    t = np.linspace(0, 2 * np.pi, 500)
    x = np.zeros_like(t)
    y = np.zeros_like(t)

    for i, nota in enumerate(notas):
        amplitud = (nota / 12.0) * radio * 0.4
        frecuencia = i + 1
        x += amplitud * np.cos(frecuencia * t + fase * (i + 1) * 0.3)
        y += amplitud * np.sin(frecuencia * t + fase * (i + 1) * 0.3)

    # Normalizar
    max_r = max(np.sqrt(x**2 + y**2).max(), 0.01)
    x = (x / max_r) * radio + offset[0]
    y = (y / max_r) * radio + offset[1]

    return x, y


def distancia_minima_curvas(x1, y1, x2, y2) -> float:
    """Distancia mínima entre dos conjuntos de puntos."""
    pts1 = np.stack([x1, y1], axis=1)
    pts2 = np.stack([x2, y2], axis=1)
    # Muestreo para eficiencia
    step = max(1, len(pts1) // 50)
    dists = [np.min(np.sqrt(np.sum((pts2 - p)**2, axis=1)))
             for p in pts1[::step]]
    return min(dists)


def visualizar_paradoja(mitad1: str, mitad2: str, velocidad: float = 1.0,
                        duracion: float = 30.0) -> None:
    """
    Animación matplotlib de las dos curvas orbitando sin resolución.
    """
    notas1 = texto_a_notas(mitad1, n=6)
    notas2 = invertir_melodia(texto_a_notas(mitad2, n=6))

    fig, ax = plt.subplots(figsize=(9, 9), facecolor='#0a0a0a')
    ax.set_facecolor('#0a0a0a')
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.set_aspect('equal')
    ax.axis('off')

    # Título
    fig.text(0.5, 0.96, mitad1, ha='center', va='top',
             color='#aaaaaa', fontsize=10, fontstyle='italic',
             wrap=True)
    fig.text(0.5, 0.04, mitad2, ha='center', va='bottom',
             color='#666666', fontsize=10, fontstyle='italic',
             wrap=True)

    # Objetos de línea
    line1, = ax.plot([], [], color='#4fc3f7', linewidth=1.2, alpha=0.85)
    line2, = ax.plot([], [], color='#ef5350', linewidth=1.2, alpha=0.85)

    # Punto de colapso
    colapso_dot, = ax.plot([], [], 'o', color='white', markersize=8, alpha=0)

    # Texto de colapso
    colapso_txt = ax.text(0, 0, '⊗', ha='center', va='center',
                          color='white', fontsize=28, alpha=0)

    frame_data = {'fase': 0.0, 'colapso': 0.0}

    def init():
        line1.set_data([], [])
        line2.set_data([], [])
        return line1, line2, colapso_dot, colapso_txt

    def update(frame):
        fase = frame * 0.025 * velocidad
        frame_data['fase'] = fase

        # Órbitas opuestas
        x1, y1 = generar_curva_paradoja(notas1, fase,       radio=1.4, offset=(-0.3,  0.2))
        x2, y2 = generar_curva_paradoja(notas2, fase + math.pi, radio=1.4, offset=( 0.3, -0.2))

        line1.set_data(x1, y1)
        line2.set_data(x2, y2)

        # Detectar colapso (máxima proximidad)
        dist = distancia_minima_curvas(x1, y1, x2, y2)
        if dist < 0.35:
            alpha_colapso = max(0, 1.0 - dist * 3)
            colapso_dot.set_alpha(alpha_colapso)
            colapso_txt.set_alpha(alpha_colapso * 0.8)
            # Destello en color
            line1.set_color('#ffffff')
            line2.set_color('#ffffff')
        else:
            colapso_dot.set_alpha(0)
            colapso_txt.set_alpha(0)
            line1.set_color('#4fc3f7')
            line2.set_color('#ef5350')

        return line1, line2, colapso_dot, colapso_txt

    fps = 30
    total_frames = int(duracion * fps)
    ani = animation.FuncAnimation(
        fig, update, frames=total_frames,
        init_func=init, blit=True, interval=1000 / fps
    )

    plt.tight_layout()
    plt.show()


# ── Motor sonoro (FoxDot) ────────────────────────────────────────────────────

def sonar_paradoja(mitad1: str, mitad2: str, bpm: int = 72,
                   duracion: float = 30.0) -> None:
    """
    Genera dos voces en FoxDot:
      p1 — melodía de la primera mitad
      p2 — inversión exacta (segunda mitad)
    Nunca resuelven. Quedan suspendidas.
    """
    if not FOXDOT_AVAILABLE:
        print("[!] FoxDot no disponible. Solo modo visual.\n")
        return

    notas1 = texto_a_notas(mitad1, n=8)
    notas2 = invertir_melodia(notas1)

    # Duraciones: palabras más largas → notas más largas
    palabras1 = mitad1.split() or ['_']
    palabras2 = mitad2.split() or ['_']
    durs1 = [round(0.5 + len(p) / 20, 2) for p in (palabras1 * 8)[:8]]
    durs2 = [round(0.5 + len(p) / 20, 2) for p in (palabras2 * 8)[:8]]

    Clock.bpm = bpm

    print(f"\n[►] Dos voces en contradicción a {bpm} BPM")
    print(f"    Voz 1 (azul):  {mitad1[:50]}")
    print(f"    Voz 2 (roja):  {mitad2[:50]}")
    print(f"\n    p1.stop() / p2.stop() para silenciar cada voz")
    print(f"    Clock.clear() para detener todo\n")

    # Voz 1: melodía directa, synth brillante
    p1 >> pluck(notas1, oct=5, dur=durs1, amp=0.6, pan=-0.4,
                 room=0.6, verb=0.4)

    # Voz 2: inversión, synth más oscuro
    p2 >> karp(notas2, oct=4, dur=durs2, amp=0.5, pan=0.4,
                room=0.8, verb=0.6)

    # Pulso de tensión: un acorde disonante en loop
    # (tritono — el "diabolus in musica")
    p3 >> pad([0, 6], oct=3, dur=4, amp=0.15, pan=0, room=0.9)

    try:
        time.sleep(duracion)
    except KeyboardInterrupt:
        Clock.clear()
        print("\n[■] Detenido.")


# ── Modo combinado ────────────────────────────────────────────────────────────

def ejecutar_combinado(mitad1: str, mitad2: str, bpm: int, velocidad: float,
                        duracion: float) -> None:
    """Lanza sonido en hilo separado y visual en hilo principal."""
    if FOXDOT_AVAILABLE:
        hilo_sonido = threading.Thread(
            target=sonar_paradoja,
            args=(mitad1, mitad2, bpm, duracion),
            daemon=True
        )
        hilo_sonido.start()
        time.sleep(0.8)  # Dejar que FoxDot arranque

    visualizar_paradoja(mitad1, mitad2, velocidad=velocidad, duracion=duracion)

    if FOXDOT_AVAILABLE:
        try:
            Clock.clear()
        except Exception:
            pass


# ── CLI ────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="paradoja — visualiza y hace sonar las paradojas"
    )

    group = parser.add_mutually_exclusive_group()
    group.add_argument("--paradoja", "-p",
                       help="Paradoja entre comillas")
    group.add_argument("--file", "-f",
                       help="Archivo .txt con una paradoja por línea (elige una aleatoria)")
    group.add_argument("--todas", action="store_true",
                       help="Recorre todas las paradojas internas en secuencia")

    parser.add_argument("--bpm", type=int, default=72,
                        help="BPM para FoxDot (default: 72)")
    parser.add_argument("--velocidad", "-v", type=float, default=1.0,
                        help="Velocidad de la animación (default: 1.0)")
    parser.add_argument("--duracion", "-d", type=float, default=30.0,
                        help="Duración en segundos (default: 30)")
    parser.add_argument("--solo-visual", action="store_true",
                        help="Solo animación, sin FoxDot")
    parser.add_argument("--solo-sonido", action="store_true",
                        help="Solo FoxDot, sin ventana visual")
    parser.add_argument("--listar", action="store_true",
                        help="Listar todas las paradojas disponibles")

    args = parser.parse_args()

    # ── Listar ──
    if args.listar:
        print("\nParadojas disponibles:\n")
        for i, p in enumerate(PARADOJAS, 1):
            m1, m2 = partir_paradoja(p)
            print(f"  {i:2d}. {p}")
            print(f"       → voz 1: \"{m1}\"")
            print(f"       → voz 2: \"{m2}\"")
        print()
        return

    # ── Seleccionar paradoja ──
    if args.paradoja:
        seleccionadas = [args.paradoja]
    elif args.file:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                lineas = [l.strip() for l in f if l.strip()]
            import random
            seleccionadas = [random.choice(lineas)]
        except FileNotFoundError:
            print(f"[✗] No se encontró: {args.file}")
            sys.exit(1)
    elif args.todas:
        seleccionadas = PARADOJAS
    else:
        import random
        seleccionadas = [random.choice(PARADOJAS)]

    # ── Ejecutar ──
    for paradoja in seleccionadas:
        mitad1, mitad2 = partir_paradoja(paradoja)

        print(f"\n{'─'*60}")
        print(f"  PARADOJA:  {paradoja}")
        print(f"  Voz 1:     {mitad1}")
        print(f"  Voz 2:     {mitad2}")
        print(f"{'─'*60}\n")

        if args.solo_visual:
            visualizar_paradoja(mitad1, mitad2, args.velocidad, args.duracion)
        elif args.solo_sonido:
            sonar_paradoja(mitad1, mitad2, args.bpm, args.duracion)
        else:
            ejecutar_combinado(mitad1, mitad2, args.bpm, args.velocidad, args.duracion)

        if len(seleccionadas) > 1:
            time.sleep(1.0)


if __name__ == "__main__":
    main()
