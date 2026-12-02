"""Passo 5 — PINN como na aula (ingênua) × PINN com separação de escalas.

5a. PINN "da aula" (Aulas 07/08): uma saída θ = s·N(ξ,s), equações adimensionais
    escritas diretamente. No aço ela termina com PERDA BAIXA e SOLUÇÃO ERRADA.
5b. Controle: a MESMA PINN ingênua no compósito (problema não rígido) acerta.
    Isso prova que o defeito não é bug de código: é a rigidez do aço.
5c. Correção: separação de escalas θ = θ_l(s) + δ·φ(ξ,s) no aço → acerta.
5d. Diagnóstico de "perda baixa ≠ solução certa": avaliamos a perda ingênua
    em soluções CONHECIDAS, sem treinar nada:
      • a solução exata (referência);
      • uma solução absurda em que o ar não repõe calor (h = 0),
        cuja queda é ~3× maior que a real.
    Se a perda ingênua dessa solução absurda for minúscula, a perda ingênua não
    consegue distinguir certo de errado.

Requer: torch e deepxde (.venv do projeto). Tempo: ~6 a 8 min em CPU.
"""
import os
import time
import json

os.environ["DDE_BACKEND"] = "pytorch"
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import torch
import deepxde as dde

from comum import (T_INF, H_EXT, M_DOT, H_FG, C_L, T_F, props, euler_implicito, salvar, FIGS, PASTA)

dde.config.set_default_float("float64")
H_NOM = 10.0
ITERS_ADAM, ITERS_LBFGS = 4000, 3000


# ------------------------------------------------------------------
# Mesma montagem do notebook (seção 3/4/5), só a parte direta
# ------------------------------------------------------------------
def montar(mat, ingenua):
    p = props(mat)
    k, e, Fo_f, Gamma = p["k"], p["e"], p["Fo_f"], p["Gamma"]
    dT = p["dT_eq"]
    delta = H_NOM * e / k
    lam = H_EXT / H_NOM
    Q = M_DOT / 3600 * H_FG * T_F / (C_L * dT)

    geom = dde.geometry.GeometryXTime(dde.geometry.Interval(0, 1), dde.geometry.TimeDomain(0, 1))
    ext = lambda X, on: on and dde.utils.isclose(X[0], 1.0)
    inn = lambda X, on: on and dde.utils.isclose(X[0], 0.0)

    if ingenua:
        def pde(X, y):
            return dde.grad.jacobian(y, X, i=0, j=1) / Fo_f - dde.grad.hessian(y, X, i=0, j=0)
        def bc_ext(X, y, _):
            return dde.grad.jacobian(y, X, i=0, j=0) + lam * delta * y[:, 0:1]
        def bc_int(X, y, _):
            return (dde.grad.jacobian(y, X, i=0, j=1) + Q) / Gamma - dde.grad.jacobian(y, X, i=0, j=0)
        transf = lambda X, N: X[:, 1:2] * N
        n_out = 1
    else:
        def phi_x(X, y):
            return (dde.grad.jacobian(y, X, i=0, j=0) - dde.grad.jacobian(y, X, i=1, j=0)) / delta
        def pde(X, y):
            phi_xx = (dde.grad.hessian(y, X, component=0, i=0, j=0)
                      - dde.grad.hessian(y, X, component=1, i=0, j=0)) / delta
            return [dde.grad.jacobian(y, X, i=0, j=1) / (Fo_f * delta) - phi_xx,
                    dde.grad.jacobian(y, X, i=1, j=0)]
        def bc_ext(X, y, _):
            return phi_x(X, y) + lam * y[:, 0:1]
        def bc_int(X, y, _):
            return dde.grad.jacobian(y, X, i=1, j=1) - Gamma * delta * phi_x(X, y) + Q
        def transf(X, N):
            xi, s = X[:, 0:1], X[:, 1:2]
            return torch.cat([s * (N[:, 0:1] + delta * xi * N[:, 1:2]), s * N[:, 0:1]], dim=1)
        n_out = 2

    data = dde.data.TimePDE(geom, pde, [dde.icbc.OperatorBC(geom, bc_ext, ext),
                                        dde.icbc.OperatorBC(geom, bc_int, inn)],
                            num_domain=1000, num_boundary=200, num_initial=0, num_test=1000)
    net = dde.nn.FNN([2] + [32] * 3 + [n_out], "tanh", "Glorot uniform")
    net.apply_output_transform(transf)
    return dde.Model(data, net), dict(delta=delta, lam=lam, Q=Q, Fo_f=Fo_f, Gamma=Gamma, dT=dT)


def treinar(mat, ingenua, semente=1234):
    dde.config.set_random_seed(semente)
    model, info = montar(mat, ingenua)
    t0 = time.perf_counter()
    model.compile("adam", lr=1e-3)
    h1, _ = model.train(iterations=ITERS_ADAM, display_every=100, verbose=0)
    dde.optimizers.config.set_LBFGS_options(maxiter=ITERS_LBFGS)
    model.compile("L-BFGS")
    h2, _ = model.train(display_every=100, verbose=0)
    tempo = time.perf_counter() - t0
    t, x, T = euler_implicito(mat)
    p = props(mat)
    XI, S = np.meshgrid(x / p["e"], t / T_F, indexing="ij")
    theta = model.predict(np.c_[XI.ravel(), S.ravel()])[:, 0].reshape(XI.shape)
    T_p = T_INF + info["dT"] * theta
    loss = np.array([np.sum(l) for l in h2.loss_train])
    termos = np.array(h2.loss_train[-1])
    return dict(t=t, x=x, T_ref=T, T_pinn=T_p, MAE=np.abs(T_p - T).mean(),
                max=np.abs(T_p - T).max(), steps=np.array(h2.steps), loss=loss,
                termos=termos, tempo=tempo, info=info)


# ------------------------------------------------------------------
# 5d: perda das duas formulações avaliada em campos CONHECIDOS (numpy)
# ------------------------------------------------------------------
def perdas_de_um_campo(theta, xi, s, info):
    """Resíduos médios quadráticos das duas formulações para um campo θ(ξ, s).

    As derivadas são por diferenças finitas sobre a grade. θ_l = θ(0, s).
    """
    d, lam, Q, Fo, G = info["delta"], info["lam"], info["Q"], info["Fo_f"], info["Gamma"]
    dxi, ds = xi[1] - xi[0], s[1] - s[0]
    th_s = np.gradient(theta, ds, axis=1)
    th_x = np.gradient(theta, dxi, axis=0, edge_order=2)
    th_xx = np.gradient(th_x, dxi, axis=0, edge_order=2)
    thl = theta[0]
    thl_s = np.gradient(thl, ds)
    mse = lambda r: float(np.mean(r**2))
    ingenua = dict(EDP=mse((th_s / Fo - th_xx)[1:-1, 1:]),
                   ext=mse(th_x[-1, 1:] + lam * d * theta[-1, 1:]),
                   int=mse((thl_s[1:] + Q) / G - th_x[0, 1:]))
    phi_x, phi_xx = th_x / d, th_xx / d
    escalas = dict(EDP=mse((th_s / (Fo * d) - phi_xx)[1:-1, 1:]),
                   ext=mse(phi_x[-1, 1:] + lam * theta[-1, 1:]),
                   int=mse(thl_s[1:] - G * d * phi_x[0, 1:] + Q))
    return ingenua, escalas


def diagnostico(mat="aco"):
    p = props(mat)
    t, x, T = euler_implicito(mat)
    _, _, T0 = euler_implicito(mat, h=1e-12)             # o ar não repõe calor
    xi, s = x / p["e"], t / T_F
    _, info = None, dict(delta=H_NOM * p["e"] / p["k"], lam=H_EXT / H_NOM,
                         Q=M_DOT / 3600 * H_FG * T_F / (C_L * p["dT_eq"]),
                         Fo_f=p["Fo_f"], Gamma=p["Gamma"])
    th_ok = (T - T_INF) / p["dT_eq"]
    th_bad = (T0 - T_INF) / p["dT_eq"]
    ok = perdas_de_um_campo(th_ok, xi, s, info)
    bad = perdas_de_um_campo(th_bad, xi, s, info)
    return dict(queda_ok=float(T_INF - T[0, -1]), queda_bad=float(T_INF - T0[0, -1]),
                ok=ok, bad=bad, info=info)


if __name__ == "__main__":
    print("Passo 5 — PINN ingênua × separação de escalas")
    D = diagnostico("aco")
    print(f"  5d (aço): queda real em 6 h = {D['queda_ok']:.2f} K; solução absurda sem ar = {D['queda_bad']:.2f} K")
    for nome in ("ingenua", "escalas"):
        i = 0 if nome == "ingenua" else 1
        tot_ok = sum(D["ok"][i].values())
        tot_bad = sum(D["bad"][i].values())
        print(f"    perda {nome:8s}: solução certa = {tot_ok:.2e} | solução sem ar = {tot_bad:.2e} | "
              f"termos (sem ar): " + ", ".join(f"{k}={v:.1e}" for k, v in D["bad"][i].items()))

    R = {}
    for chave, mat, ing in [("ingenua_aco", "aco", True), ("ingenua_composito", "composito", True),
                            ("escalas_aco", "aco", False)]:
        R[chave] = treinar(mat, ing)
        r = R[chave]
        print(f"  {chave:18s} MAE = {r['MAE']:.4f} K | máx = {r['max']:.4f} K | perda final = {r['loss'][-1]:.2e} "
              f"| termos = {np.array2string(r['termos'], precision=1)} | {r['tempo']:.0f} s")

    resumo = {k: dict(MAE=v["MAE"], max=v["max"], perda_final=float(v["loss"][-1]),
                      termos=v["termos"].tolist(), tempo_s=v["tempo"]) for k, v in R.items()}
    resumo["diagnostico_aco"] = dict(queda_real_K=D["queda_ok"], queda_sem_ar_K=D["queda_bad"],
                                     perda_ingenua_certa=D["ok"][0], perda_ingenua_sem_ar=D["bad"][0],
                                     perda_escalas_certa=D["ok"][1], perda_escalas_sem_ar=D["bad"][1])
    (PASTA / "resultados_passo5.json").write_text(json.dumps(resumo, indent=2, ensure_ascii=False))

    # ---------------- figuras ----------------
    VERSOES = {
        "estudo": dict(pinn_ing="PINN ingênua", pinn_esc="PINN com escalas", ing="ingênua",
                       esc="com escalas", arq="p5_pinn_ingenua_vs_escalas.png"),
        "artigo": dict(pinn_ing="PINN sem separação", pinn_esc="PINN com separação", ing="sem separação",
                       esc="com separação", arq="p5_pinn_sem_vs_com_separacao.png"),
    }
    for versao, L in VERSOES.items():
        fig, ax = plt.subplots(1, 3, figsize=(17, 4.8), constrained_layout=True)
        r_ing, r_esc, r_comp = R["ingenua_aco"], R["escalas_aco"], R["ingenua_composito"]
        th = r_ing["t"] / 3600
        a = ax[0]
        a.plot(th, r_ing["T_ref"][0], "k", lw=2.6, label="referência (DF implícito)")
        a.plot(th, r_ing["T_pinn"][0], color="#D55E00", lw=2, ls="--", label=f"{L['pinn_ing']} (MAE {r_ing['MAE']:.2f} K)")
        a.plot(th, r_esc["T_pinn"][0], color="#0072B2", lw=2, ls=":", label=f"{L['pinn_esc']} (MAE {r_esc['MAE']:.3f} K)")
        a.set_title("Aço: mesma rede, mesmos pontos, mesmo treino")
        a.set_xlabel("Tempo [h]")
        a.set_ylabel("T do GLP [°C]")
        a.legend(fontsize=8)

        a = ax[1]
        a.semilogy(r_ing["steps"], r_ing["loss"], color="#D55E00", lw=2, label=L["ing"] + " — aço (errada)")
        a.semilogy(r_esc["steps"], r_esc["loss"], color="#0072B2", lw=2, label=L["esc"] + " — aço (certa)")
        a.semilogy(r_comp["steps"], r_comp["loss"], color="#009E73", lw=2, ls="--",
                   label=f"{L['ing']} — compósito (MAE {r_comp['MAE']:.4f} K)")
        a.set_title("Perda total: a errada termina com a MENOR perda")
        a.set_xlabel("iteração")
        a.set_ylabel("perda de treino")
        a.legend(fontsize=8)

        a = ax[2]
        nomes = ["solução\ncerta", "solução\nsem ar"]
        ing = [sum(D["ok"][0].values()), sum(D["bad"][0].values())]
        esc = [sum(D["ok"][1].values()), sum(D["bad"][1].values())]
        xx = np.arange(2)
        a.bar(xx - 0.18, ing, 0.36, color="#D55E00", label="perda " + L["ing"])
        a.bar(xx + 0.18, esc, 0.36, color="#0072B2", label="perda " + L["esc"])
        a.set_yscale("log")
        a.set_xticks(xx, [f"{n}\n(queda {q:.1f} K)" for n, q in zip(nomes, (D["queda_ok"], D["queda_bad"]))])
        a.axhline(r_ing["loss"][-1], color="#D55E00", ls=":", lw=1.2, label="perda final da " + L["pinn_ing"])
        a.set_title("Perda calculada em campos conhecidos (aço)")
        a.set_ylabel("perda (média dos resíduos²)")
        a.legend(fontsize=8, loc="upper left")
        for a in ax:
            a.grid(alpha=0.3, which="both")
        salvar(fig, L["arq"])
