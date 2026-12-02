"""Passo 2 — Por que o Euler explícito da aula não serve para o aço.

2a. Ideia geométrica: o explícito usa a inclinação no INÍCIO do passo; o
    implícito usa a inclinação no FIM do passo (no ponto que ainda vai calcular).
2b. Fator de amplificação em dy/dt = −λy: o explícito multiplica o erro por
    (1 − λΔt) a cada passo e explode se λΔt > 2; o implícito multiplica por
    1/(1 + λΔt), sempre menor que 1.
2c. Rigidez: a parede de aço tem modos que decaem em ~10⁻⁴ s e o botijão em
    ~2 h. O explícito é limitado pelo modo MAIS RÁPIDO, mesmo sem interesse nele.
2d. Demonstração real no aço: Δt logo abaixo e logo acima do limite.
2e. Validação do implícito: convergência em Δt e em malha, e concordância
    com o explícito onde o explícito é viável (compósito, Passo 1).
"""
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from comum import (T_INF, T_F, props, montar_sistema, euler_explicito, euler_implicito,
                   dt_critico, salvar)


def figura_ideia():
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), constrained_layout=True)

    # (1) um passo, geometricamente
    lam, y0, dt = 1.0, 1.0, 1.0
    t = np.linspace(0, 1.6, 200)
    a = ax[0]
    a.plot(t, y0 * np.exp(-lam * t), "k", lw=2, label="solução exata  y = e^(−λt)")
    y_exp = y0 * (1 - lam * dt)
    y_imp = y0 / (1 + lam * dt)
    a.plot([0, dt], [y0, y_exp], color="#D55E00", lw=2, ls="--",
           label="explícito: inclinação no início (−λ·y₀)")
    a.plot([0, dt], [y0, y_imp], color="#0072B2", lw=2, ls="--",
           label="implícito: inclinação no fim (−λ·y₁)")
    a.plot(dt, y_exp, "o", color="#D55E00")
    a.plot(dt, y_imp, "o", color="#0072B2")
    tt = np.array([dt - 0.35, dt + 0.35])
    a.plot(tt, y_imp - lam * y_imp * (tt - dt), color="#0072B2", lw=1, alpha=0.6)
    a.annotate("y₁ = y₀ − Δt·λ·y₀", (dt, y_exp), (0.35, 0.12), color="#D55E00", fontsize=9,
               arrowprops=dict(arrowstyle="->", color="#D55E00"))
    a.annotate("y₁ = y₀ − Δt·λ·y₁\n⇒ y₁ = y₀/(1+λΔt)", (dt, y_imp), (1.05, 0.75), color="#0072B2",
               fontsize=9, arrowprops=dict(arrowstyle="->", color="#0072B2"))
    a.set_title("Um passo com λΔt = 1")
    a.set_xlabel("t")
    a.set_ylabel("y")
    a.legend(fontsize=7.5, loc="lower left")

    # (2) vários passos com λΔt grande
    a = ax[1]
    lam = 1.0
    t_ex = np.linspace(0, 12, 300)
    a.plot(t_ex, np.exp(-lam * t_ex), "k", lw=2, label="exata")
    for ldt, cor in [(1.5, "#E69F00"), (2.5, "#D55E00")]:
        n = int(12 / ldt)
        tn = np.arange(n + 1) * ldt
        a.plot(tn, (1 - ldt) ** np.arange(n + 1), "o--", color=cor, ms=4, label=f"explícito, λΔt = {ldt}")
    tn = np.arange(int(12 / 2.5) + 1) * 2.5
    a.plot(tn, (1 / (1 + 2.5)) ** np.arange(len(tn)), "s-", color="#0072B2", ms=4,
           label="implícito, λΔt = 2,5")
    a.set_ylim(-3, 3)
    a.axhline(0, color="0.6", lw=0.6)
    a.set_title("Muitos passos: o explícito oscila e explode")
    a.set_xlabel("t")
    a.legend(fontsize=7.5)

    # (3) fator de amplificação
    a = ax[2]
    z = np.linspace(0, 6, 300)
    a.plot(z, np.abs(1 - z), color="#D55E00", lw=2, label="explícito |1 − λΔt|")
    a.plot(z, 1 / (1 + z), color="#0072B2", lw=2, label="implícito 1/(1 + λΔt)")
    a.axhline(1, color="k", ls=":", lw=1)
    a.axvline(2, color="#D55E00", ls=":", lw=1)
    a.fill_between(z, 0, 4, where=z > 2, color="#D55E00", alpha=0.08)
    a.text(2.1, 3.3, "instável:\nλΔt > 2", color="#D55E00", fontsize=9)
    a.set_ylim(0, 4)
    a.set_title("Fator de amplificação por passo")
    a.set_xlabel("λΔt")
    a.legend(fontsize=8)
    for a in ax:
        a.grid(alpha=0.3)
    salvar(fig, "p2a_ideia_euler.png")


if __name__ == "__main__":
    print("Passo 2 — Euler explícito × implícito")
    figura_ideia()

    # ---------------- 2c: rigidez (autovalores de cap⁻¹K) ----------------
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), constrained_layout=True)
    for mat in ("aco", "composito"):
        p = props(mat)
        _, cap, K, _ = montar_sistema(mat)
        lam = np.sort(np.linalg.eigvals(K / cap[:, None]).real)
        escalas = 1 / lam
        ax[0].semilogy(np.arange(1, len(lam) + 1), escalas, "o", ms=3, label=p["nome"])
        dtc = dt_critico(mat)
        print(f"  {p['nome']:12s} modo mais lento: {escalas[0]/3600:.2f} h | mais rápido: {escalas[-1]:.2e} s"
              f" | razão de rigidez {lam[-1]/lam[0]:.1e}")
        print(f"  {'':12s} Δt crítico do explícito = {dtc:.2e} s → {T_F/dtc:.2e} passos para 6 h "
              f"(Fo crítico = {p['alpha']*dtc/(p['e']/40)**2:.2f})")
    ax[0].axhline(3600, color="0.5", ls=":", lw=1)
    ax[0].text(25, 5000, "1 hora", fontsize=8, color="0.4")
    ax[0].axhline(1, color="0.5", ls=":", lw=1)
    ax[0].text(25, 1.4, "1 segundo", fontsize=8, color="0.4")
    ax[0].set_xlabel("modo (autovalor) do sistema discreto")
    ax[0].set_ylabel("escala de tempo 1/λ [s]")
    ax[0].set_title("Rigidez: escalas de tempo de 10⁻⁴ s a 2 h")
    ax[0].legend(fontsize=8)

    # ---------------- 2d: explícito no aço, logo abaixo e acima do limite ----------------
    dtc = dt_critico("aco")
    for fator, cor in [(0.98, "#009E73"), (1.02, "#D55E00")]:
        t, x, T, exp = euler_explicito("aco", dt=fator * dtc, t_final=0.6, n_saida=601, limite=1e3)
        ok = ~np.isnan(T[0])
        ax[1].plot(t[ok], T[-1, ok] - T_INF, color=cor, lw=1.6,
                   label=f"Δt = {fator:.2f}·Δt_crítico" + (" (explodiu)" if exp else ""))
        print(f"  aço, explícito Δt = {fator:.2f}·Δt_crit: " + (f"explodiu no passo {exp}" if exp else "estável"))
    ax[1].set_ylim(-0.01, 0.01)
    ax[1].set_xlabel("Tempo [s]")
    ax[1].set_ylabel("T_superfície − T∞ [K]")
    ax[1].set_title("Aço, Euler explícito: 2% acima do limite já explode")
    ax[1].legend(fontsize=8)

    # ---------------- 2e: convergência do implícito em Δt ----------------
    t_ref, _, T_ref = euler_implicito("aco", dt=0.25)
    print("  convergência do implícito (aço), erro em T_GLP(6 h) vs Δt = 0,25 s:")
    dts = [0.5, 2, 10, 60, 300, 1200]
    erros = []
    for dt in dts:
        t0 = time.perf_counter()
        t_c, _, T = euler_implicito("aco", dt=dt)
        # compara nos instantes que o passo grosso realmente calculou
        erros.append(np.abs(T[0] - np.interp(t_c, t_ref, T_ref[0])).max())
        print(f"    Δt = {dt:6.1f} s → erro máx = {erros[-1]:.2e} K ({time.perf_counter()-t0:.2f} s de CPU)")
    ax[2].loglog(dts, erros, "o-", color="#0072B2", label="Euler implícito (aço)")
    ax[2].loglog(dts, erros[1] * np.array(dts) / dts[1], "k:", label="inclinação 1 (1ª ordem)")
    ax[2].axvline(2, color="0.5", ls="--", lw=1)
    ax[2].text(2.3, erros[0], "Δt usado\n(2 s)", fontsize=8)
    ax[2].set_xlabel("Δt [s]")
    ax[2].set_ylabel("erro máximo em T_GLP [K]")
    ax[2].set_title("Implícito: estável com qualquer Δt;\nerro cai linearmente com Δt")
    ax[2].legend(fontsize=8)
    for a in ax:
        a.grid(alpha=0.3, which="both")
    salvar(fig, "p2b_rigidez_e_estabilidade.png")

    # ---------------- convergência em malha ----------------
    print("  convergência em malha (aço e compósito, Δt = 2 s), T_GLP(6 h):")
    for mat in ("aco", "composito"):
        vals = []
        for N in (11, 21, 41, 81, 161):
            _, _, T = euler_implicito(mat, N=N)
            vals.append(T[0, -1])
        print(f"    {props(mat)['nome']:12s} " + "  ".join(f"N={N}: {v:.5f}" for N, v in zip((11, 21, 41, 81, 161), vals)))
