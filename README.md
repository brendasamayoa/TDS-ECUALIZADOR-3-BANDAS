# Ecualizador Digital de 3 Bandas con Filtros Biquad (TDS115)

Proyecto final de **Tratamiento Digital de la Señal (TDS115)**
Universidad de El Salvador · Facultad de Ingeniería y Arquitectura · Escuela de Ingeniería Eléctrica · Ciclo II 2026
Docente: Lic. José Antonio Fuentes Velásquez

## Integrantes

| Nombre | Carnet |
| :--- | :--- |
| Brenda Alexandra Menéndez Samayoa | MS22021 |
| Victor Mauricio Larín León | LL20020 |
| Mario Vidal Valladares Alfaro | VA21031 |

## Entregables de la Fase 3

| Entregable | Dónde está |
| :--- | :--- |
| Artículo IMRDB completo (PDF) | [`Etapa_3_Final/docs/FASE_3_ARTICULO_FINAL_IMRDB.pdf`](Etapa_3_Final/docs/) |
| Diapositivas finales (PDF, 10 diapositivas) | [`Etapa_3_Final/docs/PRESENTACION_FASE_3_FINAL_10MIN.pdf`](Etapa_3_Final/docs/) |
| Video de 10 minutos | **[Ver video](PEGAR_AQUI_EL_ENLACE_DEL_VIDEO)** |
| Código final | [`Etapa_3_Final/`](Etapa_3_Final/) |
| Fases 1 y 2 | [`Etapa_1_y_2/`](Etapa_1_y_2/) y [`docs/`](docs/) |

---

## 1. ¿Qué hace el proyecto?

Separa una señal de audio en tres bandas de frecuencia, le sube o le baja el volumen a cada una entre **−12 y +12 dB** y las vuelve a sumar:

| Banda | Rango | Qué sonidos contiene | Filtro |
| :--- | :--- | :--- | :--- |
| Graves | 20 – 250 Hz | bombo, bajo, cuerpo de la voz | Butterworth pasa-bajos de 2.º orden, fc = 250 Hz |
| Medios | 250 Hz – 4 kHz | voz humana, guitarras, teclados | Biquad pasa-banda de 2.º orden, f0 ≈ 1 kHz |
| Agudos | 4 – 20 kHz | platillos, sibilancia ("s"), brillo | Butterworth pasa-altos de 2.º orden, fc = 4 kHz |

```
             ┌─► Biquad pasa-bajos (250 Hz) ──► × g_graves ─┐
 x[n] ───────┼─► Biquad pasa-banda (250–4k) ──► × g_medios ─┼──► Σ ──► y[n]
             └─► Biquad pasa-altos (4 kHz) ───► × g_agudos ─┘
```

Cada filtro es una **sección de 2.º orden (biquad)**, programada a mano con su ecuación en diferencias en **Forma Directa II Transpuesta (DF2T)**:

```
y[n]  = b0·x[n] + w1
w1    = b1·x[n] − a1·y[n] + w2
w2    = b2·x[n] − a2·y[n]
```

Esto son 5 multiplicaciones por muestra y por banda, 15 en total.

**Señal real:** se trabaja con audio a **fs = 44.1 kHz y 16 bits PCM mono**, porque fs > 2 × 20 kHz cumple Nyquist para todo el rango audible.

---

## 2. Estructura del repositorio

```
TDS-ECUALIZADOR-3-BANDAS/
├── README.md                      ← este archivo
├── docs/                          ← Fase 1: propuesta y pitch (PDF)
├── Etapa_1_y_2/                   ← Fase 2: diseño y simulación (versión entregada en semana 15)
└── Etapa_3_Final/                 ← Fase 3: versión final y completa
    ├── ecualizador.py             ← funciones del ecualizador (diseño, DF2T, mediciones)
    ├── simulacion.py              ← diseño y simulación con señales sintéticas → fig1–fig5
    ├── procesar_audio_real.py     ← aplica el ecualizador a audio real y valida → fig6–fig8
    ├── requirements.txt
    ├── Audio brenda TDS.ogg       ← grabación propia de voz (señal real 1)
    ├── audios_entrada/            ← los 3 registros reales de 10 s (44.1 kHz, 16 bits)
    ├── audios_salida/             ← bandas separadas y audios ecualizados
    ├── graficas/                  ← fig1 … fig8
    ├── resultados_simulacion.json ← números de la simulación
    ├── resultados_audio_real.json ← números de las dos mediciones
    └── docs/                      ← artículo y diapositivas finales en PDF
```

---

## 3. Cómo reproducir todo

### 3.1 Requisitos
- **Python 3.10 o superior** ([python.org/downloads](https://www.python.org/downloads/)). Al instalarlo en Windows, marca la casilla **"Add Python to PATH"**.
- Las librerías de `requirements.txt`: `numpy`, `scipy`, `matplotlib` y `soundfile`.

### 3.2 Pasos (Windows, PowerShell)

```powershell
# 1. Descargar el repositorio (o usar "Code → Download ZIP" en GitHub)
git clone https://github.com/brendasamayoa/TDS-ECUALIZADOR-3-BANDAS.git
cd TDS-ECUALIZADOR-3-BANDAS\Etapa_3_Final

# 2. Crear un entorno virtual e instalar las librerías
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt

# 3. Diseño y simulación (genera fig1–fig5 y resultados_simulacion.json)
.\.venv\Scripts\python simulacion.py

# 4. Señales reales y validación (genera audios, fig6–fig8 y resultados_audio_real.json)
.\.venv\Scripts\python procesar_audio_real.py
```

En Linux o macOS los comandos son iguales, pero se usa `.venv/bin/python` en lugar de `.\.venv\Scripts\python`.

### 3.3 Qué produce cada script

| Script | Tiempo aprox. | Salidas |
| :--- | :--- | :--- |
| `simulacion.py` | < 1 min | `graficas/fig1`–`fig5`, `resultados_simulacion.json` |
| `procesar_audio_real.py` | 1–3 min (el filtro propio en Python puro es lento a propósito) | `audios_entrada/*.wav`, `audios_salida/*.wav`, `graficas/fig6`–`fig8`, `resultados_audio_real.json` |

### 3.4 Sobre la canción de referencia
Los registros 2 y 3 se recortaron de la pista *"Cocoteo Radio FM"* (segundos 40–50 y 60–70). Por derechos de autor **la canción completa no se incluye en el repositorio**. Solo se incluyen los recortes de 10 s ya convertidos, en `audios_entrada/`. Para regenerar esos recortes desde cero, coloca el archivo MP3 dentro de `Etapa_3_Final/` con el nombre que espera `procesar_audio_real.py` (variable `ARCHIVO_MP3`).

---

## 4. Señales reales utilizadas

| Registro | Origen | Segmento | Energía dominante | SNR de cuantificación (16 bits) |
| :--- | :--- | :--- | :--- | :--- |
| Audio 1 – Voz | Grabación propia (`Audio brenda TDS.ogg`) | 0–10 s | **90.5 % en medios** | 81.78 dB |
| Audio 2 – Bajo / instrumental | *Cocoteo Radio FM* | 60–70 s | **67.0 % en graves** | 90.74 dB |
| Audio 3 – Percusión | *Cocoteo Radio FM* | 40–50 s | 63.0 % medios, 10.8 % agudos | 88.23 dB |

Los originales venían a 48 kHz. El script los convierte a mono, los remuestrea a 44.1 kHz con `resample_poly` y los cuantifica a 16 bits.

---

## 5. Resultados y validación

### 5.1 Diseño (simulación)

| Criterio | Meta | Resultado | ¿Cumple? |
| :--- | :--- | :--- | :---: |
| Error en fc de graves (−3 dB) | < 5 % | 249.96 Hz → **0.016 %** | ✅ |
| Error en fc de agudos (−3 dB) | < 5 % | 3999.81 Hz → **0.005 %** | ✅ |
| Atenuación una década fuera de banda | ≥ 30 dB | **40.19 dB** (graves) y **40.47 dB** (agudos) | ✅ |
| Estabilidad (todos los polos dentro del círculo unitario) | \|p\| < 1 | máx. \|p\| = **0.97513** (graves) | ✅ |

### 5.2 Las dos mediciones frente a una referencia (señales reales)

| Medición | Qué se compara | Referencia | Error máximo | Meta | ¿Cumple? |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **1. Ganancia por banda** | Ganancia medida con el espectro de Welch (ventana Hann, N = 8192) a la entrada y a la salida | Teoría: \|H(e^jω)\| del filtro | **0.0252 dB** (voz, en 250 Hz) | < 1 dB | ✅ |
| **2. Implementación propia** | Salida de nuestra ecuación DF2T (`filtrar_biquad_propio`), muestra por muestra | Librería: `scipy.signal.sosfilt` | **0.0** en 441 000 muestras × 3 audios × 5 configuraciones de ganancia | < 10⁻⁶ | ✅ |

Los valores de cada audio, banda y configuración están en [`resultados_audio_real.json`](Etapa_3_Final/resultados_audio_real.json). La gráfica es `graficas/fig8_validacion_mediciones_1_y_2.png`.

### 5.3 IIR biquad frente a FIR (nivel esperado / bonus)

| Criterio (3 bandas) | IIR biquad (nuestro) | FIR con ventana Hann, N = 501 |
| :--- | :--- | :--- |
| Multiplicaciones por muestra | **15** | 1 503 |
| Retardo | máx. 1.09 ms (fase no lineal) | 5.67 ms constante (fase lineal) |
| Tiempo para 10 s de audio | **7.3 ms** | 69.3 ms (≈ 9.5 veces más lento) |

### 5.4 Gráficas

| | |
| :---: | :---: |
| ![Respuesta en frecuencia](Etapa_3_Final/graficas/fig1_respuesta_frecuencia.png) | ![Polos y ceros](Etapa_3_Final/graficas/fig2_polos_y_ceros.png) |
| Fig. 1 – Respuesta en frecuencia | Fig. 2 – Polos y ceros |
| ![Espectro audio real](Etapa_3_Final/graficas/fig7_espectro_audio_real_ecualizado.png) | ![Validación](Etapa_3_Final/graficas/fig8_validacion_mediciones_1_y_2.png) |
| Fig. 7 – Espectro de la voz real ecualizada | Fig. 8 – Mediciones 1 y 2 |

---

## 6. Conclusiones, limitaciones y mejoras

- **Conclusión 1:** tres biquads de 2.º orden bastan para un ecualizador de 3 bandas que cumple las especificaciones. El error de corte es menor al 0.02 % y la atenuación es mayor a 40 dB una década fuera de banda.
- **Conclusión 2:** la implementación propia en DF2T reproduce exactamente a SciPy, y la ganancia medida sobre audio real coincide con la teoría con un error de 0.025 dB o menos.
- **Conclusión 3:** frente a un FIR equivalente, el IIR biquad usa unas 100 veces menos multiplicaciones y tiene menos retardo, aunque su fase no es lineal.
- **Limitaciones:** el procesamiento es por archivo, no en tiempo real. Las bandas y frecuencias de cruce son fijas, y la banda media es de solo 2.º orden (≈ 20 dB de atenuación a 25 Hz).
- **Mejoras:** procesar por bloques en tiempo real (micrófono o tarjeta de sonido), agregar una interfaz con *sliders* para las ganancias, usar filtros de mayor orden o de tipo Linkwitz-Riley para cruces más planos, y llevarlo a un ESP32.

---

## 7. Referencias principales

1. A. V. Oppenheim y R. W. Schafer, *Discrete-Time Signal Processing*, 3.ª ed. Pearson, 2010.
2. P. Virtanen *et al.*, "SciPy 1.0: Fundamental algorithms for scientific computing in Python," *Nature Methods*, vol. 17, pp. 261–272, 2020.
3. C. R. Harris *et al.*, "Array programming with NumPy," *Nature*, vol. 585, pp. 357–362, 2020.
4. R. Bristow-Johnson, "Audio EQ Cookbook," W3C, 2021. https://www.w3.org/TR/audio-eq-cookbook/
5. U. Zölzer, *DAFX: Digital Audio Effects*, 2.ª ed. Wiley, 2011.

La bibliografía completa está en el artículo.
