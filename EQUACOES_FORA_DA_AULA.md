# Equações e variáveis do projeto que não foram vistas em aula

## Como este levantamento foi feito

> A coluna "No artigo?" usa a numeração da **versão estendida** (`artigo/main.tex`). A versão de entrega (`artigo/main_reduzido.tex`, 6 páginas) mantém as equações do modelo, da referência implícita e da PINN, mas não traz a série de autofunções, Antoine, Clapeyron nem a correlação de Churchill–Chu por extenso.

**Material da disciplina consultado:** repositório `Paulo-de-Souza/HeatTransferPINN`, commit `f841dc3` de 17/11/2026, incluindo:
- os notebooks das Aulas 00, 03 (Partes 0 a 3), 05 (Blasius), 06, 07 e 08;
- os slides em PDF das Aulas 06 e 07 e as duas aulas complementares;
- o enunciado `projeto_pinns_transcal.pdf`.

Os artigos da pasta `Papers/` foram tratados como leitura de apoio, e não como conteúdo de aula.

**Material do projeto comparado:**
- `Projeto_Opcao3_Botijao_P13.ipynb`, incluindo a Seção 10;
- `artigo/main.tex`;
- `verificacao/verificacao_independente.py`;
- `MOTIVACAO_E_RACIOCINIO_ARTIGO.md`.

**Legenda de status:**
- **Visto:** aparece nas aulas na mesma forma, ou com mudança só de nome.
- **Adaptado:** a ideia foi vista, mas o projeto a estende de forma que exige explicação.
- **Novo:** não aparece no material de aula.

A coluna **No artigo?** indica se o `main.tex` já apresenta e explica a equação (numeração da versão reescrita em 02/12/2026, como estudo de problema real):
- ✅ explicada;
- ⚠️ citada só por valor numérico ou nome;
- ❌ ausente (está só no notebook, na Seção 10 ou no documento de motivação).

---

## 1. Modelo físico

| # | Equação | O que a aula tinha | Status | No artigo? |
|---|---|---|---|---|
| 1.1 | $\rho c\,\partial T/\partial t = k\,\partial^2T/\partial x^2$ | $\partial T/\partial t=\alpha\,\partial^2T/\partial x^2$ (Aula 03-P3) | Visto | ✅ Eq. 1 |
| 1.2 | $-k\,\partial T/\partial x\big|_{x=e} = h[T(e,t)-T_\infty]$ | mesma condição convectiva (Aula 03-P1 e P3) | Visto | ✅ Eq. 2 |
| 1.3 | $\dfrac{C_l}{A}\dfrac{dT(0,t)}{dt} = k\,\dfrac{\partial T}{\partial x}\Big|_{x=0} - \dfrac{\dot m h_{fg}}{A}$ | em $x=0$ só havia simetria (adiabática), $\partial T/\partial x=0$ | **Novo**: condição de contorno dinâmica, com capacidade térmica concentrada e sumidouro de energia | ✅ Eq. 3 |
| 1.4 | $C\,\dfrac{dT}{dt} = hA(T_\infty-T) - \dot m h_{fg}$, com $C=C_l+C_w$ | capacitância global **sem fonte** (decaimento livre, $\theta/\theta_0=e^{-t/\tau_t}$) | **Adaptado**: EDO não homogênea, com termo de evaporação e capacidade de dois corpos | ✅ Eq. 6 |
| 1.5 | $T(t)=T_\infty-\Delta T_{eq}\,(1-e^{-t/\tau})$, com $\Delta T_{eq}=\dot m h_{fg}/(hA)$ | só a exponencial de decaimento | **Adaptado**: solução com regime permanente não nulo | ✅ Eq. 6 |
| 1.6 | $\tau = C/(hA)$ | $\tau_t=\rho VC/(hA_s)=R_tC_t$ | Visto (com $C$ total) | ✅ |
| 1.7 | $U=(1/h+e/k)^{-1}$ | $Bi=R_{cond}/R_{conv}$ e parede composta em série (Aula 03-P1) | **Adaptado**: coeficiente global usado para corrigir a capacitância global | ✅ |
| 1.8 | Razão entre a queda na parede e a queda no ar $= Bi$ (resistências em série com o mesmo fluxo) | definição de $Bi$ como razão de resistências | Adaptado | ✅ |

## 2. Métodos numéricos e verificação

| # | Equação / método | O que a aula tinha | Status | No artigo? |
|---|---|---|---|---|
| 2.1 | **Euler implícito** com $\Delta t=2$ s | só Euler **explícito**, com $Fo=0{,}2$ escolhido | **Novo** | ✅ Eq. 11 |
| 2.2 | Limite de estabilidade do explícito, $Fo=\alpha\Delta t/\Delta x^2\le 0{,}5$ | a aula define $Fo$ e usa 0,2, mas **não enuncia o limite** | **Novo** (o notebook diz que a Aula 03 usa $Fo\le0{,}5$; a aula só usa 0,2) | ✅ Seção III-B |
| 2.3 | Nó interno: $\left(\dfrac{\rho c\Delta x}{2}+\dfrac{C_l}{A}\right)\dfrac{dT_0}{dt}=k\dfrac{T_1-T_0}{\Delta x}-\dfrac{\dot m h_{fg}}{A}$ | contorno pelo **nó fantasma** ($T_{-1}=T_1$ e $T_N$ extrapolado) | **Novo**: balanço em volume de controle de meia célula | ✅ (equação sem número, Seção III-B) |
| 2.4 | Nó externo: $\dfrac{\rho c\Delta x}{2}\dfrac{dT_{N-1}}{dt}=k\dfrac{T_{N-2}-T_{N-1}}{\Delta x}-h(T_{N-1}-T_\infty)$ | idem | **Novo** | ⚠️ |
| 2.5 | Método das linhas com integrador **BDF** (201 nós) | sistema $d\mathbf T/dt=\mathbf F(\mathbf T)$ (Aula 03-P3) e `solve_ivp` com RK45 (Blasius) | **Adaptado**: BDF é um integrador para problemas rígidos, não visto | ✅ citado, com referência |
| 2.6 | Regime permanente $\theta_{ss}(\xi)=-\dfrac{q}{h}-\dfrac{qe}{k}(1-\xi)$, com $q=\dot m h_{fg}/A$ | perfil linear estacionário (Aula 03-P1) | Adaptado | ✅ |
| 2.7 | Autofunções $X_n=\cos\beta_n\xi-r\beta_n\sin\beta_n\xi$, decaimento $e^{-\beta_n^2\alpha t/e^2}$ | só séries com condição de Dirichlet (seno, Aulas 00/07; Laplace 2D, Aula 08-01) | **Novo** | ✅ |
| 2.8 | Equação característica $-\beta\sin\beta-r\beta^2\cos\beta+Bi(\cos\beta-r\beta\sin\beta)=0$ | — | **Novo**: autovalor na condição de contorno | ✅ Eq. 8 |
| 2.9 | Ortogonalidade com peso, $\langle f,g\rangle=\int_0^1fg\,d\xi+r\,f(0)g(0)$, com $r=C_l/(A\rho ce)$ | — | **Novo** | ✅ |
| 2.10 | Limite $Bi\to0$: $\beta_1^2\approx Bi/(1+r)$ recupera a capacitância global | — | **Novo** | ✅ |
| 2.11 | Balanço global de energia, $\Delta E = Q_{ar}-Q_{evap}$ | — | **Novo** (critério de verificação) | ✅ citado |

## 3. Adimensionalização e PINN

| # | Equação | O que a aula tinha | Status | No artigo? |
|---|---|---|---|---|
| 3.1 | $\xi=x/e$, $\theta=(T-T_\infty)/\Delta T_{ref}$ | $\xi=x/L$, $\theta=(T-T_s)/\Delta T$ (Aulas 08-02/03) | Visto | ✅ |
| 3.2 | $s=t/t_f$ | o tempo já era $[0,1]$ nos exemplos, mas sem normalização explícita | Adaptado | ✅ |
| 3.3 | $\Delta T_{ref}$ = maior diferença medida pelo sensor | $\Delta T_{dados}$ (Aula 08-03) | Visto | ✅ |
| 3.4 | $Fo_f=\alpha t_f/e^2$ | $Fo=\alpha t/L_c^2$ | Visto ($Fo$ no tempo final) | ✅ |
| 3.5 | $\Gamma=kAt_f/(eC_l)$ | — | **Novo**: acoplamento parede–líquido | ✅ |
| 3.6 | $Q=\dot m h_{fg}t_f/(C_l\Delta T_{ref})$ | — | **Novo**: intensidade do sumidouro | ✅ |
| 3.7 | **Separação de escalas** $\theta=\theta_l(s)+\delta\,\varphi(\xi,s)$, com $\delta=h_{nom}e/k$ | — | **Novo**: contribuição central do trabalho | ✅ |
| 3.8 | Equações reescaladas com $Fo_f\delta$, $\Gamma\delta$ e $\lambda=h/h_{nom}$ | — | **Novo** | ✅ Eq. 14 e Apêndice B |
| 3.9 | Saída transformada $\theta=s(u+\delta\xi v)$, $\theta_l=su$ (rede com duas saídas) | *hard constraints* apenas como conceito (slides da Aula 06); exemplos com uma saída | **Adaptado**: restrição forte específica e duas saídas | ✅ |
| 3.10 | Resíduo extra $\partial\theta_l/\partial\xi=0$ | — | **Novo** | ✅ |
| 3.11 | $\mathcal L=\mathcal L_{EDP}+\mathcal L_{\theta_l}+\mathcal L_{ext}+\mathcal L_{int}+\mathcal L_{dados}$ | $\mathcal L=\lambda_f\mathcal L_{PDE}+\lambda_b\mathcal L_{BC}+\lambda_i\mathcal L_{IC}$ e $\mathcal L_{dados}$ | Visto (com termos novos) | ✅ Eq. 15 |
| 3.12 | Incógnita escalada $\lambda=h/h_{nom}$ ou $\mu=\dot m/\dot m_{nom}$ | $\overline C=CL^2/\Delta T_{dados}$ treinável (Aula 08-03) | Adaptado | ✅ |
| 3.13 | Ativação $\sin$ | sigmoide, $\tanh$, ReLU e GELU (aula de ANNs); os códigos usam só $\tanh$ | **Novo**: $\sin$ não é apresentada em aula | ✅ justificada na Seção III-D |
| 3.14 | Glorot uniforme, Adam, L-BFGS, ruído gaussiano, semente | todos presentes | Visto | ✅ |
| 3.15 | MAE e erro máximo | MAE aparece na Aula 00 e no enunciado | Visto | ✅ |

## 4. Termodinâmica do GLP (fora do escopo das aulas)

| # | Equação | Status | No artigo? |
|---|---|---|---|
| 4.1 | Calor de evaporação $\dot Q_{evap}=\dot m\,h_{fg}$ | **Novo**: calor latente não foi tratado em aula | ✅ |
| 4.2 | Potência do queimador $P=\dot m\cdot PCI$ ($PCI=46{,}35$ MJ/kg, 0,20 kg/h → 2,6 kW) | **Novo** | ✅ |
| 4.3 | Antoine: $\log_{10}P=A-B/(T+C)$ | **Novo** | ✅ Eq. 9 |
| 4.4 | Raoult: $P=x_pP_p^{sat}+x_bP_b^{sat}$, $y_p=x_pP_p^{sat}/P$ | **Novo** | ❌ removido (o artigo trata só de propano puro; continua no notebook e no slide 7 da apresentação) |
| 4.5 | Clapeyron: $h_{fg}=T(v_v-v_l)\,dP^{sat}/dT$ | **Novo** | ✅ |
| 4.6 | Sensibilidade $\partial\dot m/\partial T = hA/h_{fg}$ (0,062 kg/h por K) | **Novo** (derivada de 1.5) | ✅ valor |
| 4.7 | Consumo fantasma $= (hA/h_{fg})\cdot b\cdot t$, com viés $b$ | **Novo** | ⚠️ só o valor (9 kg/mês), Seção IV-H |

## 5. Coeficiente de transferência de calor externo (fora do escopo das aulas)

Nas aulas, $h$ é sempre dado. A convecção natural aparece só como tema de referência bibliográfica no enunciado e nas aulas de Blasius.

| # | Equação | Status | No artigo? |
|---|---|---|---|
| 5.1 | $h=h_{conv}(\Delta T)+h_{rad}(T_s)$ | **Novo** | ✅ Seção II-B |
| 5.2 | $Ra=g\beta\Delta T L^3/(\nu\alpha_{ar})$ | **Novo** | ✅ Seção II-B |
| 5.3 | Churchill–Chu (laminar): $Nu=0{,}68+\dfrac{0{,}670\,Ra^{1/4}}{[1+(0{,}492/Pr)^{9/16}]^{4/9}}$, com $h_{conv}=Nu\,k_{ar}/L$ | **Novo** | ✅ Eq. 4 |
| 5.4 | $h_{rad}=\varepsilon\sigma(T_s^2+T_{viz}^2)(T_s+T_{viz})\approx4\varepsilon\sigma T^3$ | **Novo** | ✅ Eq. 5 |
| 5.5 | Escalas $h_{conv}\propto\Delta T^{1/4}$ e $h_{rad}\propto T^3$ | **Novo** | ✅ em texto |
| 5.6 | Resistência interna: $T_{parede}-T_l = q/h_{int}$ (0,09 a 0,26 K para $h_{int}$ de 100 a 300 W/(m²K)) | **Novo** | ✅ em texto |

## 6. Continuidade: Seção 10 e documento de motivação (não estão no artigo)

| # | Equação / conceito | Onde | Status |
|---|---|---|---|
| 6.1 | Recuperação sem consumo: $C\,dT/dt=hA(T_\infty-T)$, que mede $hA/C$ sem depender de $\dot m$ | 10.2 | Visto (é o decaimento livre da aula), com aplicação nova |
| 6.2 | Massa consumida pelo balanço integrado: $\Delta m=\dfrac{1}{h_{fg}}\displaystyle\int hA(T_\infty-T)\,dt-\dfrac{C\,\Delta T}{h_{fg}}$ | 10.2 | **Novo** |
| 6.3 | Comprimento de espalhamento axial (aleta): $L_e=\sqrt{ke/h}$ | 10.3 | **Novo**: aletas não foram vistas |
| 6.4 | Constante de tempo da parede na região do vapor: $\rho c e/h$ | 10.3 | Adaptado (capacitância global da parede) |
| 6.5 | Aquecimento local da placa: $\Delta T/P\approx K_0(a/L_e)/(2\pi ke)$ (função de Bessel modificada $K_0$) | 10.3 (só a tabela; a equação não está escrita) | **Novo** |
| 6.6 | $C(m_l)=m_lc_{p,l}+C_w$, de onde $m_l$ sai de $\tau$ | 10.7 | Adaptado |
| 6.7 | Nível: 1 kg ≈ $1/(\rho_l\pi D^2/4)$ de altura | 10.7 | **Novo** (geometria) |
| 6.8 | Ponto de orvalho pela fórmula de Magnus | 10.6 (citada, sem a equação) | **Novo** |
| 6.9 | Filtro de Kalman (fusão de estimativas) | 10.7 (citado) | **Novo** |
| 6.10 | Fluxo de condensação na face externa quando $T_s<T_{orvalho}$ | 10.6 (proposto) | **Novo** |
| 6.11 | $Ra$, Churchill–Chu e $h_{rad}$ | 10.1 | ver Seção 5 |

---

## 7. Variáveis que não aparecem nas aulas

As variáveis que só mudaram de nome em relação à aula ficam de fora: $e$ corresponde a $L$, $A$ a $A_s$, e $\Delta T_{ref}$ a $\Delta T_{dados}$.

### Modelo físico e termodinâmica

| Símbolo | Significado | Unidade | Valor no projeto |
|---|---|---|---|
| $\dot m$ | vazão mássica de GLP consumida | kg/s (kg/h no texto) | 0,20 kg/h |
| $h_{fg}$ | calor latente de vaporização | J/kg | 335 kJ/kg |
| $C_l$ | capacidade térmica do GLP líquido, $m_l c_{p,l}$ | J/K | 35,1 kJ/K |
| $C_w$ | capacidade térmica da parede, $\rho c\,eA$ | J/K | ~6,5 kJ/K (aço) |
| $C$, $C_{tot}$ | capacidade total, $C_l+C_w$ | J/K | — |
| $m_l$ | massa de líquido | kg | 13 kg |
| $c_{p,l}$ | calor específico do líquido | J/(kg K) | 2700 |
| $\rho_l$ | massa específica do líquido | kg/m³ | 492 |
| $\Delta T_{eq}$ | queda de temperatura de equilíbrio | K | 3,23 |
| $U$ | coeficiente global parede + convecção | W/(m²K) | — |
| $q$ | fluxo de evaporação por área, $\dot m h_{fg}/A$ | W/m² | — |
| $PCI$ | poder calorífico inferior | J/kg | 46,35 MJ/kg |
| $P$, $P^{sat}$ | pressão de vapor | bar | 9,53 bar a 25 °C |
| $A,B,C$ (Antoine) | constantes empíricas | — | 4,53678; 1149,36; 24,906 |
| $x_p$, $x_b$ | frações molares de propano e butano no líquido | — | — |
| $y_p$ | fração molar de propano no vapor | — | — |
| $v_v$, $v_l$ | volumes específicos do vapor e do líquido | m³/kg | — |
| $h_{int}$ | coeficiente de transferência de calor do lado do líquido | W/(m²K) | 100–300 (estimado) |

### Série analítica

| Símbolo | Significado |
|---|---|
| $\beta_n$ | autovalores (raízes da equação característica) |
| $X_n(\xi)$ | autofunções |
| $r$ | razão entre as capacidades do líquido e da parede, $C_l/(A\rho ce)$ |
| $\theta_{ss}$ | parte de regime permanente da solução |
| $w$ | parte transiente, $\theta-\theta_{ss}$ |

### Adimensionalização e PINN

| Símbolo | Significado |
|---|---|
| $s$ | tempo adimensional, $t/t_f$ |
| $t_f$ | tempo final da janela (6 h) |
| $Fo_f$ | número de Fourier no tempo final |
| $\Gamma$ | grupo de acoplamento parede–líquido |
| $Q$ | grupo do sumidouro de evaporação |
| $\theta_l$ | temperatura adimensional do líquido (termo de capacitância global) |
| $\varphi$ | correção espacial na espessura, de ordem 1 |
| $\delta$ | escala da correção, $h_{nom}e/k$ |
| $h_{nom}$ | coeficiente nominal usado na escala, 10 W/(m²K) |
| $\lambda$ | $h/h_{nom}$, a incógnita do inverso de $h$ |
| $\mu$ | $\dot m/\dot m_{nom}$, a incógnita do inverso de consumo |
| $u$, $v$ | as duas saídas brutas da rede |
| $\sigma$ (ruído) | desvio padrão do ruído do sensor, 0,05 K. Não confundir com a constante de Stefan–Boltzmann. |

### Coeficiente externo e continuidade

| Símbolo | Significado | Valor |
|---|---|---|
| $h_{conv}$, $h_{rad}$ | parcelas de convecção natural e radiação | ~2,2 e ~5,3 W/(m²K) |
| $Ra$, $Nu$, $Pr$ | números de Rayleigh, Nusselt e Prandtl do ar | $3\times10^7$; ~40; 0,71 |
| $g$, $\beta$ | gravidade e coeficiente de expansão do ar ($1/T$) | — |
| $\nu$, $\alpha_{ar}$, $k_{ar}$ | viscosidade cinemática, difusividade e condutividade do ar | — |
| $L$ (Churchill–Chu) | altura do cilindro | ~0,46–0,5 m |
| $\varepsilon$ | emissividade da pintura | 0,9 (adotado) |
| $\sigma$ (radiação) | constante de Stefan–Boltzmann | 5,67·10⁻⁸ W/(m²K⁴) |
| $T_s$, $T_{viz}$ | temperatura da superfície e das superfícies vizinhas | — |
| $b$ | viés do sensor | 0,2 K (caso estudado) |
| $L_e$ | comprimento de espalhamento axial, $\sqrt{ke/h}$ | ~10 cm (aço), ~1 cm (compósito) |
| $K_0$ | função de Bessel modificada de 2ª espécie, ordem 0 | — |
| $a$ | raio do aquecedor | ~5 mm |
| $z_l$ | altura do nível do líquido | — |
| $T_{orvalho}$ | temperatura de ponto de orvalho | — |

---

## 8. Observações para o artigo

1. **Equações marcadas com ⚠️.** Na versão reescrita do artigo (02/12/2026), o Euler implícito, o volume de controle do nó interno, Churchill–Chu, $h_{rad}$ e a justificativa da ativação $\sin$ passaram a ser explicados. Restam como ⚠️ apenas o nó externo (2.4, descrito em palavras) e a fórmula do consumo fantasma (4.7, só o valor).
2. **Corrigir uma afirmação imprecisa no notebook** (Seção 2): "A Aula 03 utiliza Euler explícito com $Fo\le0{,}5$". A aula usa $Fo=0{,}2$ e não enuncia o limite de estabilidade. O correto seria algo como "a Aula 03 usa Euler explícito; a estabilidade exige $Fo\le0{,}5$ \[referência\]".
3. **Contribuições originais em relação ao curso.** As equações marcadas como **Novo** nas Seções 1 a 3 dão o argumento de originalidade:
   - a condição de contorno com capacidade concentrada e sumidouro (1.3);
   - a série com autovalor na condição de contorno (2.7 a 2.10);
   - a separação de escalas (3.7 a 3.10).
4. **Termodinâmica e $h$ fora do escopo da disciplina (Seções 4 e 5).** Basta a citação adequada: NIST e CoolProp para o GLP, Incropera e Churchill–Chu para $h$.
