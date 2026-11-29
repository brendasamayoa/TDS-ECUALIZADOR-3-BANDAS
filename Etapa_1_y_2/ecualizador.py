"""
PROYECTO FINAL - TRATAMIENTO DIGITAL DE SEÑALES (TDS115)
Proyecto 1: Ecualizador de 3 Bandas (Filtros Biquad)
Universidad de El Salvador

Este script contiene todas las funciones del ecualizador digital de 3 bandas:
1. Diseño de los 3 filtros Biquad IIR (Graves, Medios y Agudos) y equivalentes FIR.
2. Implementación propia de la ecuación en diferencias (Forma Directa II Transpuesta).
3. Ecualizador en paralelo con ganancias ajustables (-12 dB a +12 dB).
4. Funciones para las Mediciones 1 (Ganancia medida vs Teórica) y 2 (Error vs SciPy).
"""

import numpy as np
import scipy.signal as sig


def disenar_filtros_biquad(fs=44100.0):
    """
    Diseña los 3 filtros Biquad (secciones de 2.º orden, SOS) según las
    especificaciones de la propuesta:
      - Graves (Pasa-bajos): Butterworth 2.º orden, fc = 250 Hz
      - Medios (Pasa-banda): Biquad 2.º orden (N=1 pasabanda), [250 Hz, 4000 Hz] (f0 = 1 kHz, Q ≈ 0.27)
      - Agudos (Pasa-altos): Butterworth 2.º orden, fc = 4000 Hz
    Retorna un diccionario con las matrices SOS (1x6) de cada banda.
    """
    sos_graves = sig.butter(2, 250.0, btype='low', fs=fs, output='sos')
    sos_medios = sig.butter(1, [250.0, 4000.0], btype='bandpass', fs=fs, output='sos')
    sos_agudos = sig.butter(2, 4000.0, btype='high', fs=fs, output='sos')

    return {
        'graves': sos_graves,
        'medios': sos_medios,
        'agudos': sos_agudos
    }


def disenar_filtros_fir(fs=44100.0, numtaps=501):
    """
    Diseña los 3 filtros FIR equivalentes con ventana de Hann (Nivel Esperado)
    para comparar orden, retardo de grupo y costo computacional contra los IIR Biquad.
    Un filtro FIR con numtaps=501 (orden M=500) tiene fase lineal y retardo constante
    de M/2 = 250 muestras (~5.67 ms a 44.1 kHz).
    """
    b_graves = sig.firwin(numtaps, 250.0, pass_zero='lowpass', window='hann', fs=fs)
    b_medios = sig.firwin(numtaps, [250.0, 4000.0], pass_zero='bandpass', window='hann', fs=fs)
    b_agudos = sig.firwin(numtaps, 4000.0, pass_zero='highpass', window='hann', fs=fs)

    return {
        'graves': b_graves,
        'medios': b_medios,
        'agudos': b_agudos
    }


def filtrar_biquad_propio(x, sos):
    """
    Implementación propia de un filtro Biquad (Sección de 2.º Orden) usando
    la estructura en Forma Directa II Transpuesta (DF2T).

    Ecuaciones en diferencias paso a paso para cada muestra n:
        y[n]  = b0 * x[n] + w1[n-1]
        w1[n] = b1 * x[n] - a1 * y[n] + w2[n-1]
        w2[n] = b2 * x[n] - a2 * y[n]

    Cada muestra requiere solo 5 multiplicaciones y 4 sumas por biquad.
    """
    x_arr = np.asarray(x, dtype=np.float64)
    y = x_arr.copy()

    # Recorremos cada sección de segundo orden (en nuestro caso es 1 sola fila por filtro)
    for seccion in sos:
        b0, b1, b2, a0, a1, a2 = seccion
        # Normalizar por a0 en caso de que no sea 1.0
        b0, b1, b2 = b0 / a0, b1 / a0, b2 / a0
        a1, a2 = a1 / a0, a2 / a0

        N = len(y)
        salida = np.zeros(N, dtype=np.float64)
        w1 = 0.0
        w2 = 0.0

        for n in range(N):
            xn = y[n]
            yn = b0 * xn + w1
            w1 = b1 * xn - a1 * yn + w2
            w2 = b2 * xn - a2 * yn
            salida[n] = yn

        y = salida

    return y


def db_a_lineal(db):
    """Convierte una ganancia en decibelios (dB) a escala lineal: g = 10^(dB/20)."""
    return 10.0 ** (db / 20.0)


def ecualizar_3_bandas(x, filtros_sos, g_graves_db=0.0, g_medios_db=0.0, g_agudos_db=0.0,
                       usar_propio=True, invertir_medios=False):
    """
    Procesa la señal de audio 'x' pasándola por las 3 bandas en paralelo,
    aplicando las ganancias en dB (-12 a +12 dB) y sumando el resultado.

    Parámetros:
      - x: señal de entrada (1D numpy array)
      - filtros_sos: diccionario con los 3 filtros ('graves', 'medios', 'agudos')
      - g_graves_db, g_medios_db, g_agudos_db: ganancias en dB para cada banda
      - usar_propio: si True usa nuestra ecuación en diferencias; si False usa scipy.signal.sosfilt
      - invertir_medios: si True invierte la polaridad de la banda media (-1) para compensar
        la cancelación de fase en los cruces de 250 Hz y 4 kHz.

    Retorna:
      - y_total: señal ecualizada sumada
      - bandas: diccionario con las señales individuales filtradas (sin ganancia aplicada)
    """
    func_filtro = filtrar_biquad_propio if usar_propio else lambda s, sos: sig.sosfilt(sos, s)

    y_graves = func_filtro(x, filtros_sos['graves'])
    y_medios = func_filtro(x, filtros_sos['medios'])
    y_agudos = func_filtro(x, filtros_sos['agudos'])

    gL = db_a_lineal(g_graves_db)
    gM = db_a_lineal(g_medios_db) * (-1.0 if invertir_medios else 1.0)
    gH = db_a_lineal(g_agudos_db)

    y_total = (gL * y_graves) + (gM * y_medios) + (gH * y_agudos)

    bandas = {
        'graves': y_graves,
        'medios': y_medios,
        'agudos': y_agudos
    }
    return y_total, bandas


def medicion_1_ganancia_por_banda(x_in, y_out, sos_banda, fs, f_eval):
    """
    MEDICIÓN 1: Compara la ganancia empírica medida en una frecuencia central o sobre
    la banda completa (usando PSD de Welch) frente a la ganancia teórica |H(e^jw)|.
    """
    f, Pxx_in = sig.welch(x_in, fs=fs, window='hann', nperseg=8192)
    _, Pxx_out = sig.welch(y_out, fs=fs, window='hann', nperseg=8192)

    idx = np.argmin(np.abs(f - f_eval))
    f_real = f[idx]

    # Ganancia medida en dB a partir de la densidad espectral de potencia (10*log10(Pout/Pin))
    ganancia_medida_db = 10.0 * np.log10((Pxx_out[idx] + 1e-20) / (Pxx_in[idx] + 1e-20))

    # Ganancia teórica en esa misma frecuencia exacta
    _, h_teo = sig.sosfreqz(sos_banda, worN=[f_real], fs=fs)
    ganancia_teorica_db = 20.0 * np.log10(np.abs(h_teo[0]) + 1e-20)

    error_db = abs(ganancia_medida_db - ganancia_teorica_db)
    return {
        'frecuencia_hz': float(f_real),
        'ganancia_teorica_db': float(ganancia_teorica_db),
        'ganancia_medida_db': float(ganancia_medida_db),
        'error_abs_db': float(error_db)
    }


def medicion_2_comparar_con_scipy(x_in, filtros_sos, g_graves_db=0.0, g_medios_db=0.0, g_agudos_db=0.0):
    """
    MEDICIÓN 2: Compara la salida punto a punto de nuestra implementación propia (DF2T)
    contra la función de referencia de librería (scipy.signal.sosfilt) sobre el mismo audio.
    """
    y_propia, _ = ecualizar_3_bandas(
        x_in, filtros_sos, g_graves_db, g_medios_db, g_agudos_db, usar_propio=True
    )
    y_scipy, _ = ecualizar_3_bandas(
        x_in, filtros_sos, g_graves_db, g_medios_db, g_agudos_db, usar_propio=False
    )

    diferencia = np.abs(y_propia - y_scipy)
    error_max = float(np.max(diferencia))
    error_rms = float(np.sqrt(np.mean(diferencia ** 2)))
    error_max_db = float(20.0 * np.log10(error_max + 1e-30))

    return {
        'error_max': error_max,
        'error_rms': error_rms,
        'error_max_db': error_max_db
    }
