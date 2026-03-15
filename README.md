# paradoja

> *¿Cómo se ven y cómo suenan las paradojas?*

`paradoja` toma una frase paradójica, la parte en dos mitades semánticas, y genera simultáneamente una **animación visual** y una **composición sonora** donde esas dos mitades intentan encontrarse — y nunca pueden.

Es una exploración de la contradicción como forma. La paradoja no tiene resolución lógica; el programa tampoco la tiene.

---

## El mecanismo

Cada paradoja se divide en dos voces:

```
"Cuanto más libre soy,   →   más esclavo soy de mi libertad."
        VOZ 1                         VOZ 2
```

**Visual:** Cada voz genera una curva paramétrica cuya forma está codificada en el contenido léxico del texto (entropía por palabra → amplitud de armónicos). Las dos curvas orbitan continuamente intentando converger. Cuando se acercan al máximo — el punto de colapso lógico — hay un destello blanco y las curvas colapsan brevemente en una sola figura. Luego se separan de nuevo. Para siempre.

**Sonoro (FoxDot):** La voz 1 genera una melodía. La voz 2 genera su **inversión melódica exacta** — cada intervalo reflejado en espejo. Suenan simultáneas, en panning opuesto (izquierda / derecha). Un acorde de tritono grave (el *diabolus in musica* medieval — el intervalo históricamente considerado "diabólico" por su tensión irresoluble) sostiene la armonía. La música nunca cadencia. Queda suspendida como la lógica de la paradoja.

---

## Instalación

```bash
pip install numpy matplotlib FoxDot
```

Para el sonido también necesitas **SuperCollider** corriendo:

```supercollider
FoxDot.start
```

Si no tienes SuperCollider, el programa funciona igual en modo solo visual.

---

## Uso

### Paradoja aleatoria (de la colección interna)

```bash
python paradoja.py
```

### Tu propia paradoja

```bash
python paradoja.py --paradoja "Solo sé que no sé nada"
python paradoja.py --paradoja "Cuanto más libre soy, más esclavo soy de mi libertad"
```

### Desde archivo (elige una al azar)

```bash
python paradoja.py --file mis_paradojas.txt
```

### Recorrer todas las paradojas en secuencia

```bash
python paradoja.py --todas
```

### Solo visual (sin FoxDot)

```bash
python paradoja.py --solo-visual
python paradoja.py --paradoja "Esta frase es falsa" --solo-visual
```

### Solo sonido (sin ventana)

```bash
python paradoja.py --solo-sonido --bpm 60
```

### Ver todas las paradojas disponibles y cómo se parten

```bash
python paradoja.py --listar
```

---

## Opciones

| Flag | Descripción | Default |
|------|-------------|---------|
| `--paradoja / -p` | Paradoja entre comillas | aleatoria |
| `--file / -f` | .txt con paradojas (una por línea) | — |
| `--todas` | Recorre todas las internas | — |
| `--bpm` | Velocidad FoxDot | `72` |
| `--velocidad / -v` | Velocidad animación | `1.0` |
| `--duracion / -d` | Duración en segundos | `30` |
| `--solo-visual` | Sin FoxDot | — |
| `--solo-sonido` | Sin ventana | — |
| `--listar` | Muestra colección interna | — |

---

## Colección interna

El programa incluye 10 paradojas en español listas para usar. Puedes añadir las tuyas en `mis_paradojas.txt`, una por línea.

```
Esta frase es falsa.
Soy el mentiroso más honesto que existe.
Solo sé que no sé nada.
El silencio grita más fuerte que cualquier palabra.
Cuanto más libre soy, más esclavo soy de mi libertad.
...
```

---

## Cómo funciona por dentro

```
paradoja
   │
   ├── partir_paradoja()     # detecta el punto de quiebre semántico
   │                         # (conjunciones adversativas, comas, o mitad exacta)
   │
   ├── texto_a_notas()       # entropía de Shannon por palabra → grado en escala menor
   │
   ├── invertir_melodia()    # reflejo exacto de intervalos (inversión contrapuntística)
   │
   ├── generar_curva_paradoja()  # notas → amplitudes de armónicos → curva paramétrica
   │
   ├── distancia_minima_curvas() # detecta el colapso lógico (máxima proximidad)
   │
   └── FoxDot               # p1 (voz directa) + p2 (inversión) + p3 (tritono)
```

---

## Estructura del proyecto

```
paradoja/
├── paradoja.py
├── mis_paradojas.txt
├── requirements.txt
└── README.md
```

---

## Contexto

Este proyecto forma parte de una serie de herramientas de **arte y tecnología emergente** que exploran la intersección entre lógica, lenguaje y formas sonoro-visuales.

Relacionado con:
- Arte generativo y visualización de datos lingüísticos
- Live coding musical (TOPLAP / Algorave)
- Lógica paraconsistente y semántica de la contradicción
- Arte de sistemas y estética procesual

La inversión melódica es una técnica del contrapunto clásico (Bach la usó extensivamente en *El arte de la fuga*). El tritono como "diabolus in musica" viene de la teoría musical medieval. Aquí ambos sirven para hacer audible lo que la lógica no puede resolver.

---

## Licencia

MIT — úsalo, preséntalo, contradícelo.
