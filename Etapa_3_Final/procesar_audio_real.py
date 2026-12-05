"""
PROCESAMIENTO DE SEÑALES REALES Y VALIDACIÓN (FASE 3)
1. Toma la grabación real de voz propia "Audio brenda TDS.ogg" (48 kHz mono) y
   la canción de referencia "Cocoteo Radio FM (Grand Theft Auto VI) - Lyrical llenorey.mp3"
   (48 kHz estéreo), las normaliza a mono, las remuestrea a fs = 44.1 kHz,
   cuantificándolas a 16 bits PCM (WAV) y midiendo el SNR de cuantificación.
2. Extrae 3 fragmentos reales de 10 segundos cada uno con distinto carácter acústico
   (cumpliendo el Objetivo Específico 2):
     - Audio 1 (0s-10s de "Audio brenda TDS.ogg"): Grabación real de voz de Brenda
     - Audio 2 (60s-70s de "Cocoteo Radio FM"): Predominio Instrumental / Bajo profundo (Graves)
     - Audio 3 (40s-50s de "Cocoteo Radio FM"): Mezcla con alta presencia de percusión y agudos
3. Aplica el ecualizador de 3 bandas (implementación propia en Forma Directa II Transpuesta)
   para separar las bandas y generar versiones ecualizadas (+12 dB Graves, +12 dB Medios, +12 dB Agudos).
4. Ejecuta las dos mediciones de validación (Medición 1: Ganancia por banda medida vs. teórica;
   Medición 2: Salida de implementación propia vs. scipy.signal.sosfilt) y guarda tablas y gráficas.
"""

import os
import json
import time
import numpy as np
import scipy.signal as sig
import soundfile as sf
import matplotlib.pyplot as plt
from ecualizador import (
    disenar_filtros_biquad,
    disenar_filtros_fir,
    filtrar_biquad_propio,
    ecualizar_3_bandas,
    medicion_1_ganancia_por_banda,
    medicion_2_comparar_con_scipy
)

plt.rcParams.update({
    'font.size': 10,
    'axes.titlesize': 11,
    'axes.labelsize': 10,
    'figure.dpi': 150
})

FS_TARGET = 44100
ARCHIVO_VOZ_BRENDA = 'Audio brenda TDS.ogg'
ARCHIVO_MP3 = 'Cocoteo Radio FM (Grand Theft Auto VI) - Lyrical llenorey.mp3'

os.makedirs('audios_entrada', exist_ok=True)
os.makedirs('audios_salida', exist_ok=True)
os.makedirs('graficas', exist_ok=True)


def normalizar_16bits(x, pico_max=0.92):
    """Normaliza una señal para evitar saturación (clipping) y cuantifica a 16 bits PCM."""
    m = np.max(np.abs(x))
    if m > 0:
        x_norm = (x / m) * pico_max
    else:
        x_norm = x.copy()
    # Cuantificación a 16 bits con signo (-32768 a 32767)
    x_int16 = np.clip(np.round(x_norm * 32767.0), -32768, 32767).astype(np.int16)
    x_q = x_int16.astype(np.float64) / 32767.0
    # Medición del SNR de cuantificación real (Tema U1: Muestreo y cuantificación)
    ruido_q = x_norm - x_q
    p_senal = np.mean(x_norm ** 2)
    p_ruido = np.mean(ruido_q ** 2) + 1e-30
    snr_db = float(10.0 * np.log10(p_senal / p_ruido))
    return x_q, x_int16, snr_db


def calcular_energia_por_banda(x, fs):
    """Calcula el porcentaje de energía en Graves (20-250 Hz), Medios (250-4k Hz) y Agudos (4k-20k Hz)."""
    f, Pxx = sig.welch(x, fs=fs, window='hann', nperseg=8192)
    e_low = np.trapezoid(Pxx[(f >= 20) & (f < 250)], f[(f >= 20) & (f < 250)])
    e_mid = np.trapezoid(Pxx[(f >= 250) & (f < 4000)], f[(f >= 250) & (f < 4000)])
    e_high = np.trapezoid(Pxx[(f >= 4000) & (f <= 20000)], f[(f >= 4000) & (f <= 20000)])
    tot = e_low + e_mid + e_high + 1e-30
    return {
        'energia_graves_pct': round(float(100.0 * e_low / tot), 1),
        'energia_medios_pct': round(float(100.0 * e_mid / tot), 1),
        'energia_agudos_pct': round(float(100.0 * e_high / tot), 1)
    }


def _cargar_y_remuestrear(ruta_archivo):
    """Lee un archivo de audio, lo convierte a mono y lo remuestrea a FS_TARGET (44.1 kHz)."""
    datos, fs_orig = sf.read(ruta_archivo)
    mono_orig = np.mean(datos, axis=1) if datos.ndim > 1 else datos
    if int(fs_orig) == FS_TARGET:
        return mono_orig
    gcd = np.gcd(int(FS_TARGET), int(fs_orig))
    up = int(FS_TARGET) // gcd
    down = int(fs_orig) // gcd
    print(f"Remuestreando {ruta_archivo} de {fs_orig} Hz a {FS_TARGET} Hz (up={up}, down={down})...")
    return sig.resample_poly(mono_orig, up, down)


def preparar_audios_reales():
    """Prepara 3 registros reales de 10 s a 44.1 kHz / 16 bits (voz de Brenda + 2 de Cocoteo Radio FM)."""
    print(f"Cargando grabación real de voz: {ARCHIVO_VOZ_BRENDA} ...")
    voz_44k = _cargar_y_remuestrear(ARCHIVO_VOZ_BRENDA)

    print(f"Cargando canción libre de referencia: {ARCHIVO_MP3} ...")
    mp3_44k = _cargar_y_remuestrear(ARCHIVO_MP3)

    # Extraemos los 3 registros reales de 10 segundos (441,000 muestras cada uno)
    segmentos_def = [
        ('audio1_voz_brenda', voz_44k, 0, 10,
         'Grabación propia de voz (Audio brenda TDS.ogg, 0-10 s): Predominio vocal en Medios'),
        ('audio2_bajo_instrumental', mp3_44k, 60, 70,
         'Cocoteo Radio FM (60-70 s): Predominio de Bajo e Instrumentos Graves'),
        ('audio3_percusion_ambiente', mp3_44k, 40, 50,
         'Cocoteo Radio FM (40-50 s): Mezcla con Percusión y Agudos')
    ]

    registros = {}
    for nombre, senal_44k, t_ini, t_fin, desc in segmentos_def:
        idx_ini = int(t_ini * FS_TARGET)
        idx_fin = int(t_fin * FS_TARGET)
        seg = senal_44k[idx_ini:idx_fin]
        seg_q, seg_int16, snr_db = normalizar_16bits(seg, pico_max=0.90)
        ruta_wav = os.path.join('audios_entrada', f'{nombre}_44100Hz_16bit.wav')
        sf.write(ruta_wav, seg_int16, FS_TARGET, subtype='PCM_16')
        energias = calcular_energia_por_banda(seg_q, FS_TARGET)
        registros[nombre] = {
            'senal': seg_q,
            'descripcion': desc,
            'ruta_wav': ruta_wav,
            'snr_cuantificacion_16bits_db': round(snr_db, 2),
            'duracion_s': 10.0,
            'muestras': len(seg_q),
            **energias
        }
        print(f"  Guardado {ruta_wav} (SNR 16 bits = {snr_db:.2f} dB | "
              f"G={energias['energia_graves_pct']}% M={energias['energia_medios_pct']}% A={energias['energia_agudos_pct']}%)")

    return registros


def procesar_y_validar(registros, filtros_sos):
    """Aplica el ecualizador a los 3 audios reales, realiza las 2 mediciones y compara con FIR."""
    resultados_medicion_1 = []
    resultados_medicion_2 = []
    tiempos_ejecucion = {}

    # Frecuencias representativas para evaluar Medición 1 dentro de cada banda
    frecuencias_prueba = [
        ('Graves (Pasa-bajos 250 Hz)', 'graves', 80.0),
        ('Graves en Corte (250 Hz)', 'graves', 250.0),
        ('Medios (Pasa-banda 1 kHz)', 'medios', 1000.0),
        ('Agudos en Corte (4 kHz)', 'agudos', 4000.0),
        ('Agudos (Pasa-altos 4 kHz)', 'agudos', 10000.0)
    ]

    for nombre, info in registros.items():
        x = info['senal']

        # 1. Separar en las 3 bandas individuales y medir tiempo de nuestra implementación
        t0 = time.perf_counter()
        y_plana, bandas = ecualizar_3_bandas(x, filtros_sos, 0.0, 0.0, 0.0, usar_propio=True, invertir_medios=True)
        t_iir_propio = time.perf_counter() - t0

        # Guardar las 3 bandas separadas del primer audio para demostración auditiva
        for nom_banda, senal_banda in bandas.items():
            _, b_int16, _ = normalizar_16bits(senal_banda, pico_max=0.90)
            sf.write(os.path.join('audios_salida', f'{nombre}_solo_{nom_banda}.wav'),
                     b_int16, FS_TARGET, subtype='PCM_16')

        # 2. Generar perfiles de ecualización con ganancias ajustables (-12 a +12 dB)
        perfiles_eq = [
            ('realce_graves_+12dB', 12.0, -6.0, -6.0),
            ('realce_voz_medios_+12dB', -9.0, 12.0, -9.0),
            ('realce_agudos_+12dB', -6.0, -6.0, 12.0),
            ('perfil_V_+9dB', 9.0, -6.0, 9.0)
        ]
        for nom_perf, gL, gM, gH in perfiles_eq:
            y_eq, _ = ecualizar_3_bandas(x, filtros_sos, gL, gM, gH, usar_propio=True, invertir_medios=True)
            _, eq_int16, _ = normalizar_16bits(y_eq, pico_max=0.90)
            sf.write(os.path.join('audios_salida', f'{nombre}_{nom_perf}.wav'),
                     eq_int16, FS_TARGET, subtype='PCM_16')

        # 3. MEDICIÓN 1 sobre este audio real (Ganancia medida por Welch/FFT vs |H(e^jw)| teórica)
        for etiq, clave_banda, f_eval in frecuencias_prueba:
            m1 = medicion_1_ganancia_por_banda(
                x, bandas[clave_banda], filtros_sos[clave_banda], FS_TARGET, f_eval
            )
            m1['audio'] = nombre
            m1['banda_evaluada'] = etiq
            resultados_medicion_1.append(m1)

        # 4. MEDICIÓN 2 sobre este audio real (Implementación propia DF2T vs scipy.signal.sosfilt)
        for nom_perf, gL, gM, gH in [('ganancias_0dB', 0.0, 0.0, 0.0)] + perfiles_eq:
            m2 = medicion_2_comparar_con_scipy(x, filtros_sos, gL, gM, gH)
            m2['audio'] = nombre
            m2['configuracion'] = nom_perf
            resultados_medicion_2.append(m2)

        tiempos_ejecucion[nombre] = round(t_iir_propio, 4)

    # Comparación de tiempo de ejecución en audio real: IIR Biquad (SciPy) vs FIR 501 taps
    x_ref = registros['audio1_voz_brenda']['senal']
    filtros_fir = disenar_filtros_fir(fs=FS_TARGET, numtaps=501)

    t0 = time.perf_counter()
    for _ in range(10):
        _ = sig.sosfilt(filtros_sos['graves'], x_ref)
        _ = sig.sosfilt(filtros_sos['medios'], x_ref)
        _ = sig.sosfilt(filtros_sos['agudos'], x_ref)
    t_iir_scipy_ms = (time.perf_counter() - t0) / 10.0 * 1000.0

    t0 = time.perf_counter()
    for _ in range(10):
        _ = sig.lfilter(filtros_fir['graves'], [1.0], x_ref)
        _ = sig.lfilter(filtros_fir['medios'], [1.0], x_ref)
        _ = sig.lfilter(filtros_fir['agudos'], [1.0], x_ref)
    t_fir_scipy_ms = (time.perf_counter() - t0) / 10.0 * 1000.0

    return resultados_medicion_1, resultados_medicion_2, {
        'tiempo_iir_propio_python_puro_10s_audio_s': tiempos_ejecucion['audio1_voz_brenda'],
        'tiempo_iir_sosfilt_10s_audio_ms': round(t_iir_scipy_ms, 2),
        'tiempo_fir_lfilter_501taps_10s_audio_ms': round(t_fir_scipy_ms, 2),
        'factor_aceleracion_iir_vs_fir': round(t_fir_scipy_ms / t_iir_scipy_ms, 1)
    }


def graficar_resultados_audio_real(registros, filtros_sos):
    """
    Genera las gráficas de Fase 3 sobre la grabación real de voz ("Audio brenda TDS.ogg"):
      - Figura 6: Forma de onda y separación en las 3 bandas (Graves, Medios, Agudos)
      - Figura 7: Espectro de densidad de potencia (Welch/FFT con ventana Hann) antes y después de ecualizar
      - Figura 8: Gráfica de validación de la Medición 1 y Medición 2
    """
    x = registros['audio1_voz_brenda']['senal']
    _, bandas = ecualizar_3_bandas(x, filtros_sos, 0, 0, 0, usar_propio=True, invertir_medios=True)

    # Figura 6: Forma de onda en el tiempo de la voz real y sus 3 bandas (ventana de 150 ms más activa)
    t = np.arange(len(x)) / FS_TARGET
    n_win = int(0.15 * FS_TARGET)
    paso = int(0.05 * FS_TARGET)
    # Buscar la ventana de 150 ms con mayor energía RMS dentro del audio para evitar silencios
    rms_ventanas = [
        (i, float(np.sqrt(np.mean(x[i:i + n_win] ** 2))))
        for i in range(int(0.5 * FS_TARGET), len(x) - n_win, paso)
    ]
    idx_mejor = max(rms_ventanas, key=lambda item: item[1])[0]
    t_ini_zoom = idx_mejor / FS_TARGET
    t_fin_zoom = (idx_mejor + n_win) / FS_TARGET
    mask = (t >= t_ini_zoom) & (t <= t_fin_zoom)
    t_zoom = t[mask]

    fig, axes = plt.subplots(4, 1, figsize=(8.5, 6.8), sharex=True)
    axes[0].plot(t_zoom, x[mask], color='black', lw=1.0)
    axes[0].set_title(
        f'Señal Real de Voz: "Audio brenda TDS" ($f_s = 44.1$ kHz, 16 bits, ventana de $150$ ms: '
        f'${t_ini_zoom:.2f}$–${t_fin_zoom:.2f}$ s)'
    )
    axes[0].set_ylabel('Amplitud')
    axes[0].grid(True, linestyle='--', alpha=0.5)

    axes[1].plot(t_zoom, bandas['graves'][mask], color='#1f77b4', lw=1.3)
    axes[1].set_title('Banda de Graves ($20$–$250$ Hz): Frecuencia fundamental y cuerpo grave de la voz')
    axes[1].set_ylabel('Amplitud')
    axes[1].grid(True, linestyle='--', alpha=0.5)

    axes[2].plot(t_zoom, bandas['medios'][mask], color='#2ca02c', lw=1.1)
    axes[2].set_title('Banda de Medios ($250$ Hz–$4$ kHz): Formantes vocales principales (inteligibilidad)')
    axes[2].set_ylabel('Amplitud')
    axes[2].grid(True, linestyle='--', alpha=0.5)

    axes[3].plot(t_zoom, bandas['agudos'][mask], color='#d62728', lw=1.0)
    axes[3].set_title('Banda de Agudos ($4$–$20$ kHz): Sibilancia consonántica ("s", "f") y aire')
    axes[3].set_ylabel('Amplitud')
    axes[3].set_xlabel('Tiempo en el fragmento (s)')
    axes[3].grid(True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.savefig('graficas/fig6_ondas_audio_real_bandas.png')
    plt.close()

    # Figura 7: Espectro Welch (Ventana Hann, N=8192) de la voz de Brenda antes y después de ecualizar
    y_graves_boost, _ = ecualizar_3_bandas(x, filtros_sos, 12.0, -6.0, -6.0, usar_propio=True, invertir_medios=True)
    y_medios_boost, _ = ecualizar_3_bandas(x, filtros_sos, -9.0, 12.0, -9.0, usar_propio=True, invertir_medios=True)
    y_agudos_boost, _ = ecualizar_3_bandas(x, filtros_sos, -6.0, -6.0, 12.0, usar_propio=True, invertir_medios=True)

    f, P_orig = sig.welch(x, fs=FS_TARGET, window='hann', nperseg=8192)
    _, P_g = sig.welch(y_graves_boost, fs=FS_TARGET, window='hann', nperseg=8192)
    _, P_m = sig.welch(y_medios_boost, fs=FS_TARGET, window='hann', nperseg=8192)
    _, P_a = sig.welch(y_agudos_boost, fs=FS_TARGET, window='hann', nperseg=8192)

    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    ax.semilogx(f, 10 * np.log10(P_orig + 1e-20), color='black', lw=1.8, label='Voz Original ("Audio brenda TDS", sin ecualizar)')
    ax.semilogx(f, 10 * np.log10(P_g + 1e-20), color='#1f77b4', lw=1.4, alpha=0.9, label='Realce de Graves ($+12$ dB Graves, $-6$ dB resto)')
    ax.semilogx(f, 10 * np.log10(P_m + 1e-20), color='#2ca02c', lw=1.4, alpha=0.9, label='Realce de Voz/Medios ($+12$ dB Medios, $-9$ dB resto)')
    ax.semilogx(f, 10 * np.log10(P_a + 1e-20), color='#d62728', lw=1.4, alpha=0.9, label='Realce de Agudos ($+12$ dB Agudos, $-6$ dB resto)')

    ax.axvline(250, color='gray', linestyle='--', lw=0.9)
    ax.axvline(4000, color='gray', linestyle='--', lw=0.9)
    ax.set_xlim(20, 16000)
    ax.set_ylim(-115, -15)
    ax.set_xlabel('Frecuencia (Hz)')
    ax.set_ylabel('Densidad Espectral de Potencia (dB/Hz)')
    ax.set_title('Espectro de Voz Real "Audio brenda TDS" (Welch, Ventana Hann, $N = 8192$)')
    ax.grid(True, which='both', linestyle='--', alpha=0.5)
    ax.legend(loc='lower left', fontsize=8.5)
    plt.tight_layout()
    plt.savefig('graficas/fig7_espectro_audio_real_ecualizado.png')
    plt.close()

    # Figura 8: Validación Medición 1 (Ganancia medida en el audio real vs Curva teórica)
    # y Medición 2 (Diferencia punto a punto entre implementación propia y scipy.signal.sosfilt)
    _, P_b_lp = sig.welch(bandas['graves'], fs=FS_TARGET, window='hann', nperseg=8192)
    _, P_b_bp = sig.welch(bandas['medios'], fs=FS_TARGET, window='hann', nperseg=8192)
    _, P_b_hp = sig.welch(bandas['agudos'], fs=FS_TARGET, window='hann', nperseg=8192)

    g_emp_lp = 10 * np.log10((P_b_lp + 1e-20) / (P_orig + 1e-20))
    g_emp_bp = 10 * np.log10((P_b_bp + 1e-20) / (P_orig + 1e-20))
    g_emp_hp = 10 * np.log10((P_b_hp + 1e-20) / (P_orig + 1e-20))

    _, h_teo_lp = sig.sosfreqz(filtros_sos['graves'], worN=f, fs=FS_TARGET)
    _, h_teo_bp = sig.sosfreqz(filtros_sos['medios'], worN=f, fs=FS_TARGET)
    _, h_teo_hp = sig.sosfreqz(filtros_sos['agudos'], worN=f, fs=FS_TARGET)

    y_prop, _ = ecualizar_3_bandas(x, filtros_sos, 6.0, -3.0, 9.0, usar_propio=True, invertir_medios=True)
    y_sp, _ = ecualizar_3_bandas(x, filtros_sos, 6.0, -3.0, 9.0, usar_propio=False, invertir_medios=True)
    err_punto = np.abs(y_prop - y_sp)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.2))

    # Subplot 1: Medición 1 (hasta 11.5 kHz, banda con energía vocal activa del OGG)
    mask_f = (f >= 20) & (f <= 11500)
    ax1.semilogx(f[mask_f], 20 * np.log10(np.abs(h_teo_lp[mask_f]) + 1e-15), 'k-', lw=2, label='Teórica $|H(e^{j\\omega})|$')
    ax1.semilogx(f[mask_f], g_emp_lp[mask_f], 'o', color='#1f77b4', markersize=2.5, alpha=0.7, label='Medida Graves (Voz Brenda)')
    ax1.semilogx(f[mask_f], 20 * np.log10(np.abs(h_teo_bp[mask_f]) + 1e-15), 'k-', lw=2)
    ax1.semilogx(f[mask_f], g_emp_bp[mask_f], 'o', color='#2ca02c', markersize=2.5, alpha=0.7, label='Medida Medios (Voz Brenda)')
    ax1.semilogx(f[mask_f], 20 * np.log10(np.abs(h_teo_hp[mask_f]) + 1e-15), 'k-', lw=2)
    ax1.semilogx(f[mask_f], g_emp_hp[mask_f], 'o', color='#d62728', markersize=2.5, alpha=0.7, label='Medida Agudos (Voz Brenda)')
    ax1.set_xlim(20, 11500)
    ax1.set_ylim(-50, 5)
    ax1.set_xlabel('Frecuencia (Hz)')
    ax1.set_ylabel('Ganancia (dB)')
    ax1.set_title('Medición 1: Ganancia Medida en Voz Real vs. Teórica')
    ax1.grid(True, which='both', linestyle='--', alpha=0.5)
    ax1.legend(loc='lower left', fontsize=8)

    # Subplot 2: Medición 2
    t_sub = t[:44100]  # primer segundo
    ax2.semilogy(t_sub[::50], err_punto[:44100:50] + 1e-20, color='#9467bd', lw=1.0,
                 label='Error $|y_{propia}[n] - y_{scipy}[n]|$')
    ax2.axhline(1e-6, color='red', linestyle='--', lw=1.2, label='Umbral máximo permitido ($10^{-6}$)')
    ax2.set_xlabel('Tiempo (s)')
    ax2.set_ylabel('Error absoluto (escala log)')
    ax2.set_title('Medición 2: Ecuación Propia (DF2T) vs. scipy.signal.sosfilt')
    ax2.set_ylim(1e-19, 1e-4)
    ax2.grid(True, which='both', linestyle='--', alpha=0.5)
    ax2.legend(loc='upper right', fontsize=8)

    plt.tight_layout()
    plt.savefig('graficas/fig8_validacion_mediciones_1_y_2.png')
    plt.close()


if __name__ == '__main__':
    filtros_sos = disenar_filtros_biquad(fs=FS_TARGET)
    registros = preparar_audios_reales()
    m1, m2, tiempos = procesar_y_validar(registros, filtros_sos)
    graficar_resultados_audio_real(registros, filtros_sos)

    resumen_real = {
        'registros_reales': {
            k: {kk: vv for kk, vv in v.items() if kk != 'senal'}
            for k, v in registros.items()
        },
        'medicion_1_ganancia_por_banda': m1,
        'medicion_2_comparacion_scipy': m2,
        'tiempos_y_rendimiento': tiempos
    }
    with open('resultados_audio_real.json', 'w', encoding='utf-8') as f:
        json.dump(resumen_real, f, indent=2, ensure_ascii=False)

    print("Procesamiento de señales reales y validaciones finalizado con éxito.")
