# Conferência do projeto: requisitos, raciocínio e equações

Esta conferência foi feita em 30/11/2026 e se baseia no enunciado `projeto_pinns_transcal.pdf` (Opção 3). As referências ao artigo foram atualizadas em 02/12/2026 e apontam para a **versão de entrega** (`artigo/main_reduzido.tex`, 6 páginas, dentro do limite de 4 a 6 páginas do repositório da disciplina). A versão estendida (`artigo/main.tex`, 10 páginas) traz as verificações e comparações complementares.

## 1. Requisitos do enunciado

### Objetivo geral

| Requisito | Onde está | Situação |
|---|---|---|
| Problema físico e equação governante | notebook, Seção 1; artigo, Seção II-A | ✅ |
| Condições de contorno e condição inicial | notebook, Seção 1; artigo, Eqs. (1)–(2) | ✅ |
| Grandezas conhecidas e desconhecidas | notebook, Seções 6 e 8; artigo, Seção III-D | ✅ |
| Escolha dos pontos de colocação e dos dados | 1000 pontos no domínio e 200 nas faces; sensor na face externa, com leituras uniformes no tempo | ✅ |
| Construção da função de perda | artigo, Eq. (9) | ✅ |
| Comparação com a referência | MAE e erro máximo na malha 41 × 361 | ✅ |
| Limitações do treinamento | rigidez e formulação sem separação de escalas; artigo, Seções IV-C e IV-G | ✅ |

### Versões direta e inversa

| Requisito | Onde está | Situação |
|---|---|---|
| Direta com Bi < 0,1, comparada com capacitância global | aço, Bi = 0,00044 (Fig. 1) | ✅ |
| Direta com Bi > 0,1, comparada com DF ou solução analítica | compósito, Bi = 0,16, com DF (Fig. 2) e verificado pela série analítica (Seção III-B) | ✅ |
| Inversa: identificar h com k e α conhecidos | notebook, Seção 6; artigo, Seção IV-D (Fig. 4) | ✅ |
| Temperaturas da identificação amostradas da referência | `sensores()` interpola a referência DF e acrescenta ruído | ✅ |

### Estudos comparativos obrigatórios

| Requisito | O que foi feito | Situação |
|---|---|---|
| (a) Duas quantidades de pontos de colocação | 300 × 1000 | ✅ |
| (b) Duas quantidades de temperaturas medidas | 6 × 24 | ✅ |
| (c) Duas funções de ativação | tanh × sin, com discussão sobre as derivadas | ✅ |
| (d) Bi abaixo e acima de 0,1 | aço × compósito | ✅ |
| Interpretação de custo, estabilidade e qualidade física | artigo, Seção IV-E | ✅ |
| Repetir com outra semente (recomendado) | semente 2024 no inverso | ✅ |

### Resultados mínimos

| Requisito | Onde está | Situação |
|---|---|---|
| Perfis em diferentes instantes | Figs. 1 e 2 (quatro instantes) | ✅ |
| Temperatura no centro e na superfície | face interna, que faz o papel do centro, e face externa | ✅ (*) |
| Comparação com capacitância global | Figs. 1 e 2; Seção IV-B | ✅ |
| Comparação com DF ou analítica | Figs. 1 e 2 | ✅ |
| Mapas espaço-temporais | Figs. 1 e 2 | ✅ |
| Erro da PINN | mapas de erro, MAE e erro máximo | ✅ |
| Evolução e valor final do parâmetro | Fig. 4 e Tabela III | ✅ |
| Influência de pontos, ativação e dados | Tabela III | ✅ |

(*) A parede não é simétrica. O ponto mais distante da superfície convectiva é a face interna, e o artigo explica essa equivalência (Seção IV-B).

### Formato de entrega

| Requisito | Situação |
|---|---|
| Relatório no formato IEEE em duas colunas, com Introdução, Fundamentação, Metodologia, Resultados, Conclusão, Referências e Apêndices | ✅ `artigo/main_reduzido.tex` (6 páginas; limite de 4 a 6), com apêndice de códigos |
| Repositório com notebooks, códigos, gráficos e o relatório em PDF | ✅ `artigo/Artigo_Opcao3_Botijao_P13.pdf` (entrega) e `artigo/Artigo_Opcao3_Botijao_P13_versao_completa.pdf` (estendida) |
| Código organizado: referência, treino, avaliação e estudos | ✅ |
| Nome completo do estudante | ✅ Nivaldo Pereira de Souza Junior (artigo e capa dos slides) |

## 2. Verificação das equações e do raciocínio

O script `verificacao/verificacao_independente.py` produz a saída gravada em `verificacao/saida_verificacao.txt`.

| Item | Método independente | Resultado |
|---|---|---|
| Referência DF (Euler implícito) | método das linhas + BDF (201 nós) | concorda em 1·10⁻⁴ K |
| Referência DF | série de autofunções exata (autovalor na condição de contorno) | concorda em 1·10⁻⁴ K |
| Conservação de energia | ΔE × (Q_ar − Q_evap) | resíduo relativo de 5·10⁻⁸ |
| Capacitância global (analítica) | a série com Bi → 0 recupera o 1º modo | aço: 0,001 K de diferença |
| Compósito × capacitância global | capacitância com U = 1/(1/h + e/k) | erro cai de 0,40 K para 0,018 K |
| Adimensionalização (Eq. 6 da versão de entrega) | substituição simbólica (SymPy) | conferida |
| Separação de escalas (Eq. 8 da versão de entrega) | derivação manual (Apêndice B da versão estendida) e leitura do código | conferida |
| Grupos Bi, τ, ΔT_eq, Fo_f e Γ | recálculo independente | conferidos |
| h_fg = 335 kJ/kg e c_p,l = 2700 J/(kg K) | CoolProp: 335,7 kJ/kg e 2719 J/(kg K) a 25 °C | coerentes |
| Equação de Antoine (NIST) | CoolProp | diferença de 0,1 % a 22–25 °C |
| h_fg a partir de Antoine | equação de Clapeyron | 334,8 kJ/kg |
| h = 8 W/(m²K) | Churchill–Chu (2,2–2,4) + radiação com ε = 0,9 (5,3) | total de 7,5–7,7 W/(m²K) |
| Viés de 0,2 K → erro de 6,8 % | sensibilidade linear: 0,2 / 3,07 K | 6,5 % (coerente) |
| Consumo fantasma | 0,062 kg/(h K) × 0,2 K × 720 h | 8,9 kg/mês |
| 1 kg de GLP ≈ 2 cm de nível | ρ_l = 492 kg/m³, D = 0,36 m | 2,0 cm |

### Erros encontrados e corrigidos

1. **Passos do Euler explícito:** o texto dizia "~27 milhões". Com 41 nós, Δt ≤ 1,6·10⁻⁴ s, o que dá **≈ 1,3·10⁸ passos**. Foi corrigido no notebook e em `MOTIVACAO_E_RACIOCINIO_ARTIGO.md`.
2. **Faixa dos coeficientes Fo_f·δ e Γ·δ:** o texto dizia "entre 1 e 20". Os valores reais vão de **4,4 a 23**. Foi corrigido no notebook.
3. **Capacidade térmica do líquido:** a Seção 10.7 do notebook e o documento de motivação usavam 2,5 kJ/(kg K), o que dá 32 kJ/K. O valor adotado no próprio código é 2,7 kJ/(kg K), o que dá **35 kJ/K**. Foi corrigido.

Nenhum resultado numérico do notebook mudou, porque as três correções eram só de texto.

## 3. A solução analítica faz sentido? O problema ignora algo?

### A capacitância global está correta

- Ela satisfaz a condição inicial T(0) = T∞.
- A inclinação inicial é −ṁ·h_fg/C (−1,6 K/h).
- No equilíbrio, a convecção repõe exatamente o calor de evaporação.
- Ela é o limite Bi → 0 da série exata.

### O modelo não ignora nada que o invalide

Os efeitos abaixo foram omitidos e estão discutidos no artigo (Seção IV-G):

- **Resistência térmica do lado do líquido (h_int):** é a omissão mais relevante.
  - Com h_int entre 100 e 300 W/(m²K), a diferença entre a parede e o líquido seria de 0,09 a 0,26 K, e τ aumentaria de 3 a 8 %.
  - O balanço na superfície (T_s ↔ ṁ) não depende de h_int no equilíbrio.
  - A temperatura do líquido e a pressão inferidas dependem de h_int.
- **Região da parede em contato com o vapor:** o modelo atribui toda a área ao líquido.
- **h depende de ΔT e de T:** convecção natural e radiação, além do vento.
- **Mistura propano/butano:** a lei de Raoult mostra que o propano puro dá o limite superior da pressão.
- **Massa e consumo:** a massa diminui ao longo do consumo, e o consumo real é intermitente.
- **Sensor:** o sensor real tem viés e tempo de resposta.

**Conclusão:** a física central (Eqs. 1–3) está correta e foi verificada por três métodos independentes. As omissões são hipóteses declaradas e não erros de formulação.
