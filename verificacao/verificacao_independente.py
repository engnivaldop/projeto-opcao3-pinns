"""Verificação independente da solução de referência e das propriedades do GLP.

Confere a referência de diferenças finitas implícitas do notebook por três caminhos:
  1. método das linhas com integrador BDF (scipy.solve_ivp), malha de 201 nós;
  2. solução analítica por série de autofunções (autovalor na condição de contorno);
  3. capacitância global (com h e com U = 1/(1/h + e/k)).
Também confere o balanço de energia, Antoine (propano e n-butano) contra CoolProp,
o calor latente pela equação de Clapeyron e a lei de Raoult.

Uso:  python verificacao_independente.py      (gera fig08 e fig09 na pasta do projeto)
Dependências: numpy, scipy, matplotlib; CoolProp é opcional (comparação de propriedades).
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import solve_banded
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq

T_INF, H, A = 25.0, 8.0, 0.72
C_L, H_FG, M_DOT, T_F = 13.0 * 2700.0, 335e3, 0.20, 6 * 3600.0
Q_FLUXO = M_DOT / 3600 * H_FG / A            # fluxo retirado pela evaporação [W/m²]
MAT = {"aco": dict(nome="Aço", k=45.0, rho=7800.0, cp=480.0, e=0.0025),
       "composito": dict(nome="Compósito", k=0.30, rho=1500.0, cp=1200.0, e=0.006)}


def capacidades(p, N):
    dx = p["e"] / (N - 1)
    cap = np.full(N, p["rho"] * p["cp"] * dx)
    cap[0] = p["rho"] * p["cp"] * dx / 2 + C_L / A
    cap[-1] = p["rho"] * p["cp"] * dx / 2
    return cap, p["k"] / dx


def df_implicito(p, N=41, dt=2.0):
    """Mesma referência do notebook (volumes finitos + Euler implícito)."""
    cap, G = capacidades(p, N)
    diag = cap / dt + 2 * G
    diag[0], diag[-1] = cap[0] / dt + G, cap[-1] / dt + G + H
    ab = np.zeros((3, N)); ab[1] = diag; ab[0, 1:] = -G; ab[2, :-1] = -G
    b = np.zeros(N); b[0] = -Q_FLUXO; b[-1] = H * T_INF
    T = np.full(N, T_INF); hist = [T.copy()]
    for _ in range(int(T_F / dt)):
        T = solve_banded((1, 1), ab, cap / dt * T + b); hist.append(T.copy())
    return np.arange(len(hist)) * dt, np.array(hist)


def linhas_bdf(p, t_eval, N=201):
    cap, G = capacidades(p, N)
    def f(t, T):
        fl = G * (T[1:] - T[:-1]); d = np.zeros(N)
        d[:-1] += fl; d[1:] -= fl; d[0] -= Q_FLUXO; d[-1] += H * (T_INF - T[-1])
        return d / cap
    s = solve_ivp(f, (0, T_F), np.full(N, T_INF), method="BDF", t_eval=t_eval, rtol=1e-10, atol=1e-12)
    return s.y.T, cap


def serie_autofuncoes(p, t, n_termos=300):
    """theta = theta_ss(xi) + sum a_n X_n(xi) exp(-beta_n^2 alpha t / e^2).
    X_n = cos(beta xi) - r beta sin(beta xi), r = C_l/(A rho c e) (capacidade do líquido / parede).
    Equação característica: -beta sin(beta) - r beta^2 cos(beta) + Bi (cos(beta) - r beta sin(beta)) = 0.
    Produto interno com peso: integral de X_m X_n em [0,1] + r X_m(0) X_n(0)."""
    k, rho, cp, e = p["k"], p["rho"], p["cp"], p["e"]
    alpha, Bi, r = k / (rho * cp), H * e / k, C_L / (A * rho * cp * e)
    th_ss = lambda xi: -Q_FLUXO / H - Q_FLUXO * e * (1 - xi) / k
    f = lambda b: -b * np.sin(b) - r * b * b * np.cos(b) + Bi * (np.cos(b) - r * b * np.sin(b))
    grade = np.concatenate([np.geomspace(1e-7, 1, 20000), np.linspace(1, (n_termos + 2) * np.pi, 200000)])
    fv, raizes = f(grade), []
    for i in range(len(grade) - 1):
        if fv[i] * fv[i + 1] < 0:
            raizes.append(brentq(f, grade[i], grade[i + 1], xtol=1e-15))
        if len(raizes) >= n_termos:
            break
    X = lambda b, xi: np.cos(b * xi) - r * b * np.sin(b * xi)
    t = np.atleast_1d(t); xs = np.array([0.0, 1.0])
    theta = np.tile(th_ss(xs), (len(t), 1))
    for b in raizes:
        num = quad(lambda xi: -th_ss(xi) * X(b, xi), 0, 1, limit=400)[0] + r * (-th_ss(0)) * X(b, 0)
        den = quad(lambda xi: X(b, xi) ** 2, 0, 1, limit=400)[0] + r * X(b, 0) ** 2
        theta += np.outer(np.exp(-b * b * alpha * t / e ** 2), num / den * X(b, xs))
    return T_INF + theta, raizes[0]


def capacitancia_global(p, t, U=H):
    C = C_L + p["rho"] * p["cp"] * p["e"] * A
    return T_INF - M_DOT / 3600 * H_FG / (U * A) * (1 - np.exp(-t * U * A / C))


def antoine(T_K, A_, B_, C_):
    return 10 ** (A_ - B_ / (T_K + C_))      # bar (NIST WebBook)


if __name__ == "__main__":
    t_h = np.linspace(0, T_F, 73)
    fig, axes = plt.subplots(1, 3, figsize=(17, 4.6), constrained_layout=True)
    print(f"{'':10s}{'método':28s}{'T_GLP(6 h)':>12s}{'T_sup(6 h)':>12s}")
    for c, (chave, p) in enumerate(MAT.items()):
        t_df, T_df = df_implicito(p)
        T_mol, cap = linhas_bdf(p, t_h)
        T_ser, b1 = serie_autofuncoes(p, t_h)
        U = 1 / (1 / H + p["e"] / p["k"])
        for nome, a, b in [("DF implícito (notebook)", T_df[-1, 0], T_df[-1, -1]),
                           ("linhas + BDF, 201 nós", T_mol[-1, 0], T_mol[-1, -1]),
                           ("série de autofunções", T_ser[-1, 0], T_ser[-1, 1])]:
            print(f"{p['nome']:10s}{nome:28s}{a:12.4f}{b:12.4f}")
        print(f"{p['nome']:10s}{'capacitância global (h)':28s}{capacitancia_global(p, T_F):12.4f}")
        print(f"{p['nome']:10s}{'capacitância global (U)':28s}{capacitancia_global(p, T_F, U):12.4f}")
        # balanço de energia (método das linhas)
        dE = A * np.sum(cap * (T_mol[-1] - T_INF))
        Q_ar = A * np.trapezoid(H * (T_INF - T_mol[:, -1]), t_h)
        print(f"{'':10s}balanço: ΔE = {dE:.0f} J; Q_ar − Q_evap = {Q_ar - M_DOT / 3600 * H_FG * T_F:.0f} J "
              f"(Q_ar por trapézios em 73 instantes)")
        ax = axes[c]; th = t_h / 3600
        ax.plot(t_df / 3600, T_df[:, 0], color="#0072B2", lw=3, label="DF implícito – GLP")
        ax.plot(t_df / 3600, T_df[:, -1], color="#D55E00", lw=3, label="DF implícito – superfície")
        ax.plot(th, T_ser[:, 0], "k--", lw=1.3, label="série de autofunções")
        ax.plot(th, T_ser[:, 1], "k--", lw=1.3)
        ax.plot(th[::4], T_mol[::4, 0], "o", mfc="none", color="0.3", ms=5, label="linhas + BDF")
        ax.plot(th, capacitancia_global(p, t_h), ":", color="#009E73", lw=2, label="capacitância global (h)")
        if chave == "composito":
            ax.plot(th, capacitancia_global(p, t_h, U), "-.", color="#CC79A7", lw=1.8,
                    label="capacitância global (U)")
        ax.set_title(f"{p['nome']} (Bi = {H * p['e'] / p['k']:.2g})")
        ax.set_xlabel("Tempo [h]"); ax.set_ylabel("T [°C]"); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    # erro entre métodos, aço e compósito
    ax = axes[2]
    for chave, cor in [("aco", "#0072B2"), ("composito", "#D55E00")]:
        p = MAT[chave]; t_df, T_df = df_implicito(p); T_ser, _ = serie_autofuncoes(p, t_h)
        idx = np.searchsorted(t_df, t_h)
        ax.semilogy(t_h / 3600, np.abs(T_df[idx, 0] - T_ser[:, 0]) + 1e-12, color=cor, lw=2,
                    label=f"{MAT[chave]['nome']}: |DF − série| no GLP")
        ax.semilogy(t_h / 3600, np.abs(capacitancia_global(p, t_h) - T_ser[:, 0]) + 1e-12, color=cor, ls=":",
                    lw=2, label=f"{MAT[chave]['nome']}: |cap. global − série|")
    ax.set_title("Diferença entre métodos"); ax.set_xlabel("Tempo [h]"); ax.set_ylabel("|ΔT| [K]")
    ax.set_ylim(1e-6, 1); ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8)
    plt.savefig("../fig08_verificacao_referencia.png", dpi=300)

    # ---------------- Antoine, Raoult e Clapeyron ----------------
    Tc = np.linspace(5, 35, 61); TK = Tc + 273.15
    P_prop = antoine(TK, 4.53678, 1149.36, 24.906)        # propano, 277,6–360,8 K
    P_but = antoine(TK, 4.35576, 1175.581, -2.071)        # n-butano, 272,66–425 K
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), constrained_layout=True)
    ax = axes[0]
    ax.plot(Tc, P_prop, color="#0072B2", lw=2.5, label="propano puro (Antoine)")
    ax.plot(Tc, P_but, color="#D55E00", lw=2.5, label="n-butano puro (Antoine)")
    for x, ls in [(0.7, "--"), (0.5, "-."), (0.3, ":")]:
        ax.plot(Tc, x * P_prop + (1 - x) * P_but, color="0.3", ls=ls, lw=1.8,
                label=f"mistura, x_propano = {x} (Raoult)")
    try:
        from CoolProp.CoolProp import PropsSI
        ax.plot(Tc[::6], [PropsSI("P", "T", T, "Q", 0, "Propane") / 1e5 for T in TK[::6]], "o", mfc="none",
                color="#0072B2", label="propano (CoolProp)")
        ax.plot(Tc[::6], [PropsSI("P", "T", T, "Q", 0, "n-Butane") / 1e5 for T in TK[::6]], "s", mfc="none",
                color="#D55E00", label="n-butano (CoolProp)")
        T = 298.15
        vv, vl = 1 / PropsSI("D", "T", T, "Q", 1, "Propane"), 1 / PropsSI("D", "T", T, "Q", 0, "Propane")
        dPdT = antoine(T, 4.53678, 1149.36, 24.906) * 1e5 * np.log(10) * 1149.36 / (T + 24.906) ** 2
        print(f"Clapeyron a 25 °C: h_fg = T (v_v − v_l) dP/dT = {T * (vv - vl) * dPdT / 1e3:.1f} kJ/kg (adotado: 335)")
    except ImportError:
        print("CoolProp não instalado: comparação de propriedades omitida.")
    ax.axvspan(21.9, 25, color="#F0E442", alpha=0.35, label="faixa do ensaio (6 h)")
    ax.set_xlabel("T do líquido [°C]"); ax.set_ylabel("P [bar]"); ax.set_title("Pressão de vapor: Antoine e Raoult")
    ax.grid(alpha=0.3); ax.legend(fontsize=7)
    ax = axes[1]
    for x, cor in [(0.7, "#0072B2"), (0.5, "#009E73"), (0.3, "#D55E00")]:
        Pt = x * P_prop + (1 - x) * P_but
        ax.plot(Tc, x * P_prop / Pt, color=cor, lw=2.2, label=f"x_propano (líquido) = {x}")
    ax.set_xlabel("T [°C]"); ax.set_ylabel("y_propano no vapor"); ax.set_ylim(0, 1)
    ax.set_title("O vapor é mais rico em propano (pressões parciais)"); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    plt.savefig("../fig09_antoine_raoult.png", dpi=300)
    print("Figuras fig08 e fig09 salvas.")
