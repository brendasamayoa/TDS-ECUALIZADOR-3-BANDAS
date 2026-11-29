# Proyecto Final TDS115 – Entrega de Etapas 1 y 2
**Proyecto 1: Ecualizador Digital de 3 Bandas (Filtros Biquad)**  
**Universidad de El Salvador – Tratamiento Digital de la Señal (TDS115) – Ciclo II 2026**  
**Docente:** Lic. José Antonio Fuentes Velásquez  

## Integrantes del Grupo
- **Menéndez Samayoa, Brenda Alexandra** (`MS22021`)
- **Larín León, Victor Mauricio** (`LL20020`)
- **Valladares Alfaro, Mario Vidal** (`VA21031`)

---

## 1. Contenido de esta Carpeta (Solo Etapa 1 y Etapa 2)

- **Fase 1 (Propuesta y Pitch):**
  - `FASE_1_PROPUESTA.docx` – Propuesta completa del proyecto (planteamiento, objetivos, alcance, especificaciones, temas de clase, implicaciones, recursos y cronograma).
  - `PRESENTACION_FASE_1_PITCH_3MIN.pptx` – Presentación de 3 diapositivas (pitch de 3 minutos).
- **Fase 2 (Teoría, Estado del Arte, Métodos y Simulación):**
  - `FASE_2_TEORIA_Y_METODOS.docx` – Artículo avanzado hasta Métodos (Introducción completa, Marco teórico con ejemplo numérico resuelto a mano, Estado del arte con 6 fuentes IEEE y tabla comparativa, Métodos y resultados de simulación).
  - `PRESENTACION_FASE_2_AVANCE_5MIN.pptx` – Presentación de avance de 6 diapositivas (5 minutos).
  - `ecualizador.py` – Implementación de los 3 filtros Biquad (Graves 250 Hz, Medios 1 kHz, Agudos 4 kHz), equivalentes FIR y ecuación en diferencias en Forma Directa II Transpuesta (DF2T).
  - `simulacion.py` – Script que diseña los filtros, verifica frecuencias de corte (`< 5 %` error) y atenuación (`≥ 30 dB`), compara IIR vs. FIR, evalúa cuantización y genera las 5 gráficas en `graficas/`.
  - `resultados_simulacion.json` – Métricas numéricas verificadas de la simulación.
  - `audios_prueba/` – Primera grabación real de voz propia (`Audio brenda TDS.ogg` y su versión convertida `audio1_voz_brenda_44100Hz_16bit.wav`) lista para la Fase 3.

---

## 2. Cómo Ejecutar la Simulación (Fase 2)

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python simulacion.py
```

Al ejecutar `simulacion.py`, se verifican todos los parámetros de diseño y se regeneran las 5 figuras en `graficas/`:
- `fig1_respuesta_frecuencia.png` (magnitud, fase y suma en paralelo)
- `fig2_polos_y_ceros.png` (diagrama de polos y ceros, $|p| < 1$)
- `fig3_curvas_ganancias_ajustables.png` (curvas entre $-12$ y $+12\text{ dB}$)
- `fig4_comparacion_iir_vs_fir.png` (IIR orden 2 vs. FIR orden 500)
- `fig5_simulacion_tres_tonos.png` (separación temporal de $100\text{ Hz} + 1\text{ kHz} + 8\text{ kHz}$)

*(Nota: El procesamiento completo de los 3 audios reales, las 2 mediciones de validación, Resultados, Discusión y el video de 10 minutos corresponden a la Fase 3, disponible en la carpeta completa).*
