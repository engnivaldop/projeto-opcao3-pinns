# Medidor virtual de consumo de GLP por temperatura de parede: motivação e raciocínio

> **Para quem for usar este documento em outra conversa:** este texto reúne a motivação do autor e todo o raciocínio construído durante o desenvolvimento do Projeto Opção 3 (UFABC, disciplina *Tópicos Especiais de Energia – Transferência de Calor utilizando PINNs*, 3º quadrimestre de 2026). Ele serve de base para redigir um artigo. A Seção 9 indica o grau de confiança de cada número: o que foi simulado no notebook, o que é estimativa de ordem de grandeza e o que ainda precisa ser confirmado.
>
> Arquivos de referência no repositório:
> - `Projeto_Opcao3_Botijao_P13_executado.ipynb`: notebook com resultados; a Seção 10 detalha a continuidade.
> - `fig01` … `fig07`: figuras.

---

## 1. Motivação

Medir o consumo de GLP em residências e comércios é caro por causa da natureza da tecnologia de medição de vazão. Medidores mássicos (por exemplo, Coriolis) e medidores dedicados têm custo incompatível com o uso doméstico e comercial disperso, sobretudo no caso dos recipientes transportáveis (P13, P45, P190).

A alternativa óbvia, a **balança com célula de carga**, é uma armadilha para recipientes transportáveis. Na prática não é possível educar o consumidor a manusear a balança com cuidado. Os impactos frequentes na troca do botijão danificam a célula de carga e agravam os problemas de calibração, o que torna a tecnologia inviável no longo prazo.

**Ideia central do autor:** se o comportamento térmico do GLP no recipiente for mapeado em condições diversas, os valores correspondentes podem ser projetados em uma **matriz** (mapa). O sistema em campo não precisaria resolver a física em tempo real. Bastaria comparar as leituras de sensores de temperatura, baratos, com o mapa para obter a vazão e o consumo. O resultado seria um sistema **especializado e muito mais barato que um medidor**, sem partes móveis e sem contato com o fluxo de gás.

O aprofundamento da pesquisa consiste em incorporar, uma de cada vez, as demais variáveis comportamentais que afetam essa relação, validando a aplicabilidade do sistema a cada passo.

## 2. Fundamento físico

A evaporação do GLP líquido retira calor latente do recipiente. O botijão esfria e o ambiente repõe energia pela parede. O balanço de energia liga diretamente o consumo à temperatura:

$$
\dot m(t) = \frac{hA\,(T_\infty - T) - C\,\dfrac{dT}{dt}}{h_{fg}}
$$

Em regime permanente, a queda de temperatura é proporcional ao consumo:

$$
\Delta T_{eq} = \frac{\dot m\,h_{fg}}{hA}.
$$

Para o P13 de aço com 0,20 kg/h (um queimador doméstico), $\Delta T_{eq}\approx3{,}2$ K e a constante de tempo é $\tau = C/(hA) \approx 2$ h, dominada pela capacidade térmica do líquido.

**Enquadramento correto da proposta:** isso é um *soft sensor* (medidor virtual). Um modelo caro é usado **offline** para gerar o mapa e identificar parâmetros. O dispositivo embarcado **barato** apenas consulta o mapa. A economia não vem de evitar cálculo, que é trivial num microcontrolador. Ela vem de **substituir o hardware de medição de vazão por sensores de temperatura**. A matriz se justifica quando as variáveis adicionais tornam a relação não linear e custosa de avaliar.

## 3. O que o Projeto Opção 3 já demonstrou (dados sintéticos)

**Modelo:**
- condução 1D transiente na parede de um P13;
- convecção externa com o ar ($h\approx8$ W/(m²K));
- face interna acoplada ao GLP líquido, tratado como reservatório térmico com sumidouro $\dot m h_{fg}$;
- dois materiais, que produzem dois regimes de Biot.

| Material | Espessura | $k$ [W/(m K)] | $Bi$ | Regime |
|---|---|---|---|---|
| Aço carbono | 2,5 mm | 45 | ≈ 4·10⁻⁴ | capacitância global válida |
| Compósito (PEAD + fibra de vidro) | 6 mm | 0,30 | ≈ 0,16 | gradiente na espessura relevante |

**Resultados principais:**

| Caso | Resultado |
|---|---|
| Referência | diferenças finitas implícitas (Euler explícito exigiria ~27 milhões de passos no aço: problema rígido) |
| PINN direta com separação de escalas, $\theta=\theta_l(s)+\delta\,\varphi(\xi,s)$ | MAE ≈ 0,006 K (aço) e 0,005 K (compósito) |
| PINN ingênua (sem separação de escalas) | MAE ≈ 0,66 K: perda baixa com temperatura errada |
| PINN inversa para $h$ (1 sensor de superfície, 24 leituras, ruído 0,05 K) | erro ≈ 0,3%; com 6 leituras, ≈ 2,1% |
| **Bônus, $\dot m$ a partir de 1 sensor (aço, $h$ calibrado), 6 h e 24 leituras** | **erro 0,08%** |
| Idem, janela de 1 h | erro 1,6% |
| Idem, viés de +0,2 K no sensor | **erro 6,8%**: o viés é o ponto crítico, pois não diminui com mais leituras |

**Conclusão do projeto sobre o papel da PINN:**
- No aço ($Bi\ll0{,}1$), a capacitância global resolve o problema direto com fórmula fechada.
- A vantagem da PINN está nos **problemas inversos**: identificar $h$, $\dot m$ e outros parâmetros diretamente dos dados de sensores.
- Ela também serve para **comprimir o mapa**. Uma PINN paramétrica com entradas $(x,t,\dot m,h,z_l,T_\infty,\dots)$ é uma "matriz" contínua com alguns milhares de parâmetros. Uma tabela com 6 variáveis e 20 pontos em cada uma teria ~6,4·10⁷ células.

## 4. Desafios identificados e como o raciocínio os resolve

### 4.1 Identificabilidade: $\dot m$, $h$ e $C$

Em equilíbrio, só a razão $\dot m/h$ é observável. Em campo, $h$ e $C$ (nível do recipiente) também são desconhecidos. As respostas construídas:

- **Abrigos sem vento.** No uso comercial, os tanques ficam em abrigos, o que reduz muito a ação do vento. $h$ deixa de ser aleatório e passa a seguir correlações de convecção natural e radiação (ver 4.2).
- **O consumo intermitente quebra a ambiguidade.** O consumo residencial se concentra em poucos eventos (almoço, um café eventual). Após cada uso, a recuperação segue $C\,dT/dt = hA(T_\infty-T)$, uma exponencial que mede $hA/C$ **sem depender de $\dot m$**.
- **Consumidores atípicos.** Quem tem consumo contínuo e elevado distorce a amostragem e oferece menos janelas de recuperação. Esse grupo pode ser tratado como categoria comercial à parte, com ofertas específicas.

### 4.2 O coeficiente $h$ é quase todo previsível

Sem vento, $h = h_{conv}(\Delta T) + h_{rad}(T_s)$. Para o P13 (cilindro vertical, $L\approx0{,}5$ m, $\Delta T\approx3$ K):

- **Convecção natural:** $Ra\approx3{,}5\cdot10^7$ (laminar). Churchill–Chu dá $Nu\approx40$, logo $h_{conv}\approx2{,}1$ W/(m²K), com $h_{conv}\propto\Delta T^{1/4}$.
- **Radiação:** $h_{rad}=\varepsilon\sigma(T_s^2+T_{viz}^2)(T_s+T_{viz})\approx4\varepsilon\sigma T^3\approx5{,}4$ W/(m²K) para $\varepsilon\approx0{,}9$, com variação de ~±10% entre 15 e 35 °C.
- **Total:** ≈ 7,5 W/(m²K), coerente com o valor do notebook. **Cerca de 70% de $h$ é radiação.**

Consequências:
- As dependências de $h$ com $\Delta T$ e $T$ são conhecidas e calculáveis a partir das temperaturas medidas.
- **Os botijões têm cor padronizada e são repintados a cada reenvase.** A emissividade pode ser determinada **uma vez por tipo de recipiente**, e não por instalação. Isso elimina a principal variável de $h$.
- A temperatura das superfícies vizinhas importa. Em **baterias de cilindros** (P45/P190 em abrigos), os vizinhos igualmente frios bloqueiam parte da radiação, e o fator de forma entra em $h_{rad}$.

### 4.3 Viés do sensor e auto-zero

Um viés de 0,2 K equivale a ~0,012 kg/h. Integrado 24 h/dia, isso gera um consumo fantasma de ~9 kg/mês, quase um P13. O padrão de uso intermitente fornece longos períodos sem consumo em que $T\to T_\infty$. Nesses períodos o viés entre o sensor da parede e o sensor do ar pode ser medido e removido (**auto-zero**). Como o que importa é a diferença entre sensores, a calibração relativa vale mais que a exatidão absoluta.

O auto-zero deve ser feito **por ajuste do modelo com $\dot m = 0$**, e não pela simples comparação $T_s \approx T_\infty$. Dois efeitos impedem essa comparação direta:
- **Recuperação incompleta:** com $\tau\approx2$ h, após 8 h sem uso ainda resta $e^{-4}\approx1{,}8\%$ do desvio inicial.
- **Atraso térmico:** o ar esfria de madrugada e o líquido acompanha com atraso de aproximadamente $\dot T_\infty\,\tau$. Com 0,5 K/h, isso dá ~1 K, bem acima do viés que se quer medir.

No ajuste, mantém-se o termo $C\,dT/dt$ do balanço e o viés é o resíduo constante entre o sensor e o modelo. Com o zero diário, o consumo fantasma passa a depender só da precisão de cada zero. A deriva do sensor de um dia para o outro é desprezível.

| Situação | Viés efetivo | Consumo fantasma |
|---|---|---|
| Sem correção | 0,2 K | ~9 kg/mês |
| Auto-zero diário com precisão de 0,02 K | 0,02 K | ~0,9 kg/mês |
| Auto-zero diário com precisão de 0,005 K | 0,005 K | ~0,2 kg/mês |

O resíduo que sobrar é limitado pelas âncoras absolutas de massa da Seção 6 (nível e $C$).

### 4.4 Radiação solar

A recomendação de manter o recipiente **à sombra** (já usual por segurança) elimina o maior distúrbio. Restam efeitos lentos (horas): radiação difusa, superfícies do abrigo aquecidas e ciclo diário do ar. Um sensor de referência protegido permite incorporá-los ao modelo.

### 4.5 Consumo acumulado é mais robusto que vazão instantânea

Integrando o balanço numa janela, o termo $C\,dT/dt$ contribui apenas com $C\,\Delta T$ entre o início e o fim. O total consumido, que é o que interessa para avisar quando trocar o botijão, é menos sensível ao ruído que a vazão instantânea.

## 5. Estimativa do nível do líquido

Uma **tira vertical de sensores de temperatura** colada à parede pode estimar o nível. Por dentro, a parede molhada pelo líquido troca calor muito melhor (centenas de W/(m²K)) que a parede em contato com o vapor (poucos W/(m²K)).

- **Excitação passiva (preferível):** a região molhada acompanha o líquido ($\tau\approx2$ h) e a região do vapor acompanha o ar ($\rho c e/h\approx20$ min). A rampa matinal da temperatura do ar, de 1 a 2 K/h, já gera alguns kelvin de contraste, **sem aquecedor**.
- **Excitação ativa (alternativa):** um pulso de aquecimento local de **~0,3 W por 5 a 10 min** (100 a 200 J) produz ~0,5 K de contraste:

  | Região | Aquecimento | Constante de tempo |
  |---|---|---|
  | Molhada | ~2,1–2,8 K/W | ~0,5–1,5 min |
  | Vapor | ~4,3 K/W | ~12 min |

- **Restrição de segurança:** a instalação é **área classificada** (gases do grupo IIA), então o circuito precisa ser **intrinsecamente seguro (Ex ia)**.
  - A elevação de poucos kelvin fica muito abaixo da classe T4 (135 °C) e da autoignição do propano e do butano.
  - A dificuldade de certificação costuma estar na energia armazenada (bateria, capacitores), e não no aquecedor.
  - A certificação INMETRO é obrigatória para equipamentos Ex.
- **Limitação no aço:** a condução axial espalha o degrau por $\sqrt{ke/h}\approx10$ cm, o que dá uma resolução direta de poucas faixas de nível. No compósito o espalhamento é de ~1 cm. Ajustar um modelo ao perfil completo (PINN 2D axissimétrica com o nível $z_l$ como incógnita) pode recuperar resolução.
- **Escolha de sensor:** NTCs ou sensores digitais em circuito flexível. Termopares geram ~40 µV/K e exigem compensação de junta fria. Como interessa a diferença entre segmentos, o viés comum se cancela.

## 6. Calibração diária e tendência (fusão de estimativas)

Com registro contínuo de dados (datalog), a massa no recipiente tem **três estimativas independentes**:

| Estimativa | Origem | Frequência | Forte | Fraco |
|---|---|---|---|---|
| Consumo integrado | balanço de energia no uso | contínua | resolução fina | acumula erro |
| Nível | contraste térmico na rampa matinal | ~1/dia | absoluta | grosseira no aço |
| Capacidade térmica $C$ | $\tau=C/(hA)$ na recuperação | a cada uso | absoluta, sem sensor extra | depende de $h$ |

**$C$ é dominada pelo líquido.** Com o P13 cheio, ≈ 32 kJ/K vêm do GLP e ≈ 6,7 kJ/K da parede ($\tau\approx2$ h). Com 2 kg restantes, $C\approx12$ kJ/K ($\tau\approx0{,}6$ h). Como $\varepsilon$ é fixo por tipo de recipiente, cada recuperação mede a massa restante.

**Fusão:**
1. Nível e $C$ fornecem âncoras absolutas.
2. O consumo integrado preenche o intervalo entre elas.
3. Um filtro de Kalman (ou complementar) combina as duas informações.
4. Divergências sistemáticas entre âncoras e consumo integrado indicam viés ou erro em $h$ e disparam **autocalibração**.
5. A regressão da massa ao longo dos dias dá o consumo médio e a **data prevista de esvaziamento**.

**Limitações:**
- **Resolução:** 1 kg ≈ 2 cm de altura no P13 (ordem de grandeza), e 0,3 kg/dia baixa o nível menos de 1 cm. O nível contribui na escala de semanas, e $C$ e o consumo na escala diária.
- **Geometria:** a relação massa–altura não é linear (fundos abaulados) e exige curva por modelo de recipiente.
- **Lacunas:** dias sem rampa ou sem uso não geram âncora.
- **Troca do recipiente:** aparece como salto simultâneo de $C$ e do nível, o que permite detectar o reenvase.
- **Consumo atípico:** consumo sem padrão (por exemplo, de madrugada) pode indicar vazamento ou uso irregular. A sensibilidade ainda não foi avaliada.

## 7. Condensação e gelo: de problema a diagnóstico

Com consumo alto em clima úmido, a parede cai abaixo do ponto de orvalho (o botijão "sua"). Em vazões maiores, forma gelo. O calor latente faz o $h$ aparente saltar. **Na visão do autor, isso é uma solução, não um problema.** Esse regime indica que a vaporização natural está no limite e que a instalação pode estar **subdimensionada** ou precisar de adaptações (mais cilindros, vaporizador). A identificação remota dispensa visitas de acompanhamento ao cliente.

**Como identificar o regime:**
- Com um sensor de umidade do ar, calcula-se o ponto de orvalho (fórmula de Magnus). O regime começa quando $T_s<T_{orvalho}$, e há gelo quando $T_s<0$ °C.
- Confirmação: salto do $h$ aparente identificado pelo modelo.
- Consequência operacional: a pressão de vapor reconstruída (Antoine) pode ser comparada com a pressão mínima de entrada do regulador.

## 8. Agenda de pesquisa (continuidade)

**Princípio metodológico:** investigar **uma variável por vez** em relação ao caso-base, como nos estudos comparativos do projeto. Para cada variável, perguntar:
1. **Sensibilidade:** quanto ela altera o consumo estimado?
2. **Identificabilidade:** é possível estimá-la sem confundir com $\dot m$?
3. **Aplicabilidade:** o erro no consumo acumulado é aceitável?

| Etapa | Variável | Depende de |
|---|---|---|
| 1 | $h(T_s)$ com $\varepsilon$ por tipo de recipiente | — |
| 2 | Consumo intermitente $\dot m(t)$, recuperação e auto-zero | 1 |
| 3 | Ambiente radiativo e ciclo diário | 1 |
| 4 | Nível do líquido e $C$ variável (tira de sensores; passivo antes de ativo) | 2 |
| 5 | Composição do GLP (propano/butano; muda ao esvaziar) | 2 |
| 6 | Condensação e gelo como diagnóstico | 1, 2 |
| 7 | Fusão das estimativas de massa e tendência | 2, 4 |
| 8 | Mapa embarcado (PINN paramétrica) e validação em bancada com balança de referência | todas |

A balança é adequada como **referência de laboratório**, embora seja inviável como produto em campo.

## 9. Grau de confiança das afirmações

| Tipo | Itens |
|---|---|
| **Simulado no notebook** (dados sintéticos, modelo 1D, propano puro, $h$ constante) | erros de PINN direta e inversa, erro do bônus com 6 h, 1 h e viés de 0,2 K; $\tau\approx2$ h; $\Delta T_{eq}\approx3{,}2$ K; ~27 milhões de passos explícitos |
| **Estimativa de ordem de grandeza** (contas de verificação, não simuladas) | $h_{conv}\approx2{,}1$ e $h_{rad}\approx5{,}4$ W/(m²K); fração radiativa ~70%; consumo fantasma ~9 kg/mês **sem correção** (motiva o auto-zero; com zero diário de 0,02 K, ~0,9 kg/mês); atraso térmico noturno ~1 K; espalhamento axial ~10 cm (aço) e ~1 cm (compósito); pulso de ~0,3 W e tabela de K/W; $C$ cheio e com 2 kg; 1 kg ≈ 2 cm de nível; contraste passivo de "alguns kelvin" |
| **A confirmar em fonte primária** | limite de potência para componentes pequenos da ABNT NBR IEC 60079-11 (da ordem de 1,3 W para T4); classificação de área de centrais de GLP (ABNT NBR 13523 e NBR IEC 60079-10-1); requisitos INMETRO para equipamentos Ex; emissividade da pintura padrão; capacidade de vaporização natural por tipo de recipiente |
| **Conhecimento de campo do autor** (premissas de mercado, não demonstradas) | inviabilidade da balança em recipientes transportáveis; tanques comerciais em abrigos; padrão de consumo residencial concentrado; repintura padronizada a cada reenvase; condensação como indicador de subdimensionamento |

## 10. Sugestão de enquadramento para o artigo

- **Problema:** medição de consumo de GLP em recipientes transportáveis e tanques comerciais é cara ou não é robusta em campo (medidores de vazão, balanças).
- **Hipótese:** a assinatura térmica da parede, interpretada por um modelo físico identificado offline (PINN), permite estimar consumo, massa restante e regime de operação com sensores de temperatura de baixo custo.
- **Contribuição já demonstrada:** viabilidade em simulação, com a formulação de separação de escalas para o problema rígido do aço e a recuperação de $\dot m$ com erro < 2% em janelas de 1 a 6 h.
- **Riscos explícitos:** viés do sensor, identificabilidade conjunta de $\dot m$, $h$ e $C$, e ambiente radiativo.
- **Contribuição proposta:** o ciclo de fechamento (recuperação → $hA/C$; nível e $C$ → massa; fusão → tendência e autocalibração), além do diagnóstico remoto de subdimensionamento pela condensação.
- **Trabalho futuro:** a agenda da Seção 8, culminando em validação experimental.
