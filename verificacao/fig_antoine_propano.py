"""Fig. 11 do artigo: pressão de vapor do propano puro pela equação de Antoine.

Coeficientes do NIST Chemistry WebBook (ajuste aos dados de Helgeson e Sage, 1967),
válidos de 277,6 a 360,8 K. Marca a faixa de temperatura do GLP no ensaio de 6 h
(aço): a pressão cai de 9,53 bar (25 °C) para 8,81 bar.

Uso: ../.venv/bin/python fig_antoine_propano.py   (salva ../fig09_antoine_propano.png)
"""
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

A, B, C = 4.53678, 1149.36, 24.906          # propano, P [bar], T [K]


def p_sat(T_K):
    return 10 ** (A - B / (T_K + C))


def t_sat(P_bar):
    return B / (A - np.log10(P_bar)) - C


if __name__ == "__main__":
    Tc = np.linspace(5, 35, 121)
    P = p_sat(Tc + 273.15)
    T_ini, P_fim = 25.0, 8.81                # início do ensaio e pressão final (Seção IV-H)
    P_ini = p_sat(T_ini + 273.15)
    T_fim = t_sat(P_fim) - 273.15
    dPdT = P_ini * np.log(10) * B / (T_ini + 273.15 + C) ** 2
    print(f"P(25 °C) = {P_ini:.2f} bar; P = {P_fim} bar ↔ T = {T_fim:.2f} °C; dP/dT(25 °C) = {dPdT:.3f} bar/K")

    fig, ax = plt.subplots(figsize=(6.4, 4.2), constrained_layout=True)
    ax.axvspan(T_fim, T_ini, color="#F0E442", alpha=0.35, label="faixa do GLP no ensaio (6 h)")
    ax.plot(Tc, P, color="#0072B2", lw=2.5, label="propano (Antoine, NIST)")
    for T, Pp, txt, dx, dy in [(T_ini, P_ini, f"{P_ini:.2f} bar\n(início, 25 °C)", 2.0, -1.8),
                               (T_fim, P_fim, f"{P_fim:.2f} bar\n(fim, {T_fim:.1f} °C)", -7.5, 0.9)]:
        ax.plot(T, Pp, "o", color="k", ms=6, zorder=3)
        ax.annotate(txt.replace(".", ","), (T, Pp), (T + dx, Pp + dy), fontsize=9,
                    arrowprops=dict(arrowstyle="-", lw=0.8))
    ax.set_xlabel("Temperatura do líquido [°C]")
    ax.set_ylabel("Pressão de saturação [bar]")
    ax.set_title(f"Pressão de vapor do propano (dP/dT ≈ {dPdT:.2f} bar/K a 25 °C)".replace(".", ","))
    ax.grid(alpha=0.3)
    ax.legend(fontsize=9, loc="upper left")
    destino = Path(__file__).resolve().parent.parent / "fig09_antoine_propano.png"
    fig.savefig(destino, dpi=300)
    print(f"figura salva: {destino}")
