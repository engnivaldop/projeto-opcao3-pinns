"""Passo 0 — De onde vem h = 8 W/(m² K)?

Na aula, h é sempre um DADO do enunciado. No botijão, ninguém fornece h:
ele precisa ser estimado a partir da física da troca de calor com o ar.
Aqui h = h_conv (convecção natural) + h_rad (radiação).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from comum import T_INF, H_EXT, salvar

SIGMA = 5.670e-8      # Stefan–Boltzmann [W/(m² K⁴)]
G = 9.81
L = 0.46              # altura do P13 [m] (comprimento característico vertical)
D = 0.36              # diâmetro [m]
EPS = 0.90            # emissividade de pintura (tinta comum)

# Propriedades do ar à pressão atmosférica (Incropera, Tab. A.4), 250 K e 300 K
_T = np.array([250.0, 300.0])
_nu = np.array([11.44e-6, 15.89e-6])
_k = np.array([22.3e-3, 26.3e-3])
_alpha = np.array([15.9e-6, 22.5e-6])
_Pr = np.array([0.720, 0.707])


def ar(T_K):
    f = lambda y: np.interp(T_K, _T, y)
    return f(_nu), f(_k), f(_alpha), f(_Pr)


def h_conv(Ts_C, Tinf_C=T_INF):
    """Churchill–Chu para placa/cilindro vertical, faixa laminar (Ra < 1e9)."""
    dT = abs(Tinf_C - Ts_C)
    Tf = (Ts_C + Tinf_C) / 2 + 273.15                  # temperatura de filme
    nu, k, alpha, Pr = ar(Tf)
    beta = 1.0 / Tf                                    # gás ideal
    Ra = G * beta * dT * L**3 / (nu * alpha)
    Nu = 0.68 + 0.670 * Ra**0.25 / (1 + (0.492 / Pr) ** (9 / 16)) ** (4 / 9)
    return Nu * k / L, Ra, Nu, Pr


def h_rad(Ts_C, Tviz_C=T_INF, eps=EPS):
    Ts, Tv = Ts_C + 273.15, Tviz_C + 273.15
    return eps * SIGMA * (Ts**2 + Tv**2) * (Ts + Tv)


if __name__ == "__main__":
    Ts = T_INF - 3.07                                   # superfície do aço em 6 h
    hc, Ra, Nu, Pr = h_conv(Ts)
    hr = h_rad(Ts)
    Gr = Ra / Pr
    print("Passo 0 — coeficiente externo h")
    print(f"  ΔT = {T_INF - Ts:.2f} K, Ra = {Ra:.2e} (laminar < 1e9), Nu = {Nu:.1f}")
    print(f"  cilindro como placa vertical? D/L = {D/L:.2f} ≥ 35/Gr^(1/4) = {35/Gr**0.25:.2f} → sim")
    print(f"  h_conv = {hc:.2f}  h_rad = {hr:.2f}  h = {hc + hr:.2f} W/(m² K)  (adotado: {H_EXT})")
    print(f"  fração radiativa = {hr / (hc + hr):.0%}")
    for dT in (0.5, 1, 3, 5, 10):
        a, *_ = h_conv(T_INF - dT)
        print(f"    ΔT = {dT:4.1f} K → h_conv = {a:.2f}, h_rad = {h_rad(T_INF - dT):.2f}, total = {a + h_rad(T_INF - dT):.2f}")
    for eps in (0.80, 0.90, 0.95):
        print(f"    ε = {eps:.2f} → h_rad = {h_rad(Ts, eps=eps):.2f} W/(m² K)")

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.4), constrained_layout=True)
    dTs = np.linspace(0.2, 10, 200)
    hcs = np.array([h_conv(T_INF - d)[0] for d in dTs])
    hrs = h_rad(T_INF - dTs)
    ax[0].stackplot(dTs, hcs, hrs, labels=["convecção natural (Churchill–Chu)", "radiação (ε = 0,9)"],
                    colors=["#56B4E9", "#E69F00"], alpha=0.85)
    ax[0].axhline(H_EXT, color="k", ls="--", lw=1, label="valor adotado no projeto (8)")
    ax[0].axvline(3.07, color="0.4", ls=":", lw=1)
    ax[0].text(3.2, 0.5, "ΔT do aço\nem 6 h", fontsize=8, color="0.3")
    ax[0].set_xlabel("ΔT = T∞ − T_s [K]")
    ax[0].set_ylabel("h [W/(m² K)]")
    ax[0].set_title("h não é constante: depende de ΔT (convecção)\ne da temperatura (radiação)")
    ax[0].legend(fontsize=8, loc="upper left")

    Tamb = np.linspace(10, 40, 100)
    for eps, ls in [(0.8, ":"), (0.9, "-"), (0.95, "--")]:
        ax[1].plot(Tamb, h_rad(Tamb - 3, Tamb, eps), ls=ls, color="#E69F00", label=f"h_rad, ε = {eps}")
    ax[1].set_xlabel("Temperatura ambiente [°C]")
    ax[1].set_ylabel("h_rad [W/(m² K)]")
    ax[1].set_title("Radiação ∝ T³: ±10% entre 15 e 35 °C;\nε (pintura) é o parâmetro mais sensível")
    ax[1].legend(fontsize=8)
    for a in ax:
        a.grid(alpha=0.3)
    salvar(fig, "p0_coeficiente_h.png")
