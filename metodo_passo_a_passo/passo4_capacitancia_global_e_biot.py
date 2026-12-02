"""Passo 4 — Capacitância global: o resultado "bonito" e o resultado "feio".

Bonito (Bi → 0): o 1º modo da série vira a capacitância global (β1² ≈ Bi/(1+r)),
    e no aço ela coincide com a referência em 0,001 K.
Feio (Bi cresce): a parede passa a ter gradiente e a capacitância global erra.
    Aqui o Bi é varrido mudando só a condutividade k de uma parede de 6 mm,
    e medimos o erro da capacitância global na temperatura do GLP.
    Também se compara a aproximação β1² ≈ Bi/(1+r) com a raiz exata.
Correção barata: trocar h por U = 1/(1/h + e/k) (resistências em série).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq

from comum import (T_INF, H_EXT, C_L, A_EXT, props, euler_implicito, capacitancia_global,
                   salvar, CORES)


def beta1(Bi, r):
    f = lambda b: -b * np.sin(b) - r * b * b * np.cos(b) + Bi * (np.cos(b) - r * b * np.sin(b))
    grade = np.geomspace(1e-8, 3.0, 4000)
    v = f(grade)
    i = np.where(v[:-1] * v[1:] < 0)[0][0]
    return brentq(f, grade[i], grade[i + 1], xtol=1e-16)


if __name__ == "__main__":
    print("Passo 4 — capacitância global × Biot")
    pc = props("composito")
    e = pc["e"]
    Bis = np.geomspace(1e-3, 2.0, 18)
    err_h, err_U, err_beta = [], [], []
    for Bi in Bis:
        k = H_EXT * e / Bi
        t, x, T = euler_implicito("composito", k=k, dt=5.0)
        U = 1 / (1 / H_EXT + e / k)
        p = props("composito", k=k)
        e1 = np.abs(T[0] - capacitancia_global(t, "composito", k=k)).max() / p["dT_eq"]
        e2 = np.abs(T[0] - capacitancia_global(t, "composito", k=k, U=U)).max() / p["dT_eq"]
        r = C_L / (A_EXT * p["rho"] * p["cp"] * e)
        b1 = beta1(Bi, r)
        e3 = abs(Bi / (1 + r) - b1**2) / b1**2
        err_h.append(100 * e1)
        err_U.append(100 * e2)
        err_beta.append(100 * e3)
    print("     Bi      erro cap. global (h)   erro com U   erro de β1²≈Bi/(1+r)")
    for Bi, a, b, c in zip(Bis, err_h, err_U, err_beta):
        print(f"  {Bi:8.4f}      {a:6.2f} %            {b:6.2f} %       {c:6.2f} %")

        # versão "estudo" (com referências à aula) e versão "artigo" (termos neutros)
    VERSOES = {
        "estudo": dict(crit="Bi = 0,1\n(critério da aula)", t0="O resultado feio: a capacitância global piora com Bi", arq="p4_capacitancia_global_biot.png"),
        "artigo": dict(crit='Bi = 0,1\n(critério usual)', t0='Erro da capacitância global em função de Bi', arq='p4_capacitancia_global_biot_artigo.png'),
    }
    for versao, L in VERSOES.items():
        fig, ax = plt.subplots(1, 2, figsize=(13, 4.6), constrained_layout=True)
        a = ax[0]
        a.loglog(Bis, err_h, "o-", color="#D55E00", lw=2, label="capacitância global com h")
        a.loglog(Bis, err_U, "s-", color="#0072B2", lw=2, label="capacitância global com U")
        a.axvline(0.1, color="k", ls="--", lw=1)
        a.text(0.11, 0.012, L["crit"], fontsize=8)
        for mat in ("aco", "composito"):
            p = props(mat)
            t, x, T = euler_implicito(mat)
            e1 = 100 * np.abs(T[0] - capacitancia_global(t, mat)).max() / p["dT_eq"]
            a.plot(p["Bi"], e1, "*", ms=16, color=CORES[mat], mec="k", label=f"{p['nome']} (Bi = {p['Bi']:.2g}): {e1:.2g} %")
        a.axhspan(5, 200, color="#D55E00", alpha=0.07)
        a.text(1.2e-3, 7, "erro > 5 % da queda total", fontsize=8, color="#D55E00")
        a.set_xlabel("número de Biot (varia-se k; e = 6 mm)")
        a.set_ylabel("erro máximo no GLP [% de ΔT_eq]")
        a.set_title(L["t0"])
        a.legend(fontsize=8, loc="upper left")

        # erro ao longo do tempo no compósito real
        t, x, T = euler_implicito("composito")
        U = 1 / (1 / H_EXT + pc["e"] / pc["k"])
        b = ax[1]
        th = t / 3600
        b.plot(th, T[0], "k", lw=2.4, label="referência (modelo distribuído)")
        b.plot(th, T[-1], "k", lw=1, ls="--", label="referência: superfície externa")
        b.plot(th, capacitancia_global(t, "composito"), color="#D55E00", lw=2, label="cap. global com h")
        b.plot(th, capacitancia_global(t, "composito", U=U), color="#0072B2", lw=2, ls=":", label="cap. global com U")
        b.annotate(f"erro {T[0,-1]-capacitancia_global(t,'composito')[-1]:+.2f} K",
                   (6, capacitancia_global(t, "composito")[-1]), (4.2, 22.6), fontsize=9,
                   arrowprops=dict(arrowstyle="->"))
        b.set_xlabel("Tempo [h]")
        b.set_ylabel("Temperatura [°C]")
        b.set_title(f"Compósito (Bi = {pc['Bi']:.2f}): a parede tem gradiente de "
                    f"{T[-1,-1]-T[0,-1]:.2f} K")
        b.legend(fontsize=8)
        for a in ax:
            a.grid(alpha=0.3, which="both")
        salvar(fig, L["arq"])
