# Motor «píxeles 3D» de Punto

Segundo motor de animación, separado del de `engine.html`. Dibuja vóxeles (cubos) en 3D real con proyección,
orden de pintor y luz por cara, más partículas de píxeles en varias profundidades. Python + cairo, sin navegador.

| Archivo | Qué hace |
| --- | --- |
| `pixel_navidad.py` | Prueba de estilo de 5 s: nieve de píxeles que arma un árbol de vóxeles; Punto pone la estrella. Contiene las funciones base (`project`, `cube_polys`, `punto`). |
| `navidad_reel.py` | Reel «Punto · Navidad 2026: el clima no se decidió» (30 s): noche con nieve → 31 °C con confeti → lluvia → arcoíris → cierre de noche. |
| `leydatos_reel.py` | Reel «Punto explica · La ley de datos se movió» (27 s): día de verano en los cerros de Viña; un calendario de vóxeles pasa del 1 de diciembre de 2026 al 15 de octubre de 2027 (Ley 21.855) y tres pasos para partir en enero con Doña Rosa. Hojas con textura en el plano del calendario (`quad_tex`) y Punto con las nueve expresiones de `src/lib/punto.ts`. Render en paralelo (`PROCS=2`). |
| `audio_leydatos.py` | Funk liviano a 100 bpm con clavinet Karplus-Strong, efectos de hojas, campana y «pops» de tarjetas. |
| `inventario_reel.py` | Reel «El barrio de Punto · Ep. 06: Doña Rosa y el inventario del 31» (27 s): interior de la ferretería al atardecer (ventana con cielo dorado, cerros y casas en capas), estantería de vóxeles con cajas, latas de pintura con asa y frascos de tornillos (`box_polys` para cajas con tamaño por eje), el gato bota una caja, Punto «escanea» la estantería y cada objeto queda con su visto. Cierre en Umbra con la estantería en miniatura y el chip de la fuente (SII). |
| `audio_inventario.py` | Piano ragtime de almacén a 112 bpm (honky-tonk), contrabajo y wood-block; lápiz, caída de la caja, «pings» del barrido y caja registradora. |
| `honorarios_reel.py` | Reel «Punto explica · Boletas de honorarios: desde hoy se retiene 16%» (27 s): mañana del 1 de enero con neblina en la calle del barrio (cerros y casas en capas, local con la cortina abajo, tienda de ropa de Fer con toldo, confeti de anoche en la vereda). Calculadora de vóxeles con pantalla LCD en textura, panel solar y teclas con relieve y signo (se hunden al presionarlas): 15,25% → 16% → $160.000 → 17% (2028, cuando el gato pisa una tecla). Tres pasos; cierre en Umbra con la calculadora en miniatura y el chip de la fuente (SII · Ley 21.133). |
| `audio_honorarios.py` | Vals de mañana en 3/4 a 150 bpm con arpa pulsada (Karplus-Strong), flauta con vibrato y contrabajo; «bips» de teclas, campanita en cada cambio de número, maullido y arpegio de cierre. |
| `audio_navidad.py` | Música original por tramos del reel de Navidad, normalizar a -14 LUFS al codificar. |

## Requisitos

```bash
pip install --break-system-packages cairocffi pillow numpy scipy fonttools brotli
# Fuentes: convertir los woff2 de ../fonts a ttf en ~/.fonts
python3 -c "from fontTools.ttLib import TTFont;import os
for f in ['outfit-latin-wght-normal','manrope-latin-wght-normal','jetbrains-mono-latin-400-normal']:
    t=TTFont('../fonts/'+f+'.woff2');t.flavor=None;t.save(os.path.expanduser('~/.fonts/'+f+'.ttf'))"
```

## Uso

```bash
python3 navidad_reel.py frames            # 900 cuadros, ~1,5 min
python3 navidad_reel.py prueba 3,13.5,20  # solo algunos cuadros para revisar
python3 audio_navidad.py
ffmpeg -framerate 30 -i frames/f%05d.jpg -i audio_navidad.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 \
  -c:v libx264 -crf 24 -maxrate 4.5M -bufsize 9M -pix_fmt yuv420p -c:a aac -b:a 160k -shortest punto-navidad-2026.mp4
```

La nieve de píxeles genera mucho detalle: con `-crf 18` el archivo pasa de 20 MB y Notion no lo acepta;
`-crf 24` con `-maxrate 4.5M` deja ~11 MB sin pérdida visible.
