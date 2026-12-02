# Projeto Opção 3 – Botijão P13 com PINNs

Disciplina: Tópicos Especiais de Energia – Transferência de Calor utilizando PINNs (UFABC).

- `Projeto_Opcao3_Botijao_P13.ipynb` – notebook do projeto (PINN com separação de escalas vs. PINN ingênua, referência por diferenças finitas, estimativa inversa de h, casos aço e compósito, bônus de consumo).
- `Projeto_Opcao3_Botijao_P13_executado.ipynb` – mesmo notebook já executado, com as saídas.
- `fig01` … `fig09` – figuras (fig08 e fig09 vêm de `verificacao/`).
- `artifacts/` – formulário e infográfico em HTML.
- `MOTIVACAO_E_RACIOCINIO_ARTIGO.md` – motivação e raciocínio do medidor virtual de consumo de GLP (base para artigo).
- `CONFERENCIA_REQUISITOS.md` – conferência item a item do enunciado, verificação das equações e erros corrigidos.
- `verificacao/` – verificação independente da referência (método das linhas, série de autofunções, balanço de energia) e das propriedades do GLP (Antoine, Raoult, Clapeyron, CoolProp).
- `metodo_passo_a_passo/` – o método contado em ordem: o modelo e o método da aula aplicados ao botijão, onde cada um erra (com números e figuras) e a correção funcionando, mais as formas de validar. Rode com `.venv` (torch, deepxde).
- `EQUACOES_FORA_DA_AULA.md` – equações e variáveis do projeto que não foram vistas em aula.
- `artigo/` – artigo IEEE em LaTeX, em duas versões:
  - **versão de entrega** (6 páginas): `main_reduzido.tex` → `Artigo_Opcao3_Botijao_P13.pdf`;
  - **versão estendida** (10 páginas, com a solução em série, a varredura de Biot, a termodinâmica do GLP e as figuras complementares): `main.tex` → `Artigo_Opcao3_Botijao_P13_versao_completa.pdf`.
- `apresentacao/` – apresentação de ~15 min (`.pptx` com notas do orador e `.pdf`), gerada por `gerar_apresentacao.py`.
