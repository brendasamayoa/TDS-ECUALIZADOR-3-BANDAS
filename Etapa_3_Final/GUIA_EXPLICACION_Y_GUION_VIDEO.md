# Guía Fácil de Explicación y Guion del Video / Defensa (10 Minutos)

Esta guía está escrita **sin tecnicismos innecesarios**, pensada para que cualquiera de los 3 integrantes (**Brenda, Victor o Mario**) pueda explicar todo el proyecto con total naturalidad, como si se lo contara a alguien que nunca ha llevado la materia, pero respondiendo con exactitud todas las preguntas del docente.

---

## 1. El Proyecto Explicado "Como para un Niño" (En 4 Ideas Simples)

1. **¿Qué es nuestro proyecto?**
   Es un **ecualizador de 3 bandas**. Imagina que una canción o una grabación de voz es como una sopa donde vienen mezclados tres ingredientes:
   - **Los Graves (20 a 250 Hz):** son los sonidos "gordos" que retumban en el pecho (el bombo y el bajo).
   - **Los Medios (250 a 4,000 Hz):** es donde vive la **voz humana** (como la grabación real de Brenda, donde el **90.5 %** de la energía está aquí) y la melodía principal.
   - **Los Agudos (4,000 a 20,000 Hz):** son los sonidos "finos y brillantes" (los platillos *ts-ts-ts* y el sonido de la letra "s").
   Nuestro programa en Python usa tres "coladores matemáticos" (**filtros Biquad**) para separar el audio en esos tres ingredientes, subirle o bajarle el volumen a cada uno por separado (desde **-12 dB hasta +12 dB**), y volverlos a juntar.

2. **¿Por qué usamos $f_s = 44,100\text{ Hz}$ y $16\text{ bits}$? (Tema Unidad 1)**
   - **Nyquist ($f_s$):** El oído humano escucha hasta $20,000\text{ Hz}$. La regla de Nyquist dice que para capturar un sonido sin que se distorsione (*aliasing*), debemos tomar fotos del sonido a **más del doble** de la frecuencia máxima ($2 \times 20,000 = 40,000\text{ Hz}$). Por eso usamos **$44,100\text{ Hz}$** (calidad CD). Como tanto la grabación de voz (`Audio brenda TDS.ogg`) como la canción libre (*Cocoteo Radio FM*) venían originalmente a $48,000\text{ Hz}$, el programa las pasa a mono y las convierte a $44,100\text{ Hz}$.
   - **16 bits:** Es la cantidad de escalones ($65,536$ niveles) para medir la altura de la onda. Eso nos da una calidad muy limpia con una relación señal a ruido (**SNR**) medida entre **$81.8\text{ dB}$ y $90.7\text{ dB}$** en nuestros audios reales.

3. **¿Qué es un filtro Biquad y por qué es mejor que un FIR aquí? (Temas Unidades 2 y 3)**
   - **Biquad** significa "dos ecuaciones cuadráticas" (orden 2: tiene 2 ceros arriba y 2 polos abajo). Para calcular cada puntito de audio nuevo, solo usa **5 multiplicaciones** y recuerda los **2 pasos anteriores** (`w1` y `w2`, usando la estructura llamada **Forma Directa II Transpuesta**).
   - **¿Por qué es estable?** Porque sus polos están **dentro del círculo de radio 1** ($|p| < 1$). El polo más cercano al borde es el de graves ($|p| = 0.9751$), y por eso calculamos en 64 bits para que no pierda precisión.
   - **Comparación con FIR:** Si quisiéramos hacer el mismo corte de graves en $250\text{ Hz}$ con un filtro FIR (con ventana de Hann), necesitaríamos **501 multiplicaciones por banda** ($1,503$ en total) en vez de $15$. Es decir, **nuestro Biquad hace el trabajo con 100 veces menos multiplicaciones** y 5 veces menos retardo.

4. **¿Cómo sabemos que nuestro código funciona de verdad? (Las 2 Mediciones)**
   - **Medición 1 (Realidad vs. Teoría):** Medimos el espectro (con FFT/Welch y ventana Hann) de la voz real de Brenda y de los fragmentos musicales antes y después de pasar por cada filtro, y lo comparamos contra la curva matemática ideal. El error máximo fue de apenas **$0.0252\text{ dB}$** (la meta era que fuera menor a $1\text{ dB}$).
   - **Medición 2 (Nuestro código vs. Librería SciPy):** Comparamos los $441,000$ puntos de audio calculados con nuestra propia fórmula paso a paso (`filtrar_biquad_propio`) contra la función oficial de Python (`scipy.signal.sosfilt`). La diferencia fue **$0.0$** (exactamente iguales, cumpliendo que el error sea menor a $10^{-6}$).

---

## 2. Guion Cronometrado para el Video y Presentación Final (10 Diapositivas, 10 Minutos)

Se divide equitativamente entre los 3 integrantes (~3 minutos y 20 segundos cada uno). Usen el archivo `PRESENTACION_FASE_3_FINAL_10MIN.pptx`.

### Parte 1: Integrante 1 (Diapositivas 1 a 4 | Minuto 0:00 a 3:00)

- **Diapositiva 1 – Portada (0:00–0:10):**
  > "Buen día, somos Brenda Menéndez, Victor Larín y Mario Valladares. Presentamos el Proyecto 1 de Tratamiento Digital de Señales: el diseño e implementación en Python de un Ecualizador Digital de 3 Bandas con filtros Biquad."

- **Diapositiva 2 – Problema, aplicación y objetivos (0:10–1:00):**
  > "En El Salvador es muy común grabar clases, reuniones o música con el celular o usar equipos de sonido sencillos donde la voz se escucha opaca, faltan graves o sobra ruido agudo. Un ecualizador de 3 bandas soluciona esto separando el sonido en graves, medios y agudos para ajustar su volumen entre -12 y +12 decibelios. Nuestros tres objetivos específicos fueron: primero, diseñar los 3 filtros Biquad con menos de 5 % de error en la frecuencia de corte y más de 30 dB de atenuación; segundo, procesar 3 audios reales de 10 segundos —incluyendo nuestra propia grabación de voz 'Audio brenda TDS' y dos fragmentos de la pista libre 'Cocoteo Radio FM'— validando con dos mediciones; y tercero, implementar ganancias ajustables y comparar nuestro filtro IIR Biquad contra un filtro FIR con ventana."

- **Diapositiva 3 – El fenómeno o la señal y cómo se modela (1:00–2:00):**
  > "El oído humano escucha de 20 Hz a 20 kHz. Modelamos cualquier señal de audio $x[n]$ como la suma de tres bandas con cruces en 250 Hz y 4 kHz: en los Graves (20 a 250 Hz) viven el bombo y el bajo; en los Medios (250 Hz a 4 kHz, con centro geométrico en 1 kHz) vive la voz humana —de hecho, en nuestra grabación real de voz el 90.5 % de la energía está aquí—; y en los Agudos (4 a 20 kHz) viven los platillos y la sibilancia. Por el teorema de Nyquist de la Unidad 1, como la frecuencia máxima es 20 kHz, muestreamos a $f_s = 44.1\text{ kHz}$ (que es mayor al doble, 40 kHz) y cuantificamos a 16 bits PCM, logrando un SNR real medido entre 81.8 y 90.7 dB."

- **Diapositiva 4 – Teoría de DSP que se usa (2:00–3:00):**
  > "De las Unidades 2 y 3 usamos filtros IIR Biquad de segundo orden. Su función de transferencia $H(z)$ tiene 2 ceros y 2 polos. Como vemos en la gráfica de polos y ceros, todos los polos tienen módulo menor que 1, dentro del círculo unitario, por lo que el sistema es totalmente estable. Para programarlo sin errores de redondeo cuando los polos de graves se acercan a $z=1$ ($|p|=0.9751$), usamos la ecuación en diferencias en Forma Directa II Transpuesta, que solo necesita 2 variables de memoria y 5 multiplicaciones por muestra."

---

### Parte 2: Integrante 2 (Diapositivas 5 a 7 | Minuto 3:00 a 6:30)

- **Diapositiva 5 – Estado del arte y método elegido (3:00–4:00):**
  > "En el estado del arte comparamos dos métodos reales de la industria: los filtros IIR Biquad (usados en Spotify y Web Audio API) frente a los filtros FIR con ventana de Hann (usados en el ecualizador de Audacity). Para cortar graves a 250 Hz, el filtro FIR necesita orden 500 (501 coeficientes), lo que cuesta 1,503 multiplicaciones por muestra en las tres bandas y mete un retardo de 5.67 milisegundos. En cambio, nuestro banco IIR Biquad de orden 2 solo cuesta 15 multiplicaciones por muestra —es decir, 100 veces menos operaciones— y su retardo máximo es de apenas 1.09 milisegundos."

- **Diapositiva 6 – Diseño y simulación en Python (4:00–5:00):**
  > "En la simulación en Python verificamos el Objetivo 1: las frecuencias de corte medidas a -3 dB fueron 249.96 Hz y 3999.81 Hz, lo que representa un error de solo 0.016 % y 0.005 %, muy por debajo del 5 % exigido. Además, la atenuación una década fuera de la banda supera los 40 dB en los filtros pasa-bajos y pasa-altos. Un detalle clave es que al sumar las 3 bandas en paralelo invertimos el signo de la banda media para alinear la fase en los cruces y evitar que se cancelen las frecuencias en 250 Hz y 4 kHz."

- **Diapositiva 7 – Implementación: el código y las señales reales (5:00–6:30):**
  > "Organizamos el código en tres scripts limpios: `ecualizador.py` con nuestra ecuación en diferencias propia, `simulacion.py` y `procesar_audio_real.py`. Procesamos tres registros reales de 10 segundos remuestreados de 48 kHz a 44.1 kHz en mono y 16 bits: Audio 1 es la grabación propia de voz `Audio brenda TDS.ogg` (90.5 % de energía en medios); Audio 2 es un fragmento de bajo e instrumentos graves de 'Cocoteo Radio FM' (67.0 % en graves); y Audio 3 es un fragmento con percusión y hi-hats de la misma pista (10.8 % en agudos)."

---

### Parte 3: Integrante 3 (Diapositivas 8 a 10 | Minuto 6:30 a 10:00)

- **Diapositiva 8 – Demostración del código con la voz real y la canción (6:30–8:00):**
  > *(Aquí pueden mostrar en pantalla cómo corre `python procesar_audio_real.py` o reproducir unos segundos de `audio1_voz_brenda` original vs. con realce de medios o graves en `audios_salida/`).*
  > "Al ejecutar nuestro código sobre la voz real de Brenda y analizar el espectro con el método de Welch y ventana de Hann de 8,192 muestras, vemos en la gráfica cómo la curva verde (+12 dB en medios) realza limpiamente la voz entre 250 Hz y 4 kHz, la curva azul (+12 dB en graves) refuerza el cuerpo por debajo de 250 Hz, y la curva roja (+12 dB en agudos) destaca la sibilancia por encima de 4 kHz, normalizando la salida al 90 % para evitar saturación."

- **Diapositiva 9 – Resultados: las dos mediciones frente a la referencia (8:00–9:30):**
  > "Para validar el sistema hicimos las dos mediciones obligatorias sobre los tres audios reales:
  > En la **Medición 1**, comparamos la ganancia real medida en el espectro contra la curva teórica $|H(e^{j\omega})|$. Como se observa en la gráfica izquierda, los puntos medidos en la voz real caen exactamente sobre la curva teórica en toda la banda activa, con un error máximo global de apenas 0.0252 dB, casi 40 veces menor que el límite de 1 dB.
  > En la **Medición 2**, comparamos la salida muestra por muestra de nuestra ecuación en diferencias propia contra `scipy.signal.sosfilt`. El error máximo absoluto en los 441,000 puntos de cada audio fue de 0.0 (en precisión de 64 bits), cumpliendo de sobra el criterio de ser menor a $10^{-6}$."

- **Diapositiva 10 – Conclusiones, limitaciones y mejoras (9:30–10:00):**
  > "En conclusión, cumplimos los tres objetivos del proyecto: diseñamos un ecualizador Biquad estable con error de corte menor a 0.02 %, demostramos que requiere 100 veces menos multiplicaciones que un filtro FIR equivalente, y validamos su exactitud sobre voz grabada y música real con errores máximos de 0.0252 dB en espectro y 0.0 frente a SciPy. Como limitación, el procesamiento actual es por archivos WAV con 3 bandas fijas, y como mejora futura puede conectarse por bloques en vivo a la tarjeta de sonido. ¡Muchas gracias!"

---

## 3. Preguntas Típicas de la Defensa Individual (y Respuestas Cortas)

- **¿Por qué eligieron $f_s = 44.1\text{ kHz}$?**
  Porque la frecuencia máxima que oye el ser humano es $20\text{ kHz}$, y el teorema de Nyquist exige que $f_s > 2 \cdot f_{\max} = 40\text{ kHz}$. Con $44.1\text{ kHz}$ cumplimos Nyquist y dejamos margen para evitar *aliasing*.
- **¿Por qué el filtro de graves es el más delicado numéricamente?**
  Porque su frecuencia de corte ($250\text{ Hz}$) es muy pequeña comparada con $44,100\text{ Hz}$, lo que empuja sus polos muy cerca del borde del círculo unitario ($|p| = 0.97513$, cerca de $z=1$). Si redondeáramos los coeficientes a pocos bits, el polo podría moverse o volverse inestable; por eso usamos estructura Biquad (SOS) en punto flotante de 64 bits.
- **¿Cuántas multiplicaciones hace su filtro por cada muestra de audio?**
  Cada filtro Biquad tiene 5 coeficientes ($b_0, b_1, b_2, a_1, a_2$), así que hace **5 multiplicaciones por muestra**. Como son 3 bandas, son **15 multiplicaciones por muestra** en total (más las 3 ganancias al sumar).
- **¿Por qué usaron ventana de Hann en el método de Welch (FFT) para la Medición 1?**
  Porque al cortar el audio en bloques de $N = 8192$ muestras, si no aplicamos ventana (ventana rectangular), los bordes del bloque crean saltos bruscos que ensucian el espectro (*fuga espectral*). La ventana de Hann suaviza los bordes a cero y permite medir la ganancia de cada banda con $0.025\text{ dB}$ de precisión.
