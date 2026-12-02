"""Passo 1 — Resolver o botijão SÓ com os elementos da aula, e ver onde erra.

Tentativa A (Aula 03-P3, capacitância global): θ/θ0 = exp(−t/τ).
    O botijão começa em equilíbrio: θ0 = T0 − T∞ = 0  →  T(t) = T∞ para sempre.
    O modelo não tem como representar o resfriamento: não existe fonte.

Tentativa B (Aula 03-P1/P3 + Aula 08: geração volumétrica, face adiabática):
    trata a evaporação como uma geração NEGATIVA distribuída na parede e
    mantém a face interna adiabática (simetria), como nos exemplos da aula.
    O método numérico é o da aula: Euler explícito com Fo = 0,2.
    O líquido (13 kg de GLP) simplesmente não aparece no modelo.

Correção: condição de contorno com capacidade concentrada (Eq. 3 do artigo),
    resolvida com Euler implícito (ver Passo 2).

Usa-se o compósito porque, nele, o Euler explícito ainda é viável
(no aço seriam ~1,3·10⁸ passos — Passo 2).
"""
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from comum import (T_INF, props, euler_explicito, euler_implicito, dt_critico,
                   capacitancia_global_aula, capacitancia_global, salvar)

MAT = "composito"

if __name__ == "__main__":
    p = props(MAT)
    print("Passo 1 — modelo da aula aplicado ao botijão (compósito)")

    # Tentativa A: capacitância global da aula
    t = np.linspace(0, 6 * 3600, 361)
    T_A = capacitancia_global_aula(t, T0=T_INF, mat=MAT)

    # Tentativa B: geração negativa + face adiabática, Euler explícito Fo = 0,2
    dx = p["e"] / 40
    dt_B = 0.2 * dx**2 / p["alpha"]
    t0 = time.perf_counter()
    tB, x, TB, explodiu = euler_explicito(MAT, dt=dt_B, modelo="aula")
    custo_B = time.perf_counter() - t0
    print(f"  B: Euler explícito, Fo = 0,2 → Δt = {dt_B*1e3:.1f} ms, "
          f"{int(6*3600/dt_B):,} passos, {custo_B:.1f} s de CPU, explodiu = {explodiu}")

    # Referência correta (líquido na condição de contorno), Euler implícito
    tR, x, TR = euler_implicito(MAT, modelo="correto")
    # O mesmo modelo correto com o Euler explícito da aula, para provar que
    # o problema da tentativa B é o MODELO e não o método:
    dt_C = 0.2 * dx**2 / p["alpha"]
    tC, _, TC, _ = euler_explicito(MAT, dt=dt_C, modelo="correto")

    th = tR / 3600
    T_med_B = TB.mean(axis=0)        # sem líquido, a "temperatura do botijão" é a da parede
    eA = np.abs(T_A - TR[0]).max()
    eB = np.abs(TB[0] - TR[0])
    j30 = np.argmin(np.abs(th - 0.5))
    print(f"  A: erro máximo na temperatura do GLP = {eA:.2f} K (100% da queda)")
    print(f"  B: erro máximo = {eB.max():.2f} K em t = {th[eB.argmax()]:.2f} h; "
          f"em 30 min: modelo B = {TB[0, j30]:.2f} °C, correto = {TR[0, j30]:.2f} °C")
    print(f"  B: τ efetivo ≈ τ da parede = {p['tau_parede']/3600:.2f} h; correto τ = {p['tau']/3600:.2f} h "
          f"(fator {p['tau']/p['tau_parede']:.1f})")
    print(f"  B: estado final {TB[0,-1]:.3f} °C vs correto {TR[0,-1]:.3f} °C "
          f"(o equilíbrio ΔT_eq = {p['dT_eq']:.2f} K é o mesmo: só a dinâmica erra)")
    print(f"  explícito × implícito no modelo correto: diferença máx = {np.nanmax(np.abs(TC - TR)):.2e} K")

        # versão "estudo" (com referências à aula) e versão "artigo" (termos neutros)
    VERSOES = {
        "estudo": dict(ref="correto", correto="correto: líquido na condição de contorno", A="A: capacitância global da aula (θ0 = 0)", B="B: geração negativa + face adiabática", cg="cap. global com fonte (Passo 4)", t0="Modelos da aula × modelo corrigido (compósito)", t1="Erro dos modelos da aula", arq="p1_modelo_da_aula.png"),
        "artigo": dict(ref="completo", correto='completo: líquido na condição de contorno', A='A: capacitância global sem fonte (θ0 = 0)', B='B: condução com geração negativa e face adiabática', cg='capacitância global com fonte', t0='Modelos simplificados × modelo completo (compósito)', t1='Erro dos modelos simplificados', arq='p1_modelos_simplificados.png'),
    }
    for versao, L in VERSOES.items():
        fig, ax = plt.subplots(1, 2, figsize=(13, 4.6), constrained_layout=True)
        ax[0].plot(th, TR[0], color="k", lw=2.4, label=L["correto"])
        ax[0].plot(th, T_A, color="#CC79A7", lw=2, ls="-.", label=L["A"])
        ax[0].plot(th, TB[0], color="#D55E00", lw=2, ls="--", label=L["B"])
        ax[0].plot(th, capacitancia_global(tR, MAT), color="0.55", lw=1.2, ls=":", label=L["cg"])
        ax[0].axvline(p["tau_parede"] / 3600, color="#D55E00", lw=0.8, ls=":")
        ax[0].axvline(p["tau"] / 3600, color="k", lw=0.8, ls=":")
        ax[0].text(p["tau_parede"] / 3600 + 0.05, 24.6, "τ só da\nparede", fontsize=8, color="#D55E00")
        ax[0].text(p["tau"] / 3600 + 0.05, 24.6, "τ com o\nlíquido", fontsize=8)
        ax[0].set_xlabel("Tempo [h]")
        ax[0].set_ylabel("Temperatura da face interna [°C]")
        ax[0].set_title(L["t0"])
        ax[0].legend(fontsize=8, loc="center right")

        ax[1].plot(th, TB[0] - TR[0], color="#D55E00", lw=2, label="B − " + L["ref"])
        ax[1].plot(th, T_A - TR[0], color="#CC79A7", lw=2, ls="-.", label="A − " + L["ref"])
        ax[1].axhline(0, color="k", lw=0.8)
        ax[1].set_xlabel("Tempo [h]")
        ax[1].set_ylabel("Erro [K]")
        ax[1].set_title(L["t1"])
        ax[1].legend(fontsize=8)
        for a in ax:
            a.grid(alpha=0.3)
        salvar(fig, L["arq"])
