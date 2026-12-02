"""Passo 3 — Como saber que o modelo corrigido + Euler implícito está certo?

Sem solução "do gabarito", a referência é validada por caminhos independentes:
  3a. outro método numérico (método das linhas + BDF, malha 2,5× mais fina);
  3b. solução analítica por série de autofunções (verificacao/);
  3c. balanço global de energia (a energia perdida = calor do ar − evaporação);
  3d. casos-limite com resposta conhecida:
        ṁ = 0 → nada acontece (T = T∞ sempre);
        h = 0 → sem reposição do ar, T cai em linha reta: dT/dt = −ṁ h_fg / C;
        janela longa → tende ao equilíbrio ΔT_eq = ṁ h_fg/(hA);
  3e. convergência em malha e em Δt (Passo 2).
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp, trapezoid

import comum
from comum import (T_INF, T_F, C_L, H_FG, M_DOT, A_EXT, H_EXT, props, montar_sistema,
                   euler_implicito, salvar)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verificacao"))
import verificacao_independente as vi          # série de autofunções


def bdf(mat, t_eval, N=101):
    _, cap, K, b = montar_sistema(mat, N)
    f = lambda t, T: (b - K @ T) / cap
    s = solve_ivp(f, (0, t_eval[-1]), np.full(N, T_INF), method="BDF", t_eval=t_eval,
                  jac=lambda t, T: -K / cap[:, None], rtol=1e-8, atol=1e-10)
    return s.y


if __name__ == "__main__":
    print("Passo 3 — validação da referência (modelo corrigido + Euler implícito)")
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), constrained_layout=True)

    for mat in ("aco", "composito"):
        p = props(mat)
        t, x, T = euler_implicito(mat)
        Tb = bdf(mat, t)
        Ts, _ = vi.serie_autofuncoes(vi.MAT[mat], t[::12], n_termos=40)
        e_bdf = np.abs(T[0] - Tb[0]).max()
        e_ser = np.abs(T[0, ::12] - Ts[:, 0]).max()

        # balanço de energia: ΔE (parede + líquido) = ∫ h A (T∞ − T_s) dt − ṁ h_fg t
        _, cap, _, _ = montar_sistema(mat)
        E = A_EXT * (cap[:, None] * (T - T_INF)).sum(axis=0)
        Q_ar = trapezoid(H_EXT * A_EXT * (T_INF - T[-1]), t)
        Q_ev = M_DOT / 3600 * H_FG * t[-1]
        print(f"  {p['nome']:12s} implícito × BDF(101 nós): {e_bdf:.1e} K | × série: {e_ser:.1e} K | "
              f"balanço: ΔE = {E[-1]:.0f} J, Q_ar − Q_evap = {Q_ar - Q_ev:.0f} J "
              f"(diferença {abs(E[-1] - (Q_ar - Q_ev)) / abs(E[-1]):.1e}, do trapézio)")
        th = t / 3600
        ax[0].plot(th, T[0], color=comum.CORES[mat], lw=2.4, label=f"{p['nome']}: Euler implícito")
        ax[0].plot(th, Tb[0], color="k", lw=1, ls="--")
        ax[0].plot(th[::12], Ts[:, 0], "o", ms=3, mfc="none", color="k")
    ax[0].plot([], [], "k--", lw=1, label="método das linhas + BDF")
    ax[0].plot([], [], "ko", ms=3, mfc="none", label="série de autofunções")
    ax[0].set_title("3a/3b: três métodos independentes coincidem")
    ax[0].set_xlabel("Tempo [h]")
    ax[0].set_ylabel("T do GLP [°C]")
    ax[0].legend(fontsize=8)

    # 3d: casos-limite (aço)
    p = props("aco")
    t, _, T0 = euler_implicito("aco", m_dot=0.0)
    _, _, Th0 = euler_implicito("aco", h=1e-12)
    C = C_L + p["C_w"]
    reta = T_INF - M_DOT / 3600 * H_FG / C * t
    print(f"  limite ṁ = 0: max|T − T∞| = {np.abs(T0 - T_INF).max():.1e} K")
    print(f"  limite h = 0: max|T_GLP − reta| = {np.abs(Th0[0] - reta).max():.1e} K "
          f"(inclinação {-M_DOT/3600*H_FG/C*3600:.2f} K/h)")
    th = t / 3600
    ax[1].plot(th, T0[0], color="#009E73", lw=2, label="ṁ = 0: nada acontece")
    ax[1].plot(th, Th0[0], color="#D55E00", lw=2.4, label="h = 0: sem reposição do ar")
    ax[1].plot(th, reta, "k:", lw=1.4, label="reta  −ṁ h_fg / C")
    _, _, Tn = euler_implicito("aco")
    ax[1].plot(th, Tn[0], color="#0072B2", lw=2, label="caso-base")
    ax[1].set_title("3d: casos-limite com resposta conhecida (aço)")
    ax[1].set_xlabel("Tempo [h]")
    ax[1].set_ylabel("T do GLP [°C]")
    ax[1].legend(fontsize=8)

    # equilíbrio em janela longa
    comum.T_F = 40 * 3600.0
    tl, _, Tl = euler_implicito("aco", dt=20.0)
    comum.T_F = T_F
    print(f"  janela de 40 h: T∞ − T_GLP = {T_INF - Tl[0, -1]:.4f} K; ΔT_eq = {p['dT_eq']:.4f} K")
    ax[2].plot(tl / 3600, T_INF - Tl[0], color="#0072B2", lw=2, label="Euler implícito (40 h)")
    ax[2].axhline(p["dT_eq"], color="k", ls="--", lw=1, label=f"ΔT_eq = ṁh_fg/(hA) = {p['dT_eq']:.2f} K")
    ax[2].axvline(p["tau"] / 3600, color="0.5", ls=":", lw=1)
    ax[2].text(p["tau"] / 3600 + 0.4, 0.4, "τ", fontsize=10)
    ax[2].set_title("3d: o equilíbrio previsto é atingido")
    ax[2].set_xlabel("Tempo [h]")
    ax[2].set_ylabel("T∞ − T_GLP [K]")
    ax[2].legend(fontsize=8)
    for a in ax:
        a.grid(alpha=0.3)
    salvar(fig, "p3_validacao.png")
