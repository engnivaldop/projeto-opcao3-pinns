"""Parâmetros e solucionadores compartilhados pelos passos.

Os valores são os mesmos do notebook Projeto_Opcao3_Botijao_P13.ipynb.
"""
from pathlib import Path

import numpy as np
from scipy.linalg import solve_banded

PASTA = Path(__file__).resolve().parent
FIGS = PASTA / "figuras"
FIGS.mkdir(exist_ok=True)

# ------------------------------------------------------------------
# Parâmetros do botijão P13 (iguais aos do notebook)
# ------------------------------------------------------------------
T_INF = 25.0          # ar ambiente [°C]
H_EXT = 8.0           # coeficiente externo [W/(m² K)]
A_EXT = 0.72          # área externa [m²]
M_GLP = 13.0          # massa de líquido [kg]
CP_L = 2700.0         # calor específico do líquido [J/(kg K)]
C_L = M_GLP * CP_L    # capacidade térmica do líquido [J/K]
H_FG = 335e3          # calor latente [J/kg]
M_DOT = 0.20          # consumo [kg/h]
T_F = 6 * 3600.0      # janela [s]

MATERIAIS = {
    "aco": dict(nome="Aço carbono", k=45.0, rho=7800.0, cp=480.0, e=0.0025),
    "composito": dict(nome="Compósito", k=0.30, rho=1500.0, cp=1200.0, e=0.006),
}
CORES = {"aco": "#0072B2", "composito": "#D55E00"}


def props(mat, h=H_EXT, m_dot=M_DOT, k=None):
    """Propriedades derivadas e grupos adimensionais."""
    p = dict(MATERIAIS[mat])
    if k is not None:
        p["k"] = k
    k, rho, cp, e = p["k"], p["rho"], p["cp"], p["e"]
    p["alpha"] = k / (rho * cp)
    p["Bi"] = h * e / k
    p["C_w"] = rho * cp * e * A_EXT
    p["q_evap"] = m_dot / 3600 * H_FG / A_EXT              # fluxo de evaporação [W/m²]
    p["tau"] = (C_L + p["C_w"]) / (h * A_EXT)
    p["tau_parede"] = p["C_w"] / (h * A_EXT)               # só a parede, sem o líquido
    p["dT_eq"] = (m_dot / 3600 * H_FG) / (h * A_EXT)
    p["Fo_f"] = p["alpha"] * T_F / e**2
    p["Gamma"] = k * A_EXT * T_F / (e * C_L)
    return p


# ------------------------------------------------------------------
# Matriz do sistema semi-discreto  cap · dT/dt = -K T + b
# (volumes finitos, 41 nós; nó 0 = face interna, nó N-1 = face externa)
# ------------------------------------------------------------------
def montar_sistema(mat, N=41, h=H_EXT, m_dot=M_DOT, modelo="correto", k=None):
    """Retorna x, cap (capacidade por área de cada nó), a matriz K (densa) e b.

    modelo = "correto": face interna acoplada ao líquido (capacidade C_l/A) com
                        o sumidouro de evaporação nesse nó (Eq. 3 do artigo).
    modelo = "aula":    elementos da Aula 03: face interna adiabática e a
                        evaporação tratada como geração volumétrica negativa
                        distribuída na parede (q_dot = -q_evap/e). O líquido
                        não aparece.
    """
    p = props(mat, h, m_dot, k)
    k, rho, cp, e = p["k"], p["rho"], p["cp"], p["e"]
    x = np.linspace(0.0, e, N)
    dx = x[1] - x[0]
    G = k / dx
    cap = np.full(N, rho * cp * dx)
    cap[0] = cap[-1] = rho * cp * dx / 2

    K = np.zeros((N, N))
    for i in range(N - 1):                      # condução entre nós vizinhos
        K[i, i] += G
        K[i + 1, i + 1] += G
        K[i, i + 1] -= G
        K[i + 1, i] -= G
    K[-1, -1] += h                              # convecção na face externa
    b = np.zeros(N)
    b[-1] = h * T_INF

    if modelo == "correto":
        cap[0] += C_L / A_EXT                   # o líquido entra no nó da face interna
        b[0] -= p["q_evap"]                     # evaporação retira calor do líquido
    elif modelo == "aula":
        q_vol = -p["q_evap"] / e                # geração volumétrica negativa [W/m³]
        b += q_vol * cap / (rho * cp)           # = q_vol × volume do nó por área
    else:
        raise ValueError(modelo)
    return x, cap, K, b


def euler_implicito(mat, dt=2.0, N=41, n_saida=361, **kw):
    """(cap/dt + K) T^{n+1} = cap/dt T^n + b — incondicionalmente estável."""
    x, cap, K, b = montar_sistema(mat, N, **kw)
    A = np.diag(cap / dt) + K
    ab = np.zeros((3, N))                       # forma de banda para solve_banded
    ab[0, 1:] = np.diag(A, 1)
    ab[1] = np.diag(A)
    ab[2, :-1] = np.diag(A, -1)
    n_passos = int(round(T_F / dt))
    idx = np.linspace(0, n_passos, n_saida).round().astype(int)
    T = np.full(N, T_INF)
    saida = np.zeros((N, n_saida))
    saida[:, 0] = T
    j = 1
    for n in range(1, n_passos + 1):
        T = solve_banded((1, 1), ab, cap / dt * T + b)
        while j < n_saida and n >= idx[j]:
            saida[:, j] = T
            j += 1
    return idx * dt, x, saida


def euler_explicito(mat, dt, t_final=T_F, N=41, n_saida=361, limite=1e6, **kw):
    """T^{n+1} = T^n + dt/cap (b - K T^n) — o método da Aula 03.

    Para cedo se a solução explodir (|T| > limite) e devolve o que calculou.
    """
    x, cap, K, b = montar_sistema(mat, N, **kw)
    n_passos = int(round(t_final / dt))
    idx = np.linspace(0, n_passos, n_saida).round().astype(int)
    T = np.full(N, T_INF)
    saida = np.full((N, n_saida), np.nan)
    saida[:, 0] = T
    j = 1
    fator = dt / cap
    for n in range(1, n_passos + 1):
        T = T + fator * (b - K @ T)
        if not np.all(np.abs(T) < limite):
            return idx * dt, x, saida, n        # explodiu no passo n
        while j < n_saida and n >= idx[j]:
            saida[:, j] = T
            j += 1
    return idx * dt, x, saida, None


def dt_critico(mat, N=41, **kw):
    """Maior passo estável do Euler explícito: 2/λ_max de cap⁻¹K."""
    _, cap, K, _ = montar_sistema(mat, N, **kw)
    lam = np.linalg.eigvals(K / cap[:, None]).real.max()
    return 2.0 / lam


def capacitancia_global(t, mat, h=H_EXT, m_dot=M_DOT, U=None, k=None):
    """T(t) = T∞ − ΔT_eq (1 − e^{−t/τ}), com h ou com o coeficiente global U."""
    p = props(mat, h, m_dot, k)
    hh = h if U is None else U
    tau = (C_L + p["C_w"]) / (hh * A_EXT)
    dT = (m_dot / 3600 * H_FG) / (hh * A_EXT)
    return T_INF - dT * (1 - np.exp(-t / tau))


def capacitancia_global_aula(t, T0, mat, h=H_EXT):
    """Fórmula exatamente como na Aula 03: θ/θ0 = exp(−t/τ), sem fonte."""
    p = props(mat, h)
    tau = (C_L + p["C_w"]) / (h * A_EXT)
    return T_INF + (T0 - T_INF) * np.exp(-t / tau)


def salvar(fig, nome):
    caminho = FIGS / nome
    fig.savefig(caminho, dpi=200)
    print(f"figura salva: {caminho.relative_to(PASTA)}")
