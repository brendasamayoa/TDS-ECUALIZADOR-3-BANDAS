"""
SIMULACIÓN Y DISEÑO DEL ECUALIZADOR DE 3 BANDAS (FASE 2 y FASE 3)
Genera todas las gráficas de simulación teórica, verificación de criterios de diseño
(-3 dB en corte, >30 dB una década fuera), diagrama de polos y ceros, suma en paralelo,
comparación IIR vs FIR y efecto de la cuantización de coeficientes.
"""

import os
import json
import numpy as np
import scipy.signal as sig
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

FS = 44100.0
os.makedirs('graficas', exist_ok=True)
os.makedirs('audios_prueba', exist_ok=True)


def verificar_especificaciones(filtros):
    """Verifica numéricamente el Objetivo Específico 1."""
    w = np.logspace(np.log10(10), np.log10(22000), 20000)
    _, h_lp = sig.sosfreqz(filtros['graves'], worN=w, fs=FS)
    _, h_bp = sig.sosfreqz(filtros['medios'], worN=w, fs=FS)
    _, h_hp = sig.sosfreqz(filtros['agudos'], worN=w, fs=FS)

    db_lp = 20 * np.log10(np.abs(h_lp) + 1e-15)
    db_bp = 20 * np.log10(np.abs(h_bp) + 1e-15)
    db_hp = 20 * np.log10(np.abs(h_hp) + 1e-15)

    # Frecuencia exacta de -3.0103 dB
    fc_lp_med = float(w[np.argmin(np.abs(db_lp - (-3.0103)))])
    # Para pasabanda, corte inferior (<1000 Hz) y superior (>1000 Hz)
    mask_low = w < 1000
    mask_high = w > 1000
    fc1_bp_med = float(w[mask_low][np.argmin(np.abs(db_bp[mask_low] - (-3.0103)))])
    fc2_bp_med = float(w[mask_high][np.argmin(np.abs(db_bp[mask_high] - (-3.0103)))])
    f0_bp_med = float(w[np.argmax(db_bp)])
    fc_hp_med = float(w[np.argmin(np.abs(db_hp - (-3.0103)))])

    # Atenuación 1 década fuera de banda:
    # LP (fc=250 Hz -> 1 década arriba = 2500 Hz)
    at_lp_2500 = float(-db_lp[np.argmin(np.abs(w - 2500.0))])
    # HP (fc=4000 Hz -> 1 década abajo = 400 Hz)
    at_hp_400 = float(-db_hp[np.argmin(np.abs(w - 400.0))])
    # BP (f1=250 Hz -> 1 década abajo = 25 Hz; f2=4000 Hz -> en 20 kHz)
    at_bp_25 = float(-db_bp[np.argmin(np.abs(w - 25.0))])
    at_bp_20k = float(-db_bp[np.argmin(np.abs(w - 20000.0))])

    # Polos y ceros
    z_lp, p_lp, _ = sig.sos2zpk(filtros['graves'])
    z_bp, p_bp, _ = sig.sos2zpk(filtros['medios'])
    z_hp, p_hp, _ = sig.sos2zpk(filtros['agudos'])

    resumen = {
        'graves_lp': {
            'sos': filtros['graves'][0].tolist(),
            'fc_diseno_hz': 250.0,
            'fc_medida_hz': round(fc_lp_med, 2),
            'error_fc_pct': round(abs(fc_lp_med - 250.0) / 250.0 * 100, 3),
            'atenuacion_1_decada_db_en_2500hz': round(at_lp_2500, 2),
            'polos_modulo': round(float(np.abs(p_lp[0])), 5),
            'polos': [f"{p.real:.4f}{p.imag:+.4f}j" for p in p_lp]
        },
        'medios_bp': {
            'sos': filtros['medios'][0].tolist(),
            'f1_diseno_hz': 250.0,
            'f2_diseno_hz': 4000.0,
            'f0_diseno_hz': 1000.0,
            'f1_medida_hz': round(fc1_bp_med, 2),
            'f2_medida_hz': round(fc2_bp_med, 2),
            'f0_medida_hz': round(f0_bp_med, 2),
            'error_f1_pct': round(abs(fc1_bp_med - 250.0) / 250.0 * 100, 3),
            'error_f2_pct': round(abs(fc2_bp_med - 4000.0) / 4000.0 * 100, 3),
            'atenuacion_25hz_db': round(at_bp_25, 2),
            'atenuacion_20khz_db': round(at_bp_20k, 2),
            'polos_modulo': [round(float(np.abs(p)), 5) for p in p_bp],
            'polos': [f"{p.real:.4f}{p.imag:+.4f}j" for p in p_bp]
        },
        'agudos_hp': {
            'sos': filtros['agudos'][0].tolist(),
            'fc_diseno_hz': 4000.0,
            'fc_medida_hz': round(fc_hp_med, 2),
            'error_fc_pct': round(abs(fc_hp_med - 4000.0) / 4000.0 * 100, 3),
            'atenuacion_1_decada_db_en_400hz': round(at_hp_400, 2),
            'polos_modulo': round(float(np.abs(p_hp[0])), 5),
            'polos': [f"{p.real:.4f}{p.imag:+.4f}j" for p in p_hp]
        }
    }
    return resumen, (w, h_lp, h_bp, h_hp)


def graficar_respuesta_frecuencia(w, h_lp, h_bp, h_hp):
    """Figura 1: Magnitud y Fase de los 3 filtros Biquad + Suma en paralelo."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 6.2), sharex=True)

    db_lp = 20 * np.log10(np.abs(h_lp) + 1e-15)
    db_bp = 20 * np.log10(np.abs(h_bp) + 1e-15)
    db_hp = 20 * np.log10(np.abs(h_hp) + 1e-15)
    db_sum_directa = 20 * np.log10(np.abs(h_lp + h_bp + h_hp) + 1e-15)
    db_sum_inv = 20 * np.log10(np.abs(h_lp - h_bp + h_hp) + 1e-15)

    ax1.semilogx(w, db_lp, label='Graves: Pasa-bajos ($f_c = 250$ Hz)', color='#1f77b4', lw=2)
    ax1.semilogx(w, db_bp, label='Medios: Pasa-banda ($250$ Hz – $4$ kHz, $f_0 = 1$ kHz)', color='#2ca02c', lw=2)
    ax1.semilogx(w, db_hp, label='Agudos: Pasa-altos ($f_c = 4$ kHz)', color='#d62728', lw=2)
    ax1.semilogx(w, db_sum_directa, '--', label='Suma en paralelo directa ($0$ dB)', color='#7f7f7f', lw=1.4)
    ax1.semilogx(w, db_sum_inv, ':', label='Suma con fase de medios invertida ($0$ dB)', color='#000000', lw=1.6)

    ax1.axhline(-3.01, color='gray', linestyle=':', lw=1, label='Corte $-3$ dB')
    ax1.axvline(250, color='gray', linestyle='--', lw=0.8)
    ax1.axvline(4000, color='gray', linestyle='--', lw=0.8)
    ax1.set_xlim(20, 20000)
    ax1.set_ylim(-50, 6)
    ax1.set_ylabel('Magnitud (dB)')
    ax1.set_title('Respuesta en Frecuencia de los 3 Filtros Biquad IIR ($f_s = 44.1$ kHz)')
    ax1.grid(True, which='both', linestyle='--', alpha=0.5)
    ax1.legend(loc='lower left', fontsize=8.5, ncol=2)

    ax2.semilogx(w, np.angle(h_lp, deg=True), color='#1f77b4', lw=1.8, label='Fase Graves')
    ax2.semilogx(w, np.angle(h_bp, deg=True), color='#2ca02c', lw=1.8, label='Fase Medios')
    ax2.semilogx(w, np.angle(h_hp, deg=True), color='#d62728', lw=1.8, label='Fase Agudos')
    ax2.axvline(250, color='gray', linestyle='--', lw=0.8)
    ax2.axvline(4000, color='gray', linestyle='--', lw=0.8)
    ax2.set_xlim(20, 20000)
    ax2.set_ylim(-190, 190)
    ax2.set_xlabel('Frecuencia (Hz)')
    ax2.set_ylabel('Fase (grados)')
    ax2.grid(True, which='both', linestyle='--', alpha=0.5)
    ax2.legend(loc='upper right', fontsize=8.5)

    plt.tight_layout()
    plt.savefig('graficas/fig1_respuesta_frecuencia.png')
    plt.close()


def graficar_polos_ceros(filtros):
    """Figura 2: Diagrama de polos y ceros en el plano Z de los 3 filtros Biquad."""
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6))
    nombres = [
        ('Graves: Pasa-bajos (250 Hz)', filtros['graves'], '#1f77b4'),
        ('Medios: Pasa-banda (250-4k Hz)', filtros['medios'], '#2ca02c'),
        ('Agudos: Pasa-altos (4 kHz)', filtros['agudos'], '#d62728')
    ]
    theta = np.linspace(0, 2 * np.pi, 400)

    for ax, (titulo, sos, color) in zip(axes, nombres):
        z, p, _ = sig.sos2zpk(sos)
        ax.plot(np.cos(theta), np.sin(theta), 'k--', lw=1, alpha=0.6, label='Círculo unitario')
        ax.axhline(0, color='gray', lw=0.7)
        ax.axvline(0, color='gray', lw=0.7)
        ax.plot(np.real(z), np.imag(z), 'o', markersize=8, markerfacecolor='none',
                markeredgecolor=color, markeredgewidth=2, label='Ceros ($z$)')
        ax.plot(np.real(p), np.imag(p), 'x', markersize=9, color=color,
                markeredgewidth=2, label=f'Polos ($|p|_{{max}}={np.max(np.abs(p)):.3f}$)')
        ax.set_title(titulo, fontsize=9.5)
        ax.set_xlabel('Parte Real')
        ax.set_ylabel('Parte Imaginaria')
        ax.set_xlim(-1.25, 1.25)
        ax.set_ylim(-1.25, 1.25)
        ax.set_aspect('equal')
        ax.grid(True, linestyle=':', alpha=0.6)
        ax.legend(loc='lower left', fontsize=8)

    plt.suptitle('Diagrama de Polos y Ceros en el Plano $z$ (Estabilidad: $|p| < 1$)', fontsize=11, y=1.02)
    plt.tight_layout()
    plt.savefig('graficas/fig2_polos_y_ceros.png', bbox_inches='tight')
    plt.close()


def graficar_ganancias_ajustables(filtros):
    """Figura 3: Curvas de respuesta del ecualizador variando ganancias de -12 a +12 dB."""
    w = np.logspace(np.log10(20), np.log10(20000), 4000)
    _, h_lp = sig.sosfreqz(filtros['graves'], worN=w, fs=FS)
    _, h_bp = sig.sosfreqz(filtros['medios'], worN=w, fs=FS)
    _, h_hp = sig.sosfreqz(filtros['agudos'], worN=w, fs=FS)

    perfiles = [
        ('Realce de Graves (+12 dB Graves, 0 Medios, 0 Agudos)', 12, 0, 0, '#1f77b4'),
        ('Realce de Voz / Medios (-6 dB Graves, +10 dB Medios, -6 dB Agudos)', -6, 10, -6, '#2ca02c'),
        ('Realce de Agudos (0 Graves, 0 Medios, +12 dB Agudos)', 0, 0, 12, '#d62728'),
        ('Perfil en "V" (+9 dB Graves, -9 dB Medios, +9 dB Agudos)', 9, -9, 9, '#9467bd'),
        ('Atenuación Total (-12 dB en las 3 bandas)', -12, -12, -12, '#8c564b')
    ]

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for nombre, gL_db, gM_db, gH_db, col in perfiles:
        gL = 10 ** (gL_db / 20.0)
        gM = 10 ** (gM_db / 20.0)
        gH = 10 ** (gH_db / 20.0)
        # Usamos polaridad invertida en medios para curva suave en cruces
        h_tot = gL * h_lp - gM * h_bp + gH * h_hp
        db_tot = 20 * np.log10(np.abs(h_tot) + 1e-15)
        ax.semilogx(w, db_tot, label=nombre, color=col, lw=2)

    ax.axhline(0, color='black', linestyle=':', lw=1)
    ax.axvline(250, color='gray', linestyle='--', lw=0.8)
    ax.axvline(4000, color='gray', linestyle='--', lw=0.8)
    ax.set_xlim(20, 20000)
    ax.set_ylim(-18, 16)
    ax.set_xlabel('Frecuencia (Hz)')
    ax.set_ylabel('Ganancia Global $|H_{eq}(e^{j\\omega})|$ (dB)')
    ax.set_title('Curvas del Ecualizador de 3 Bandas con Ganancias Ajustables ($-12$ a $+12$ dB)')
    ax.grid(True, which='both', linestyle='--', alpha=0.5)
    ax.legend(loc='lower right', fontsize=8.5)
    plt.tight_layout()
    plt.savefig('graficas/fig3_curvas_ganancias_ajustables.png')
    plt.close()


def graficar_comparacion_iir_fir(filtros_iir):
    """Figura 4: Comparación IIR Biquad (Orden 2) vs FIR con ventana Hann (N=501, Orden 500)."""
    filtros_fir = disenar_filtros_fir(fs=FS, numtaps=501)
    w = np.logspace(np.log10(20), np.log10(20000), 4000)

    _, h_iir_lp = sig.sosfreqz(filtros_iir['graves'], worN=w, fs=FS)
    _, h_fir_lp = sig.freqz(filtros_fir['graves'], [1.0], worN=w, fs=FS)

    _, h_iir_bp = sig.sosfreqz(filtros_iir['medios'], worN=w, fs=FS)
    _, h_fir_bp = sig.freqz(filtros_fir['medios'], [1.0], worN=w, fs=FS)

    _, h_iir_hp = sig.sosfreqz(filtros_iir['agudos'], worN=w, fs=FS)
    _, h_fir_hp = sig.freqz(filtros_fir['agudos'], [1.0], worN=w, fs=FS)

    # Retardo de grupo del IIR (convertido a b, a para group_delay)
    b_lp, a_lp = sig.sos2tf(filtros_iir['graves'])
    w_gd, gd_iir_lp = sig.group_delay((b_lp, a_lp), w=w, fs=FS)
    gd_fir = np.full_like(w, (501 - 1) / 2.0)  # 250 muestras constantes

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 4.2))

    ax1.semilogx(w, 20 * np.log10(np.abs(h_iir_lp) + 1e-15), '-', color='#1f77b4', lw=2, label='IIR Biquad Graves (Orden 2)')
    ax1.semilogx(w, 20 * np.log10(np.abs(h_fir_lp) + 1e-15), '--', color='#1f77b4', lw=1.5, label='FIR Hann Graves ($M=500$)')
    ax1.semilogx(w, 20 * np.log10(np.abs(h_iir_bp) + 1e-15), '-', color='#2ca02c', lw=2, label='IIR Biquad Medios (Orden 2)')
    ax1.semilogx(w, 20 * np.log10(np.abs(h_fir_bp) + 1e-15), '--', color='#2ca02c', lw=1.5, label='FIR Hann Medios ($M=500$)')
    ax1.semilogx(w, 20 * np.log10(np.abs(h_iir_hp) + 1e-15), '-', color='#d62728', lw=2, label='IIR Biquad Agudos (Orden 2)')
    ax1.semilogx(w, 20 * np.log10(np.abs(h_fir_hp) + 1e-15), '--', color='#d62728', lw=1.5, label='FIR Hann Agudos ($M=500$)')
    ax1.set_xlim(20, 20000)
    ax1.set_ylim(-60, 5)
    ax1.set_xlabel('Frecuencia (Hz)')
    ax1.set_ylabel('Magnitud (dB)')
    ax1.set_title('Magnitud: IIR Biquad vs. FIR ($N=501$)')
    ax1.grid(True, which='both', linestyle='--', alpha=0.5)
    ax1.legend(loc='lower left', fontsize=7.5)

    ax2.semilogx(w_gd, gd_iir_lp, color='#1f77b4', lw=2, label='Retardo de grupo IIR Graves (no lineal, máx $\\approx 93$ muestras)')
    ax2.semilogx(w, gd_fir, '--', color='#ff7f0e', lw=2, label='Retardo de grupo FIR ($M/2 = 250$ muestras constantes)')
    ax2.set_xlim(20, 20000)
    ax2.set_ylim(0, 300)
    ax2.set_xlabel('Frecuencia (Hz)')
    ax2.set_ylabel('Retardo de grupo (muestras)')
    ax2.set_title('Retardo de Grupo: Fase no lineal (IIR) vs. Fase lineal (FIR)')
    ax2.grid(True, which='both', linestyle='--', alpha=0.5)
    ax2.legend(loc='upper right', fontsize=8)

    plt.tight_layout()
    plt.savefig('graficas/fig4_comparacion_iir_vs_fir.png')
    plt.close()

    return {
        'iir_orden_por_banda': 2,
        'iir_multiplicaciones_por_muestra_total': 15,
        'iir_retardo_max_graves_muestras': round(float(np.max(gd_iir_lp)), 1),
        'iir_retardo_max_graves_ms': round(float(np.max(gd_iir_lp) / FS * 1000.0), 2),
        'fir_numtaps': 501,
        'fir_orden': 500,
        'fir_multiplicaciones_por_muestra_total': 501 * 3,
        'fir_retardo_constante_muestras': 250.0,
        'fir_retardo_constante_ms': round(250.0 / FS * 1000.0, 2)
    }


def analizar_cuantizacion_coeficientes(filtros):
    """
    Evalúa el efecto de cuantificar los coeficientes del filtro de graves (fc = 250 Hz,
    cuyos polos tienen módulo 0.9751 muy cerca de z = 1) en float64, float32 y punto fijo Q15 (16 bits).
    """
    sos64 = filtros['graves'].copy()
    sos32 = sos64.astype(np.float32).astype(np.float64)
    # Cuantización a 16 bits con signo en punto fijo Q14 (rango [-2, 2), factor 2^14 = 16384)
    escala = 2 ** 14
    sos16 = np.round(sos64 * escala) / escala

    w = np.logspace(np.log10(20), np.log10(2000), 4000)
    _, h64 = sig.sosfreqz(sos64, worN=w, fs=FS)
    _, h32 = sig.sosfreqz(sos32, worN=w, fs=FS)
    _, h16 = sig.sosfreqz(sos16, worN=w, fs=FS)

    db64 = 20 * np.log10(np.abs(h64) + 1e-15)
    db32 = 20 * np.log10(np.abs(h32) + 1e-15)
    db16 = 20 * np.log10(np.abs(h16) + 1e-15)

    _, p64, _ = sig.sos2zpk(sos64)
    _, p32, _ = sig.sos2zpk(sos32)
    _, p16, _ = sig.sos2zpk(sos16)

    fc64 = float(w[np.argmin(np.abs(db64 - (-3.0103)))])
    fc32 = float(w[np.argmin(np.abs(db32 - (-3.0103)))])
    fc16 = float(w[np.argmin(np.abs(db16 - (-3.0103)))])

    return {
        'float64_fc_hz': round(fc64, 3),
        'float32_fc_hz': round(fc32, 3),
        'int16_q14_fc_hz': round(fc16, 3),
        'error_max_db_float32': round(float(np.max(np.abs(db64 - db32))), 6),
        'error_max_db_int16_q14': round(float(np.max(np.abs(db64 - db16))), 3),
        'modulo_polo_float64': round(float(np.abs(p64[0])), 6),
        'modulo_polo_int16_q14': round(float(np.abs(p16[0])), 6)
    }


def simular_senal_sintetica(filtros):
    """
    Simulación de Fase 2 con una señal sintética compuesta por 3 tonos puros:
      - 100 Hz (Graves)
      - 1000 Hz (Medios)
      - 8000 Hz (Agudos)
    """
    duracion = 1.0
    t = np.arange(0, int(duracion * FS)) / FS
    x_sint = (
        1.0 * np.sin(2 * np.pi * 100.0 * t) +
        1.0 * np.sin(2 * np.pi * 1000.0 * t) +
        1.0 * np.sin(2 * np.pi * 8000.0 * t)
    )

    _, bandas = ecualizar_3_bandas(x_sint, filtros, 0, 0, 0, usar_propio=True)

    fig, axes = plt.subplots(4, 1, figsize=(8.5, 6.5), sharex=True)
    # Mostrar una ventana de 20 ms después del transitorio (de 100 ms a 120 ms)
    mask = (t >= 0.100) & (t <= 0.120)
    t_ms = t[mask] * 1000.0

    axes[0].plot(t_ms, x_sint[mask], color='black', lw=1.2)
    axes[0].set_title('Señal Sintética de Entrada: Suma de $100$ Hz (Graves) + $1$ kHz (Medios) + $8$ kHz (Agudos)')
    axes[0].set_ylabel('Amplitud')
    axes[0].grid(True, linestyle='--', alpha=0.5)

    axes[1].plot(t_ms, bandas['graves'][mask], color='#1f77b4', lw=1.5)
    axes[1].set_title('Salida Banda Graves (Pasa-bajos $250$ Hz) $\\rightarrow$ Aísla el tono de $100$ Hz')
    axes[1].set_ylabel('Amplitud')
    axes[1].grid(True, linestyle='--', alpha=0.5)

    axes[2].plot(t_ms, bandas['medios'][mask], color='#2ca02c', lw=1.5)
    axes[2].set_title('Salida Banda Medios (Pasa-banda $250$ Hz–$4$ kHz) $\\rightarrow$ Aísla el tono de $1$ kHz')
    axes[2].set_ylabel('Amplitud')
    axes[2].grid(True, linestyle='--', alpha=0.5)

    axes[3].plot(t_ms, bandas['agudos'][mask], color='#d62728', lw=1.5)
    axes[3].set_title('Salida Banda Agudos (Pasa-altos $4$ kHz) $\\rightarrow$ Aísla el tono de $8$ kHz')
    axes[3].set_ylabel('Amplitud')
    axes[3].set_xlabel('Tiempo (ms)')
    axes[3].grid(True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.savefig('graficas/fig5_simulacion_tres_tonos.png')
    plt.close()


if __name__ == '__main__':
    print("Ejecutando diseño y simulación de filtros Biquad...")
    filtros = disenar_filtros_biquad(fs=FS)
    resumen_especs, (w, h_lp, h_bp, h_hp) = verificar_especificaciones(filtros)
    graficar_respuesta_frecuencia(w, h_lp, h_bp, h_hp)
    graficar_polos_ceros(filtros)
    graficar_ganancias_ajustables(filtros)
    comp_iir_fir = graficar_comparacion_iir_fir(filtros)
    cuantizacion = analizar_cuantizacion_coeficientes(filtros)
    simular_senal_sintetica(filtros)

    resultados_sim = {
        'especificaciones_filtros': resumen_especs,
        'comparacion_iir_vs_fir': comp_iir_fir,
        'cuantizacion_coeficientes': cuantizacion
    }
    with open('resultados_simulacion.json', 'w', encoding='utf-8') as f:
        json.dump(resultados_sim, f, indent=2, ensure_ascii=False)

    print("Simulación completada exitosamente. Resultados guardados en resultados_simulacion.json.")
