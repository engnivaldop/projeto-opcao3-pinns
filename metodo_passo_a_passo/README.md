# Do modelo da aula à proposta: o método passo a passo

Esta pasta conta o trabalho em ordem: **primeiro com os elementos da aula, depois os erros encontrados e, por fim, a correção de cada erro**. Cada passo tem:
- um script independente, que gera os números e as figuras;
- uma seção deste texto com o que foi tentado, onde o modelo erra, por que erra, a correção e como validar.

> **Sobre as menções à "aula":** neste texto e nos scripts, "aula", "Aula 03", "Aula 08" e expressões como "modelo da aula" ou "critério da aula" referem-se ao material da disciplina *Tópicos Especiais de Energia – Transferência de Calor utilizando PINNs* (UFABC, 3º quadrimestre de 2026), disponibilizado no repositório [HeatTransferPINN](https://github.com/Paulo-de-Souza/HeatTransferPINN), do Prof. Paulo de Souza Silva. A numeração das aulas segue a desse repositório.

```bash
cd metodo_passo_a_passo
../.venv/bin/python passo0_coeficiente_h.py           # ~1 s
../.venv/bin/python passo1_modelo_da_aula.py          # ~10 s
../.venv/bin/python passo2_euler_explicito_implicito.py  # ~10 s
../.venv/bin/python passo3_validacao_do_modelo.py     # ~10 s
../.venv/bin/python passo4_capacitancia_global_e_biot.py # ~10 s
../.venv/bin/python passo5_pinn_ingenua_vs_escalas.py # ~10 min (treina 3 PINNs)
```

Os parâmetros e solucionadores comuns estão em `comum.py`, com os mesmos valores do notebook. As figuras vão para `figuras/`. A saída do Passo 5 fica em `saida_passo5.txt` e `resultados_passo5.json`.

## Roteiro em uma tabela

| Passo | Tentativa com a aula | Onde esbarra | Correção | Resultado |
|---|---|---|---|---|
| 0 | $h$ dado no enunciado | ninguém fornece $h$ do botijão | estimar $h$ pela física: convecção natural + radiação | $h\approx7{,}5$ W/(m²K), coerente com os 8 adotados |
| 1 | capacitância global da aula; geração negativa com face adiabática | (A) nada acontece; (B) dinâmica 5,5× rápida demais, erro de até **1,94 K** | o líquido entra como **condição de contorno com capacidade** | modelo correto |
| 2 | Euler explícito (Aula 03) | aço: Δt ≤ 1,6·10⁻⁴ s, **1,3·10⁸ passos**; 2% acima do limite, explode | **Euler implícito** (Δt = 2 s) | 0,2 s de CPU, erro 1,4·10⁻⁴ K |
| 3 | — | como saber se a referência está certa? | métodos independentes, balanço, casos-limite, convergência | concordância em 10⁻⁴ K |
| 4 | capacitância global ("Bi < 0,1") | compósito (Bi = 0,16): erro de **0,40 K (12,5%)**, crescendo com Bi | modelo distribuído (ou $U$ como aproximação) | erro de 0,018 K com $U$ |
| 5 | PINN da aula (formulação direta, "ingênua") | aço: **erro de 0,66 K com perda 54× menor que a da solução certa** | **separação de escalas** | erro de 0,006 K |

---

## Passo 0 — O coeficiente $h$: de onde ele nasce e por que foi preciso calculá-lo

### O que $h$ é
$h$ **não é uma propriedade do material**. Ele é a "constante" da lei de resfriamento de Newton, $q''=h\,(T_s-T_\infty)$. Essa lei apenas *define* $h$ como a razão entre o fluxo na parede e a diferença de temperatura. Todo o problema difícil (o escoamento do fluido junto à parede) fica escondido dentro desse número.

### Como $h$ aparece ao longo da disciplina
1. **Aula 03 (Partes 1 e 3):** $h$ é **dado** pelo enunciado ($h_\infty=1000$ W/(m²K) na parede composta; valores fixos no transiente). Ele aparece:
   - na condição de contorno convectiva (Robin), $-k\,\partial T/\partial x = h(T-T_\infty)$;
   - no Biot, $Bi=hL/k$;
   - na constante de tempo, $\tau_t=\rho VC/(hA_s)$.
2. **Aula 05 (Blasius):** é a única aula que mostra **de onde $h$ vem**. Resolve-se a camada-limite (velocidade e temperatura) e obtém-se $h=-k_f\,\partial T/\partial y|_{parede}/(T_w-T_\infty)$, ou seja, o número de Nusselt. Esse caso é de **convecção forçada** (escoamento imposto, $U_\infty$).
3. **No botijão não há escoamento imposto.** O ar se move só porque, ao esfriar junto à parede, fica mais denso e desce. Isso é **convecção natural**. O papel do Reynolds passa a ser do **Rayleigh**:
   $$Ra=\frac{g\beta\,\Delta T\,L^3}{\nu\alpha_{ar}}\approx2{,}9\times10^7\ \text{(laminar)}$$
   A correlação de Churchill–Chu, que resume experimentos e soluções do mesmo tipo de camada-limite, dá:
   $$Nu=0{,}68+\frac{0{,}670\,Ra^{1/4}}{[1+(0{,}492/Pr)^{9/16}]^{4/9}}\approx38,\qquad h_{conv}=\frac{Nu\,k_{ar}}{L}\approx2{,}2\ \mathrm{W/(m^2K)}.$$
   O cilindro pode ser tratado como placa vertical porque $D/L=0{,}78\ge35/Gr^{1/4}=0{,}44$.
4. **Radiação:** a superfície também troca calor com as paredes do ambiente por radiação. Linearizando $\varepsilon\sigma(T_s^4-T_{viz}^4)$, ela vira um "$h$" que se soma ao convectivo:
   $$h_{rad}=\varepsilon\sigma(T_s^2+T_{viz}^2)(T_s+T_{viz})\approx4\varepsilon\sigma T^3\approx5{,}3\ \mathrm{W/(m^2K)}\quad(\varepsilon=0{,}9).$$
5. **Total:** $h\approx7{,}5$ W/(m²K), dos quais **71% são radiação**. O projeto adotou 8 W/(m²K).

### Por que foi preciso calcular, e não apenas enunciar
- **Ninguém fornece $h$ para um botijão.** Num exercício, $h$ vem no enunciado. Num problema real, é preciso mostrar que o valor usado é fisicamente plausível, e é isso que o Passo 0 faz.
- **$h$ comanda todos os resultados.** Ele define:
  - o Biot, e portanto qual regime vale;
  - a constante de tempo $\tau=C/(hA)$;
  - a queda de equilíbrio $\Delta T_{eq}=\dot m h_{fg}/(hA)$, que é a ponte entre temperatura e consumo.

  Um $h$ errado em 20% erra o consumo estimado em 20%.
- **$h$ é a incógnita do problema inverso** (Seção 6 do notebook). Para identificar $h$ com a PINN, é preciso saber em que faixa ele deveria estar.
- **$h$ não é constante:** $h_{conv}\propto\Delta T^{1/4}$ e $h_{rad}\propto T^3$ (figura abaixo). Isso justifica a proposta de continuidade $h=h(T_s)$, na Seção 10.1 do notebook.

![](figuras/p0_coeficiente_h.png)

### Onde $h$ entra no projeto
| Lugar | Forma |
|---|---|
| Condição de contorno externa (Eq. 2) | $-k\,\partial T/\partial x\big|_{e}=h(T_s-T_\infty)$ |
| Grupos adimensionais | $Bi=he/k$; na separação de escalas, $\lambda=h/h_{nom}$ |
| Capacitância global | $\tau=C/(hA)$, $\Delta T_{eq}=\dot m h_{fg}/(hA)$ |
| Problema inverso | $\lambda$ é a variável treinável |
| Estimativa de consumo | $\dot m = hA\,\Delta T/h_{fg}$ (sensibilidade de 0,062 kg/h por K) |

---

## O coeficiente global $U$

### De onde vem
O calor que sai do líquido atravessa **duas resistências em série**: a condução na parede, $e/k$, e a convecção no ar, $1/h$ (por área). É o mesmo raciocínio da parede composta da Aula 03-P1, em que $T_2=T_\infty+q''/h$ e $T_1=T_2+q''L_B/k_B$. Somando as quedas:
$$T_l-T_\infty=q''\left(\frac{e}{k}+\frac1h\right)\quad\Rightarrow\quad q''=U\,(T_l-T_\infty),\qquad U=\left(\frac1h+\frac ek\right)^{-1}.$$
A razão entre as duas resistências é o próprio Biot: $(e/k)/(1/h)=he/k=Bi$. Por isso, no compósito, a queda na parede (0,48 K) dividida pela queda no ar (2,98 K) dá 0,16.

### Para que serve
A capacitância global da aula supõe que **toda a resistência está no ar** ($Bi\to0$). Trocando $h$ por $U$, ela passa a "enxergar" a parede como uma resistência a mais, mas sem capacidade térmica própria (parede em regime quase permanente). No compósito, isso reduz o erro de 0,40 K para **0,018 K**. O que sobra vem da **capacidade distribuída** da parede (7,8 kJ/K contra 35 kJ/K do líquido), que $U$ não representa.

### Por que, mesmo assim, o modelo distribuído
$U$ funciona **porque já sabemos a resposta** (a referência distribuída). Além disso:
- o erro com $U$ também cresce com Bi (10% em Bi = 2; ver Passo 4);
- a aproximação ignora o transitório da própria parede;
- ela não dá o perfil na espessura, que é o que o sensor de superfície mede.

---

## Passo 1 — Resolver o botijão só com os elementos da aula

### A condição de contorno da face interna, comparada com as da aula
| Condição | Equação em $x=0$ | Significado | Onde aparece |
|---|---|---|---|
| Dirichlet | $T=T_s$ | temperatura imposta (reservatório infinito) | Aulas 03-P1, 07, 08 |
| Neumann / simetria | $\partial T/\partial x=0$ | face isolada, sem fluxo | Aula 03-P3 (centro da placa) |
| Robin (convectiva) | $-k\,\partial T/\partial x=h(T-T_\infty)$ | troca com um fluido de temperatura fixa | Aula 03, face externa |
| **Capacitiva (projeto)** | $\dfrac{C_l}{A}\dfrac{dT}{dt}=k\dfrac{\partial T}{\partial x}-\dfrac{\dot m h_{fg}}{A}$ | **reservatório finito** que acumula energia e tem um sumidouro | **Eq. 3, nova** |

**Como ler a equação nova:** ela é a **capacitância global da Aula 03 aplicada ao líquido**. Na aula: $\rho VC\,dT/dt=-hA_s(T-T_\infty)$, ou seja, a energia acumulada é igual ao calor que entra. Aqui:
- o "corpo" é o GLP, de capacidade $C_l$;
- o calor que entra vem da parede, $kA\,\partial T/\partial x$, e não do ar;
- há uma saída extra, a evaporação $\dot m h_{fg}$.

**Ela contém as condições da aula como casos-limite:**
- $C_l\to\infty$ (líquido infinito): $dT/dt\to0$, a face fica a temperatura fixa (**Dirichlet**);
- $C_l\to0$ e $\dot m=0$: $\partial T/\partial x=0$ (**simetria**, a da Aula 03-P3);
- $C_l\to0$ com $\dot m\ne0$: fluxo imposto, $k\,\partial T/\partial x=\dot m h_{fg}/A$ (**Neumann**).

O botijão fica **entre** esses casos: o líquido é grande, mas não infinito, e perde energia.

### Tentativa A — capacitância global da aula
A fórmula da aula é $\theta/\theta_0=e^{-t/\tau}$, com $\theta_0=T_0-T_\infty$. O botijão começa em equilíbrio com o ar ($T_0=T_\infty$), então $\theta_0=0$ e $T(t)=T_\infty$ **para sempre**. A fórmula não tem termo de fonte: ela só descreve um corpo indo ao encontro do ambiente, e não um corpo sendo esfriado por dentro. **Erro: 100% da queda (3,46 K em 6 h no compósito).**

### Tentativa B — geração negativa com face adiabática
Usando os elementos das Aulas 03-P1, 03-P3 e 08:
- a evaporação vira uma **geração volumétrica negativa** na parede, $\dot q=-\dot m h_{fg}/(Ae)$;
- a face interna fica **adiabática**, como no centro da placa da Aula 03-P3;
- o método é o da aula, **Euler explícito com $Fo=0{,}2$**.

Isso roda: 800 mil passos, 4 s no compósito. **Mas o líquido não está no modelo.** A única massa que esfria é a parede, então a constante de tempo vira a da parede, $\tau=C_w/(hA)=0{,}38$ h, e não a do conjunto, $(C_l+C_w)/(hA)=2{,}07$ h. **É uma dinâmica 5,5 vezes rápida demais.**

| | Modelo B (aula) | Correto |
|---|---|---|
| $\tau$ | 0,38 h | 2,07 h |
| $T$ em 30 min | 22,50 °C | 24,28 °C |
| erro máximo | **1,94 K** (em $t=0{,}8$ h) | — |
| $T$ em 6 h | 21,51 °C | 21,54 °C |

**Detalhe traiçoeiro:** o estado final quase coincide, porque o equilíbrio $\Delta T_{eq}=\dot m h_{fg}/(hA)$ não depende da capacidade. **Quem olhar só o resultado final acha que o modelo B está certo.** O erro está na dinâmica, justamente a parte que o sensor mede durante o consumo.

### Correção
O líquido entra como **condição de contorno com capacidade** (tabela acima). Para provar que o problema era o **modelo** e não o **método**, o modelo correto também foi resolvido com o Euler explícito da aula (viável no compósito). A diferença para o implícito é de **1,9·10⁻⁴ K**.

![](figuras/p1_modelo_da_aula.png)

---

## Passo 2 — Euler explícito × Euler implícito

### A ideia, graficamente
As duas versões de Euler avançam um passo usando uma inclinação $dT/dt$. A diferença é **qual** inclinação:
- **explícito:** usa a inclinação **no início** do passo, já conhecida. $T^{n+1}=T^n+\Delta t\,f(T^n)$. É uma conta direta.
- **implícito:** usa a inclinação **no fim** do passo, no ponto que ainda vai ser calculado. $T^{n+1}=T^n+\Delta t\,f(T^{n+1})$. A incógnita aparece dos dois lados, então é preciso **resolver um sistema** a cada passo. Aqui ele é tridiagonal e custa quase nada.

No problema-modelo $dy/dt=-\lambda y$:
$$\text{explícito: } y^{n+1}=(1-\lambda\Delta t)\,y^n,\qquad\text{implícito: } y^{n+1}=\frac{y^n}{1+\lambda\Delta t}.$$
- O fator do explícito, $|1-\lambda\Delta t|$, **passa de 1 quando $\lambda\Delta t>2$**. A cada passo o erro é multiplicado por um número maior que 1, e a solução oscila com sinal trocado e explode.
- O fator do implícito, $1/(1+\lambda\Delta t)$, é **sempre menor que 1**: estável com qualquer $\Delta t$.

![](figuras/p2a_ideia_euler.png)

### Por que isso importa no aço: rigidez
O sistema discreto da parede tem 41 modos, cada um decaindo com sua própria escala de tempo $1/\lambda$ (figura abaixo, à esquerda):

| | modo mais lento (o botijão) | modo mais rápido (a parede) | razão (rigidez) |
|---|---|---|---|
| Aço | 2,0 h | 8·10⁻⁵ s | **9·10⁷** |
| Compósito | 2,3 h | 3·10⁻² s | 2,5·10⁵ |

O explícito precisa de $\lambda_{max}\Delta t\le2$ para **todos** os modos, inclusive o mais rápido, que morre em microssegundos e não interessa a ninguém. Isso dá $\Delta t\le1{,}6\times10^{-4}$ s no aço, que é o famoso $Fo=\alpha\Delta t/\Delta x^2\le0{,}5$, ou **1,3·10⁸ passos** para 6 h. A aula usou $Fo=0{,}2$ sem precisar enunciar o limite, porque no exemplo da aula ele não incomodava.

**Demonstração real** (figura do meio): no aço, com $\Delta t=0{,}98\,\Delta t_{crit}$ a solução é estável; com $\Delta t=1{,}02\,\Delta t_{crit}$ (apenas 2% acima), ela **explode no passo 803**, em 0,13 s simulados.

### O implícito
Com $\Delta t=2$ s ($Fo\approx6000$), ele roda as 6 h em 0,2 s. É de **1ª ordem**: o erro cai na proporção de $\Delta t$ (figura à direita, $\Delta t$ de 0,5 a 60 s). Com 2 s, o erro é de 1,4·10⁻⁴ K.

**Por que não Crank–Nicolson (2ª ordem)?** Para $\lambda\Delta t$ grande, o fator de Crank–Nicolson tende a $-1$. Os modos rápidos da parede não amortecem: eles oscilam com sinal trocado a cada passo. O Euler implícito os **amortece** (fator → 0), que é o comportamento físico. Num problema rígido, essa propriedade (chamada L-estabilidade) importa mais que a ordem.

![](figuras/p2b_rigidez_e_estabilidade.png)

---

## Passo 3 — Como validar a referência

Sem gabarito, a referência é testada por caminhos que **não compartilham as mesmas hipóteses numéricas**:

| Teste | O que verifica | Resultado |
|---|---|---|
| Método das linhas + BDF (malha 2,5× mais fina, integrador adaptativo) | discretização no tempo e no espaço | 1,6·10⁻⁴ K |
| Série de autofunções (solução **analítica**, `verificacao/`) | o modelo matemático inteiro | 1,6·10⁻⁴ K |
| Balanço global de energia, $\Delta E=Q_{ar}-Q_{evap}$ | conservação (sinais, áreas, unidades) | 1,4·10⁻⁴ relativo (limitado pela integração por trapézio) |
| Limite $\dot m=0$ | não há fonte, então nada acontece | $\|T-T_\infty\|<10^{-9}$ K |
| Limite $h=0$ | sem o ar, a queda é linear, $dT/dt=-\dot m h_{fg}/C$ | 1,2·10⁻⁵ K da reta |
| Janela longa (40 h) | equilíbrio $\Delta T_{eq}=\dot m h_{fg}/(hA)$ | 3,2325 K contra 3,2311 K |
| Convergência em malha ($N$ = 11 a 161) | resolução espacial | T_GLP muda menos de 10⁻⁵ K |
| Convergência em $\Delta t$ (Passo 2) | resolução temporal | 1ª ordem, como esperado |

Os 1,6·10⁻⁴ K de diferença para o BDF e para a série são o próprio erro temporal do Euler implícito com $\Delta t=2$ s, o mesmo número do Passo 2.

![](figuras/p3_validacao.png)

---

## Passo 4 — Capacitância global: o resultado "bonito" e o resultado "feio"

### O bonito
Na série analítica, quando $Bi\to0$, o primeiro autovalor satisfaz $\beta_1^2\approx Bi/(1+r)$, e o primeiro modo **é** a capacitância global. No aço ($Bi=4{,}4\times10^{-4}$), ela erra **0,034%** da queda (0,001 K).

### O feio
Varrendo o Biot (mudando só $k$ numa parede de 6 mm) e medindo o erro da capacitância global na temperatura do GLP:

| $Bi$ | erro com $h$ | erro com $U$ | erro de $\beta_1^2\approx Bi/(1+r)$ |
|---|---|---|---|
| 0,001 | 0,08% | 0,01% | 0,08% |
| 0,01 | ~0,8% | 0,05% | ~0,8% |
| 0,09 | 7,0% | 0,56% | 7,3% |
| **0,14** | **10,8%** | 0,87% | 11,4% |
| 0,33 | 25% | 2,1% | 28% |
| 1,3 | 76% | 7,2% | 109% |
| 2,0 | 102% | 11% | 172% |

- **O erro cresce proporcionalmente ao Biot**: a reta no gráfico log-log tem inclinação 1. Isso é esperado, porque a queda dentro da parede é $Bi$ vezes a queda no ar.
- O critério "$Bi<0{,}1$" da aula corresponde a **~7% de erro**. Não é um muro: é o ponto em que o erro deixa de ser desprezível.
- **No compósito real ($Bi=0{,}16$), o erro é de 0,40 K, ou 12,5% da queda.** Para a aplicação, isso equivale a errar o consumo em ~12%.
- A aproximação do 1º autovalor, que sustenta o resultado "bonito", **quebra junto**: em $Bi=0{,}16$ ela já erra mais de 10%.

**É esse resultado que justifica a mudança:** com $Bi>0{,}1$, a ferramenta da aula deixa de ser confiável, e o modelo distribuído (EDP na parede + condição capacitiva) se torna necessário.

![](figuras/p4_capacitancia_global_biot.png)

---

## Passo 5 — PINN: a armadilha da perda baixa

### A tentativa da aula
Seguindo as Aulas 07 e 08: uma rede com uma saída, $\theta=s\,N(\xi,s)$, e as equações adimensionais escritas diretamente:
$$\underbrace{\frac{1}{Fo_f}\frac{\partial\theta}{\partial s}-\frac{\partial^2\theta}{\partial\xi^2}}_{\text{EDP}},\qquad
\underbrace{\frac{\partial\theta}{\partial\xi}\Big|_1+Bi\,\theta}_{\text{face externa}},\qquad
\underbrace{\frac{1}{\Gamma}\Big(\frac{d\theta_l}{ds}+Q\Big)-\frac{\partial\theta}{\partial\xi}\Big|_0}_{\text{face interna}}.$$
A rede, os pontos e o treino são os mesmos do caso que funciona: 3×32 com tanh, 1000 + 200 pontos, Adam 4000 + L-BFGS 3000.

### O que acontece
| Caso | MAE [K] | erro máx. [K] | perda final | tempo |
|---|---|---|---|---|
| ingênua — **aço** | **0,662** | 1,025 | **2,3·10⁻⁸** | 86 s |
| ingênua — compósito (controle) | 0,0015 | 0,014 | 3,5·10⁻⁸ | 84 s |
| separação de escalas — **aço** | **0,0063** | 0,034 | **1,3·10⁻⁶** | 153 s |

(Os números reproduzem exatamente os do notebook, com a mesma semente, 1234.)

- **A PINN errada termina com a menor perda.** A ingênua no aço chega a 2,3·10⁻⁸; a correta, com escalas, a 1,3·10⁻⁶, **54 vezes maior**. Quem escolhesse "o modelo de menor perda" escolheria o errado.
- **A forma do erro:** a PINN ingênua desenha uma **reta** de 25 °C até ~21,9 °C (figura, à esquerda). Ela acerta o ponto final e erra todo o caminho, em até 1 K no meio da janela. É a mesma armadilha do modelo B do Passo 1: **olhar só o resultado final esconde o erro na dinâmica**.
- **A mesma PINN ingênua acerta no compósito.** O código está certo, e o defeito aparece só quando os coeficientes são extremos.

### Por que a perda baixa não garante a solução certa

**1. A perda é um número absoluto, e os termos físicos do aço são minúsculos.** Na escala da formulação ingênua:
- a face externa pede $\partial\theta/\partial\xi=-Bi\,\theta\approx-4\times10^{-4}\,\theta$;
- a face interna pede $\partial\theta/\partial\xi=(d\theta_l/ds+Q)/\Gamma$, com $\Gamma\approx8\times10^3$;
- a EDP pede $\partial^2\theta/\partial\xi^2=(\partial\theta/\partial s)/Fo_f$, com $Fo_f\approx4\times10^4$.

Todos os termos que carregam física são da ordem de $10^{-4}$. O quadrado deles, que é o que entra na perda, é da ordem de $10^{-8}$. Uma perda de $10^{-7}$ **parece pequena, mas é do tamanho da própria física**.

**2. Teste decisivo, sem treinar nada:** calculamos a perda nas duas formulações para dois campos **conhecidos**:
- a solução exata (referência);
- uma solução **absurda**, em que o ar **não repõe calor nenhum** ($h=0$). Nela a queda em 6 h é de **9,6 K** em vez de **3,1 K**: é três vezes mais fria.

| Campo | queda em 6 h | perda **ingênua** | perda **com escalas** |
|---|---|---|---|
| solução exata | 3,07 K | ~4·10⁻¹⁶ | ~2·10⁻⁸ |
| solução absurda (sem ar) | 9,61 K | **5,8·10⁻⁷** | **1,9** |

(A perda da solução exata não é zero só por causa das derivadas numéricas sobre a grade. O que importa é a comparação entre as linhas.)

Na formulação ingênua, **apagar o ar inteiro custa 5,8·10⁻⁷ de perda**, menos que o ruído de um treinamento típico. A perda simplesmente não "vê" a convecção, que é justamente o termo que limita o resfriamento. O otimizador pode trocar a física da face externa por um pequeno ganho em outro termo e ainda terminar com perda baixíssima. Na formulação com separação de escalas, a mesma solução absurda custa **1,9**, cerca de **3 milhões de vezes mais**, e o otimizador não consegue escondê-la.

A solução que a PINN ingênua encontrou (a reta, com 0,66 K de erro) tem perda de 2,3·10⁻⁸. A diferença entre ela e a solução certa é da ordem de **10⁻⁸**. Para o otimizador, as duas são praticamente iguais: não existe gradiente que o empurre para a resposta física.

**3. De onde vem a diferença:** a separação de escalas escreve $\theta=\theta_l(s)+\delta\,\varphi(\xi,s)$, com $\delta=h_{nom}e/k$, e divide cada equação pelo seu tamanho natural. Assim:
- a condição externa vira $\partial\varphi/\partial\xi+\lambda\,\theta=0$, com $\lambda\approx0{,}8$: o termo do ar passa a ser de **ordem 1**;
- os coeficientes passam de $10^4$ para a faixa de 4 a 23;
- todos os termos da perda têm o mesmo "peso físico", e errar a física custa caro em qualquer um deles.

**4. O controle prova que não é bug:** a **mesma** PINN ingênua no **compósito**, onde $Fo_f=100$, $\Gamma=22$ e $Bi=0{,}16$ (nada muito pequeno nem muito grande), acerta. O defeito é a **rigidez** do aço, não o código.

**5. Conclusão para a banca:**
- **perda baixa ≠ solução certa**;
- a perda só é confiável quando os termos que carregam a física têm **ordem 1**;
- e sempre deve haver uma **referência independente** (Passos 2 a 4) para conferir.

Na literatura, esse problema é estudado como desequilíbrio de gradientes entre termos da perda (Wang, Teng e Perdikaris, 2021) e como modos de falha das PINNs em coeficientes extremos (Krishnapriyan et al., 2021).

![](figuras/p5_pinn_ingenua_vs_escalas.png)

---

## Outras formas de validar (resumo)

1. **Método numérico independente** (BDF, malha diferente) → Passo 3.
2. **Solução analítica** (série de autofunções) → `verificacao/`.
3. **Leis de conservação** (balanço global de energia) → Passo 3.
4. **Casos-limite** com resposta conhecida ($\dot m=0$, $h=0$, $t\to\infty$, $Bi\to0$) → Passos 3 e 4.
5. **Convergência** em malha e em $\Delta t$, com a ordem esperada → Passos 2 e 3.
6. **Mesmo modelo, métodos diferentes** (explícito × implícito) → Passo 1.
7. **Para PINNs:**
   - comparar com uma referência independente, e nunca confiar só na perda;
   - avaliar a perda em campos conhecidos (certo e absurdo);
   - fazer um caso-controle não rígido;
   - repetir com outra semente (notebook, Seção 7).
8. **Plausibilidade física dos parâmetros:** $h$ pela física (Passo 0); $h_{fg}$ e $c_p$ conferidos com CoolProp e Clapeyron (`verificacao/`).

## Pergunta frequente: "então a solução de Blasius não funciona?"

**Funciona.** O problema de Blasius **não é rígido**: as escalas da camada-limite são parecidas entre si, e o RK45 do `solve_ivp` é a ferramenta certa para ele. A observação deste trabalho é outra. O RK45, que é **explícito**, teria a mesma limitação de estabilidade do Euler explícito **se fosse aplicado à parede de aço**, porque a restrição vem do modo mais rápido do sistema. Por isso a verificação independente usa o BDF, um integrador **implícito**, feito para problemas rígidos. Cada ferramenta da aula está certa para o problema da aula. O botijão de aço é que tem uma característica (rigidez de 10⁸) que os exemplos não tinham.
