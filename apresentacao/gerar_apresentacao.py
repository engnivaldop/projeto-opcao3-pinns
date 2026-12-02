"""Gera a apresentação (≈15 min) do Projeto Opção 3 em PPTX.

Uso: python gerar_apresentacao.py   (requer python-pptx e matplotlib; lê as figuras da pasta do projeto)
Paleta verde/amarelo inspirada na identidade visual da UFABC. O logotipo oficial não está incluído:
insira-o no espaço indicado na capa, se desejar.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

AQUI = Path(__file__).resolve().parent
PROJ = AQUI.parent
EQ = AQUI / "equacoes"
EQ.mkdir(exist_ok=True)

VERDE = RGBColor(0x00, 0x6B, 0x3F)
VERDE_CLARO = RGBColor(0xE6, 0xF2, 0xEC)
AMARELO = RGBColor(0xF6, 0xBE, 0x00)
CINZA = RGBColor(0x40, 0x40, 0x40)
CINZA_CLARO = RGBColor(0xF2, 0xF2, 0xF2)
AZUL = RGBColor(0x00, 0x72, 0xB2)
LARANJA = RGBColor(0xD5, 0x5E, 0x00)
BRANCO = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = prs.slide_width, prs.slide_height
contador = {"n": 0}


def eq(nome, tex, tam=26):
    """Renderiza uma equação (mathtext) em PNG transparente."""
    caminho = EQ / f"{nome}.png"
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, f"${tex}$", fontsize=tam, color="#222222")
    fig.savefig(caminho, dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    return caminho


def texto(slide, x, y, w, h, linhas, tam=20, cor=CINZA, negrito=False, alinh=PP_ALIGN.LEFT, ancora=MSO_ANCHOR.TOP):
    """linhas: str ou lista de (texto, nível) / str. Nível 0 = parágrafo, 1 = marcador, 2 = submarcador."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ancora
    tf.margin_left = tf.margin_right = Inches(0.05)
    if isinstance(linhas, str):
        linhas = [(linhas, 0)]
    for i, item in enumerate(linhas):
        t, nivel = item if isinstance(item, tuple) else (item, 1)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinh
        p.space_after = Pt(6)
        prefixo = {0: "", 1: "•  ", 2: "–  "}[nivel]
        partes = t.split("**")
        if prefixo:
            r = p.add_run(); r.text = prefixo; r.font.size = Pt(tam - 2 * (nivel == 2)); r.font.color.rgb = VERDE; r.font.bold = True
        for k, parte in enumerate(partes):
            if not parte:
                continue
            r = p.add_run(); r.text = parte
            r.font.size = Pt(tam - 2 * (nivel == 2)); r.font.color.rgb = cor
            r.font.bold = negrito or (k % 2 == 1)
        if nivel == 2:
            p.level = 1
    return tb


def retangulo(slide, x, y, w, h, cor, linha=None, forma=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(forma, x, y, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = cor
    if linha is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = linha
    s.shadow.inherit = False
    return s


def novo_slide(titulo, secao=None, notas=""):
    s = prs.slides.add_slide(BLANK)
    contador["n"] += 1
    retangulo(s, 0, 0, W, Inches(1.0), VERDE)
    retangulo(s, 0, Inches(1.0), W, Inches(0.06), AMARELO)
    texto(s, Inches(0.45), Inches(0.12), Inches(10.6), Inches(0.8), titulo, tam=30, cor=BRANCO, negrito=True,
          ancora=MSO_ANCHOR.MIDDLE)
    if secao:
        tag = retangulo(s, Inches(10.9), Inches(0.28), Inches(2.1), Inches(0.46), AMARELO, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
        tf = tag.text_frame; tf.text = secao
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        r = tf.paragraphs[0].runs[0]; r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = VERDE
    retangulo(s, 0, H - Inches(0.42), W, Inches(0.42), CINZA_CLARO)
    texto(s, Inches(0.45), H - Inches(0.40), Inches(10), Inches(0.38),
          "UFABC  ·  TEE Transferência de Calor com PINNs  ·  Projeto Individual – Opção 3", tam=11, cor=CINZA,
          ancora=MSO_ANCHOR.MIDDLE)
    texto(s, W - Inches(1.2), H - Inches(0.40), Inches(0.8), Inches(0.38), str(contador["n"]), tam=12, cor=VERDE,
          negrito=True, alinh=PP_ALIGN.RIGHT, ancora=MSO_ANCHOR.MIDDLE)
    if notas:
        s.notes_slide.notes_text_frame.text = notas
    return s


def imagem(slide, caminho, x, y, w=None, h=None, wmax=None):
    """Insere a imagem; para equações, limita a largura a wmax mantendo a proporção."""
    if wmax is not None:
        from PIL import Image
        pw, ph = Image.open(caminho).size
        if h is not None and h * pw / ph > wmax:
            h = None; w = wmax
    return slide.shapes.add_picture(str(caminho), x, y, width=w, height=h)


def caixa_destaque(slide, x, y, w, h, linhas, tam=18, cor_fundo=VERDE_CLARO):
    retangulo(slide, x, y, w, h, cor_fundo, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    retangulo(slide, x, y, Inches(0.09), h, VERDE)
    texto(slide, x + Inches(0.2), y + Inches(0.08), w - Inches(0.3), h - Inches(0.16), linhas, tam=tam,
          ancora=MSO_ANCHOR.MIDDLE)


def tabela(slide, x, y, w, linhas, larguras, tam=14, alt_linha=0.38):
    n, m = len(linhas), len(linhas[0])
    t = slide.shapes.add_table(n, m, x, y, w, Inches(alt_linha * n)).table
    for j, lw in enumerate(larguras):
        t.columns[j].width = Inches(lw)
    for i, linha in enumerate(linhas):
        for j, val in enumerate(linha):
            c = t.cell(i, j); c.text = str(val)
            c.fill.solid(); c.fill.fore_color.rgb = VERDE if i == 0 else (CINZA_CLARO if i % 2 else BRANCO)
            p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER if j else PP_ALIGN.LEFT
            for r in p.runs:
                r.font.size = Pt(tam); r.font.bold = i == 0
                r.font.color.rgb = BRANCO if i == 0 else CINZA
            c.margin_top = c.margin_bottom = Inches(0.03)
    return t


# ============ 0. Capa ============
s = prs.slides.add_slide(BLANK)
contador["n"] += 1
retangulo(s, 0, 0, W, H, VERDE)
retangulo(s, 0, Inches(5.05), W, Inches(0.1), AMARELO)
texto(s, Inches(0.8), Inches(0.6), Inches(8), Inches(0.5),
      "Universidade Federal do ABC  ·  Tópicos Especiais de Energia – Transferência de Calor utilizando PINNs",
      tam=14, cor=BRANCO)
texto(s, Inches(0.8), Inches(1.5), Inches(11.5), Inches(2.2),
      "PINN com separação de escalas para a condução transiente na parede de um botijão de GLP",
      tam=38, cor=BRANCO, negrito=True)
texto(s, Inches(0.8), Inches(3.55), Inches(11.5), Inches(1.2),
      "Problema direto, identificação de h e estimativa do consumo  ·  Projeto Individual – Opção 3",
      tam=22, cor=AMARELO)
texto(s, Inches(0.8), Inches(5.45), Inches(8.5), Inches(1.6),
      [("Nivaldo Pereira de Souza Junior", 0),
       ("Prof. Dr. Daniel Jonas Dezan  ·  Prof. MSc. Paulo de Souza Silva", 0),
       ("3º quadrimestre de 2026", 0)], tam=18, cor=BRANCO)
logo = retangulo(s, Inches(10.3), Inches(5.5), Inches(2.4), Inches(1.4), VERDE, linha=BRANCO,
                 forma=MSO_SHAPE.ROUNDED_RECTANGLE)
from pptx.enum.dml import MSO_LINE_DASH_STYLE; logo.line.dash_style = MSO_LINE_DASH_STYLE.DASH
logo.text_frame.text = "espaço para o\nlogotipo UFABC"
for p in logo.text_frame.paragraphs:
    p.alignment = PP_ALIGN.CENTER
    for r in p.runs:
        r.font.size = Pt(12); r.font.color.rgb = BRANCO
s.notes_slide.notes_text_frame.text = (
    "[0:00–0:30] Bom dia. Vou apresentar a Opção 3, condução 1D transiente, aplicada a um caso real: a parede de um "
    "botijão de gás em uso. A pergunta que guia o trabalho é: dá para usar a temperatura da parede para saber "
    "quanto gás está sendo consumido?")

# ============ 1. Opção escolhida ============
s = novo_slide("Opção escolhida: condução 1D transiente", "1 · Opção", notas=(
    "[0:30–1:30] O enunciado pede um sólido sob convecção, resolvido pela PINN em dois regimes de Biot, e permite "
    "uma versão inversa. Escolhi a parede de um botijão P13 em uso. Quando o fogão é aceso, o GLP evapora, retira "
    "calor latente do líquido e o botijão esfria. O ar repõe energia pela parede. Dois materiais reais de botijão "
    "dão naturalmente os dois regimes: aço com Bi muito menor que 0,1 e compósito com Bi de 0,16."))
texto(s, Inches(0.5), Inches(1.35), Inches(6.2), Inches(5.5), [
    ("O enunciado (Opção 3) pede:", 0),
    "**versão direta** em dois regimes: Bi < 0,1 e Bi > 0,1",
    "comparar com **capacitância global** e com **diferenças finitas**",
    "**versão inversa**: identificar h com k e α conhecidos",
    "estudos: pontos de colocação, nº de leituras, ativação, Biot",
    ("O caso físico escolhido:", 0),
    "parede de um **botijão P13** durante o uso do fogão",
    "**aço** (2,5 mm): Bi = 0,00044  →  parede isotérmica",
    "**compósito** (6 mm): Bi = 0,16  →  gradiente na parede",
], tam=17)
# esquema da parede
x0, y0 = Inches(7.1), Inches(1.6)
retangulo(s, x0, y0, Inches(2.0), Inches(4.4), RGBColor(0xCF, 0xE4, 0xF5))
texto(s, x0, y0 + Inches(0.2), Inches(2.0), Inches(1.2), [("GLP líquido", 0), ("T_l(t)", 0)], tam=17,
      cor=AZUL, negrito=True, alinh=PP_ALIGN.CENTER)
retangulo(s, x0 + Inches(2.0), y0, Inches(0.9), Inches(4.4), RGBColor(0x9E, 0x9E, 0x9E))
texto(s, x0 + Inches(2.0), y0 + Inches(4.45), Inches(0.9), Inches(0.4), "parede", tam=14, alinh=PP_ALIGN.CENTER)
retangulo(s, x0 + Inches(2.9), y0, Inches(2.6), Inches(4.4), RGBColor(0xFF, 0xF4, 0xD6))
texto(s, x0 + Inches(2.9), y0 + Inches(0.2), Inches(2.6), Inches(1.0), [("Ar ambiente", 0), ("T∞ = 25 °C", 0)],
      tam=17, cor=LARANJA, negrito=True, alinh=PP_ALIGN.CENTER)
for yy, txt, cor in [(1.6, "ṁ·h_fg\n(evaporação)", AZUL), (3.0, "h·(T∞ − T_s)\n(convecção + radiação)", LARANJA)]:
    if "evap" in txt:
        a = s.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, x0 + Inches(0.25), y0 + Inches(yy), Inches(1.5), Inches(0.55))
        texto(s, x0 + Inches(0.05), y0 + Inches(yy + 0.6), Inches(1.9), Inches(0.8), txt, tam=13, cor=cor,
              alinh=PP_ALIGN.CENTER)
    else:
        a = s.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, x0 + Inches(3.3), y0 + Inches(yy), Inches(1.8), Inches(0.55))
        texto(s, x0 + Inches(2.95), y0 + Inches(yy + 0.6), Inches(2.5), Inches(0.8), txt, tam=13, cor=cor,
              alinh=PP_ALIGN.CENTER)
    a.fill.solid(); a.fill.fore_color.rgb = cor; a.line.fill.background()
texto(s, x0, y0 + Inches(4.9), Inches(5.5), Inches(0.4), "x = 0 (face molhada)  →  x = e (face externa)", tam=13,
      alinh=PP_ALIGN.CENTER)

# ============ 2. Desafios ============
s = novo_slide("Quais desafios este problema traz?", "2 · Desafios", notas=(
    "[1:30–2:45] Quatro desafios. Primeiro, a rigidez: no aço a parede entra em equilíbrio em meio segundo, mas o "
    "botijão leva duas horas. Um Euler explícito precisaria de 130 milhões de passos. Para a PINN, isso aparece como "
    "coeficientes de 10 a 4 multiplicando uma curvatura de 10 a menos 4. Segundo, a física da evaporação, que não "
    "vimos em aula. Terceiro, a identificabilidade: no equilíbrio só a razão ṁ/h aparece. Quarto, perda baixa não "
    "garante solução certa: precisamos de uma referência confiável."))
cards = [
    ("Rigidez (escalas muito diferentes)",
     ["aço: difusão na parede em **0,5 s**; botijão em **τ ≈ 2 h**",
      "Euler explícito: Δt ≤ 1,6·10⁻⁴ s → **≈ 1,3·10⁸ passos**",
      "PINN: coeficientes **Fo ≈ 4·10⁴** e **Γ ≈ 8·10³** × variação de ordem **Bi ≈ 4·10⁻⁴**"]),
    ("Física fora da ementa",
     ["sumidouro de **calor latente** ṁ·h_fg na face interna",
      "pressão de vapor, **mistura propano/butano**",
      "h = convecção natural **+ radiação**"]),
    ("Identificabilidade",
     ["no equilíbrio, só a razão **ṁ / h** é observável",
      "identificar h exige ṁ conhecido (**ensaio de calibração**)",
      "1 sensor de superfície, ruído de 0,05 K"]),
    ("Confiança no resultado",
     ["**perda baixa ≠ solução correta**",
      "referência verificada por **3 métodos independentes**",
      "comparar sempre com capacitância global e DF"]),
]
for k, (tit, itens) in enumerate(cards):
    cx = Inches(0.45 + (k % 2) * 6.3); cy = Inches(1.35 + (k // 2) * 2.85)
    retangulo(s, cx, cy, Inches(6.05), Inches(2.65), CINZA_CLARO, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    retangulo(s, cx, cy, Inches(6.05), Inches(0.55), VERDE, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    texto(s, cx + Inches(0.15), cy + Inches(0.03), Inches(5.8), Inches(0.5), tit, tam=19, cor=BRANCO, negrito=True,
          ancora=MSO_ANCHOR.MIDDLE)
    texto(s, cx + Inches(0.15), cy + Inches(0.65), Inches(5.8), Inches(1.95), itens, tam=16)

# ============ 3. Modelagem ============
s = novo_slide("Modelagem: as equações do problema", "3 · Modelagem", notas=(
    "[2:45–3:45] São quatro equações, numeradas no slide. (1) Dentro da parede vale a equação do calor 1D: a "
    "temperatura de cada ponto muda conforme o calor que chega e sai por condução. (2) Na face externa, todo o calor "
    "que chega por condução é trocado com o ar, com h de 8 W/(m²K), que já inclui a radiação. (3) A novidade está na "
    "face interna: o GLP é um reservatório com capacidade térmica C_l; o que ele acumula é o calor que recebe da "
    "parede menos o que a evaporação leva, ṁ vezes h_fg. (4) Se a temperatura fosse uniforme, as três equações "
    "virariam uma só: a capacitância global. Ela dá uma exponencial com constante de tempo de 2 horas e uma queda "
    "final de 3,2 K, proporcional ao consumo. Guardem essa fórmula do ΔT_eq: é a base do medidor.\n\n"
    "APOIO: o esquema do slide 2 mostra a geometria (GLP à esquerda, x = 0; ar à direita, x = e). O sinal de "
    "k·∂T/∂x em x = 0 é positivo quando o calor flui da parede para o líquido."))


def cartao(s, x, y, w, h, numero, titulo, equacoes, linhas, cor=VERDE):
    retangulo(s, x, y, w, h, CINZA_CLARO, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    retangulo(s, x, y, w, Inches(0.46), cor, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    texto(s, x + Inches(0.15), y + Inches(0.02), w - Inches(0.3), Inches(0.42), f"{numero}  {titulo}", tam=16,
          cor=BRANCO, negrito=True, ancora=MSO_ANCHOR.MIDDLE)
    yy = y + Inches(0.58)
    for nome, tex, alt in equacoes:
        imagem(s, eq(nome, tex), x + Inches(0.25), yy, h=Inches(alt), wmax=w - Inches(0.5))
        yy += Inches(alt + 0.08)
    texto(s, x + Inches(0.15), yy, w - Inches(0.3), y + h - yy, linhas, tam=13)


CW, CH = Inches(6.15), Inches(2.78)
X1, X2, Y1, Y2 = Inches(0.4), Inches(6.78), Inches(1.25), Inches(4.13)
cartao(s, X1, Y1, CW, CH, "①", "Parede: condução transiente 1D",
       [("edp", r"\rho c\,\frac{\partial T}{\partial t}=k\,\frac{\partial^2 T}{\partial x^2}", 0.72)],
       ["A temperatura de cada ponto da parede muda conforme o calor que **chega e sai por condução**.",
        "ρ densidade · c calor específico · k condutividade · x posição na espessura (0 = GLP, e = ar)"])
cartao(s, X2, Y1, CW, CH, "②", "Face externa (x = e): troca com o ar",
       [("bcext", r"-k\,\frac{\partial T}{\partial x}\,\vert_{x=e}=h\,[T(e,t)-T_\infty]", 0.66)],
       ["O calor que chega à superfície por condução é **trocado com o ar** (condição de Robin).",
        "h ≈ 8 W/(m²K): convecção natural + radiação · T∞ = 25 °C, temperatura do ar"])
cartao(s, X1, Y2, CW, CH, "③", "Face interna (x = 0): o GLP",
       [("bcint", r"\frac{C_l}{A}\,\frac{dT(0,t)}{dt}=k\,\frac{\partial T}{\partial x}\,\vert_{x=0}-\frac{\dot m\,h_{fg}}{A}", 0.78)],
       ["**Acumulado no GLP = calor recebido da parede − calor levado pela evaporação.**",
        "C_l capacidade térmica do GLP (13 kg × c_p) · A área · ṁ consumo · h_fg calor latente"],
       cor=AZUL)
cartao(s, X2, Y2, CW, CH, "④", "Juntando tudo: capacitância global",
       [("lumped", r"T(t)=T_\infty-\Delta T_{eq}\,(1-e^{-t/\tau})", 0.42),
        ("tau", r"\tau=\frac{C_l+C_w}{hA}\approx 2\ \mathrm{h},\qquad \Delta T_{eq}=\frac{\dot m\,h_{fg}}{hA}\approx 3{,}2\ \mathrm{K}", 0.52)],
       ["Com temperatura uniforme (parede + GLP), as três viram uma.",
        "τ tempo de resposta · **ΔT_eq queda final, proporcional a ṁ** → base do medidor"])

# ============ 3a'. Parâmetros e hipóteses ============
s = novo_slide("Modelagem: parâmetros e hipóteses", "3 · Modelagem", notas=(
    "[3:45–4:00] Os dois materiais cobrem os dois regimes de Biot: no aço a parede é praticamente isotérmica; no "
    "compósito há gradiente na espessura. O τ e o ΔT_eq quase não mudam, porque são dominados pelo líquido. A última "
    "linha, e²/α, é o tempo que o calor leva para atravessar a parede: meio segundo no aço contra duas horas do "
    "recipiente. É daí que vem a rigidez. As hipóteses estão na caixa."))
tabela(s, Inches(0.6), Inches(1.5), Inches(7.4), [
    ["", "Aço", "Compósito"],
    ["e / k [W/(m K)]", "2,5 mm / 45", "6 mm / 0,30"],
    ["Bi = he/k (parede ÷ ar)", "0,00044", "0,16"],
    ["τ / ΔT_eq", "2,02 h / 3,23 K", "2,07 h / 3,23 K"],
    ["e²/α (calor atravessa a parede)", "0,52 s", "216 s"],
], [3.6, 1.9, 1.9], tam=15, alt_linha=0.5)
texto(s, Inches(0.6), Inches(4.15), Inches(7.4), Inches(0.9),
      "T∞ = 25 °C · h = 8 W/(m²K) · A = 0,72 m² · 13 kg de GLP · ṁ = 0,20 kg/h (2,6 kW) · janela de 6 h", tam=15)
caixa_destaque(s, Inches(8.4), Inches(1.5), Inches(4.5), Inches(3.6), [
    ("**Hipóteses**", 0),
    "contato perfeito parede–líquido",
    "líquido bem misturado (temperatura única)",
    "massa e área constantes em 6 h (1,2 kg = 9 % da carga)",
    "propano puro",
    "curvatura desprezada (R ≈ 180 mm ≫ e)",
], tam=16)

# ============ 3b. A referência está certa? ============
s = novo_slide("A referência está certa? Três métodos", "3 · Modelagem", notas=(
    "[4:00–5:00] Antes de treinar qualquer rede, conferi a referência. Além das diferenças finitas implícitas do "
    "notebook, resolvi pelo método das linhas com um integrador BDF e por uma solução analítica exata: uma série de "
    "autofunções em que o autovalor aparece na condição de contorno, por causa da capacidade do líquido. Os três "
    "concordam em um décimo de milésimo de grau, e o balanço de energia fecha. No aço a capacitância global acerta; "
    "no compósito erra 0,4 K, e quase todo esse erro some se eu trocar h pelo coeficiente global U."))
imagem(s, PROJ / "fig08_verificacao_referencia.png", Inches(0.35), Inches(1.3), w=Inches(12.6))
tabela(s, Inches(0.45), Inches(4.95), Inches(7.6), [
    ["T_GLP em 6 h [°C]", "Aço", "Compósito"],
    ["DF implícito (notebook)", "21,9330", "21,5415"],
    ["Linhas + BDF / série exata", "21,9329", "21,5414"],
    ["Cap. global com h  |  com U", "21,9341  |  21,9329", "21,9464  |  21,5591"],
], [3.2, 2.2, 2.2], tam=13)
caixa_destaque(s, Inches(8.35), Inches(4.95), Inches(4.6), Inches(1.75), [
    ("Série exata: autovalor na condição de contorno, ortogonalidade com peso r·X(0)·X(0).", 0),
    ("Balanço de energia: resíduo de 5·10⁻⁸.", 0)], tam=14)

# ============ 4. Elementos não vistos em aula ============
s = novo_slide("Fora da aula: evaporação, Antoine e Raoult", "4 · Novidades", notas=(
    "[5:00–6:30] Aqui está a física que precisei buscar fora da aula. A vazão mássica é imposta pelo queimador: "
    "0,2 kg/h são 2,6 kW. O calor que sai do líquido é ṁ vezes o calor latente. A pressão no botijão é a pressão de "
    "saturação, dada pela equação de Antoine; conferi com o CoolProp e o erro é de 0,1 %. Pela equação de Clapeyron, "
    "a derivada de Antoine devolve o calor latente: 334,8 contra 335 adotado. O GLP real é mistura: pela lei de Raoult "
    "a pressão total é a soma das pressões parciais, o propano puro é o limite superior e o vapor sai mais rico em "
    "propano. Por fim, o h de 8 é coerente com convecção natural mais radiação, e 70 % dele é radiação.\n\n"
    "APOIO (fonte de Antoine): os coeficientes vêm do NIST Chemistry WebBook, que os ajustou aos dados de "
    "Helgeson e Sage (1967) para o propano, válidos de 277,6 a 360,8 K (4 a 88 °C), e de Das, Reed e Eubank (1973) "
    "para o n-butano, válidos de 272,66 a 425 K. Toda a faixa de operação (5 a 35 °C) está dentro da validade: "
    "não há extrapolação."))
texto(s, Inches(0.5), Inches(1.3), Inches(6.4), Inches(0.5), "Vazão mássica e calor latente", tam=19, cor=VERDE,
      negrito=True)
imagem(s, eq("qevap", r"\dot Q_{evap}=\dot m\,h_{fg}=\frac{0{,}20}{3600}\cdot 335\,000\approx 18{,}6\ \mathrm{W}"),
       Inches(0.55), Inches(1.85), h=Inches(0.55), wmax=Inches(6.2))
texto(s, Inches(0.5), Inches(2.45), Inches(6.4), Inches(0.5),
      "0,20 kg/h × PCI 46,35 MJ/kg ≈ 2,6 kW (um queimador doméstico)", tam=14)
texto(s, Inches(0.5), Inches(2.95), Inches(6.4), Inches(0.5), "Pressão de vapor: Antoine (NIST)", tam=19,
      cor=VERDE, negrito=True)
imagem(s, eq("antoine", r"\log_{10}P\,[\mathrm{bar}]=4{,}53678-\frac{1149{,}36}{T\,[\mathrm{K}]+24{,}906}"),
       Inches(0.55), Inches(3.5), h=Inches(0.7), wmax=Inches(6.2))
texto(s, Inches(0.5), Inches(4.3), Inches(6.4), Inches(0.5), "Mistura: lei de Raoult (pressões parciais)", tam=19,
      cor=VERDE, negrito=True)
imagem(s, eq("raoult", r"P=x_p\,P_p^{sat}+x_b\,P_b^{sat},\qquad y_p=\frac{x_p\,P_p^{sat}}{P}"),
       Inches(0.55), Inches(4.85), h=Inches(0.65), wmax=Inches(6.2))
texto(s, Inches(0.5), Inches(5.6), Inches(6.4), Inches(1.3), [
    "Clapeyron com Antoine → **h_fg = 334,8 kJ/kg** (adotado: 335)",
    "h = convecção natural (≈ 2,3) **+ radiação (≈ 5,3)** ≈ 7,6 W/(m²K)",
], tam=15)
texto(s, Inches(0.5), Inches(6.5), Inches(6.4), Inches(0.5), [
    "Fonte: NIST Chemistry WebBook (SRD 69). Propano: Helgeson & Sage (1967), 277,6–360,8 K; "
    "n-butano: Das, Reed & Eubank (1973), 272,66–425 K.",
], tam=10)
imagem(s, PROJ / "fig09_antoine_raoult.png", Inches(7.05), Inches(1.45), w=Inches(6.0))
caixa_destaque(s, Inches(7.1), Inches(3.75), Inches(5.9), Inches(2.95), [
    ("Leitura do gráfico", 0),
    "Antoine × CoolProp: diferença de **≈ 0,1 %**",
    "a queda de 3,1 K derruba P_sat de **9,53 → 8,81 bar**",
    "50 % de propano no líquido: P ≈ **6,0 bar** e vapor com **80 %** de propano",
    "o propano sai primeiro: a **composição muda** ao esvaziar",
], tam=15)

# ============ 4b. Separação de escalas ============
s = novo_slide("A ideia-chave da PINN: separar as escalas", "4 · Novidades", notas=(
    "[6:30–7:45] Este é o segundo elemento novo, e é o que fez a PINN funcionar no aço. Como a variação na espessura "
    "é da ordem de Bi, escrevo a temperatura como o termo de capacitância global, θ_l, mais δ vezes uma correção φ de "
    "ordem 1. δ usa um h nominal, não o verdadeiro. Os coeficientes passam de 10 a 4 para algo entre 4 e 23 nos dois "
    "materiais. A arquitetura impõe a condição inicial e a continuidade na face interna de forma exata: multiplicando "
    "por s e por ξ. A perda soma os resíduos da equação, das faces e, no inverso, dos dados."))
imagem(s, eq("sep", r"\theta(\xi,s)=\theta_l(s)+\delta\,\varphi(\xi,s),\qquad \delta=\frac{h_{nom}\,e}{k}"),
       Inches(0.6), Inches(1.45), h=Inches(0.8), wmax=Inches(6.6))
texto(s, Inches(0.6), Inches(2.35), Inches(6.5), Inches(1.3), [
    "θ_l(s): **capacitância global** (temperatura do GLP)",
    "φ(ξ, s): **correção na espessura**, de ordem 1",
    "h_nom = 10 W/(m²K): só a **ordem de grandeza** importa",
], tam=16)
imagem(s, eq("sepedp", r"\frac{1}{Fo_f\,\delta}\frac{\partial\theta}{\partial s}-\frac{\partial^2\varphi}{\partial\xi^2}=0,\qquad \frac{d\theta_l}{ds}-\Gamma\delta\,\frac{\partial\varphi}{\partial\xi}\,\vert_0+Q=0"),
       Inches(0.6), Inches(3.8), w=Inches(6.6))
tabela(s, Inches(0.6), Inches(4.85), Inches(6.5), [
    ["Coeficiente", "Aço", "Compósito"],
    ["Fo_f   →   Fo_f·δ", "41 538  →  23,1", "100  →  20,0"],
    ["Γ   →   Γ·δ", "7975  →  4,43", "22,2  →  4,43"],
], [2.5, 2.0, 2.0], tam=14)
texto(s, Inches(7.6), Inches(1.35), Inches(5.4), Inches(0.5), "Restrições na arquitetura", tam=19, cor=VERDE,
      negrito=True)
imagem(s, eq("arq", r"\theta=s\,(u+\delta\,\xi\,v),\qquad \theta_l=s\,u"), Inches(7.7), Inches(1.95), h=Inches(0.6), wmax=Inches(5.1))
texto(s, Inches(7.6), Inches(2.7), Inches(5.4), Inches(1.6), [
    "fator **s** → condição inicial exata",
    "fator **ξ** → θ(0, s) = θ_l(s) exata",
    "resíduo extra: ∂θ_l/∂ξ = 0",
], tam=16)
texto(s, Inches(7.6), Inches(4.2), Inches(5.4), Inches(0.5), "Função de perda (pesos unitários)", tam=19,
      cor=VERDE, negrito=True)
imagem(s, eq("perda", r"\mathcal{L}=\mathcal{L}_{EDP}+\mathcal{L}_{\theta_l}+\mathcal{L}_{ext}+\mathcal{L}_{int}+\mathcal{L}_{dados}"),
       Inches(7.7), Inches(4.8), w=Inches(5.2))
texto(s, Inches(7.6), Inches(5.55), Inches(5.4), Inches(1.2), [
    "rede 3 × 32, tanh, DeepXDE (PyTorch)",
    "1000 pontos no domínio + 200 nas faces",
    "Adam 4000 it. + L-BFGS até 3000 it.",
], tam=14)

# ============ 5. Resultados diretos ============
s = novo_slide("PINN direta e a armadilha da perda baixa", "5 · Resultados", notas=(
    "[7:45–9:00] Com separação de escalas, a PINN reproduz a referência com erro médio de milésimos de kelvin nos dois "
    "materiais. No aço ela coincide com a capacitância global; no compósito, aparece o gradiente de meio grau na "
    "parede. O resultado mais didático está à direita: a formulação ingênua, com a mesma rede e o mesmo treinamento, "
    "terminou com perda baixa e erro de 0,66 K, 20 % da queda. Perda baixa não garante solução correta.\n\n"
    "APOIO — POR QUE PERDA BAIXA NÃO GARANTE SOLUÇÃO CERTA (para perguntas; detalhes em metodo_passo_a_passo/):\n"
    "1) A perda é um número absoluto. No aço, na formulação ingênua, os termos que carregam a física são da ordem "
    "de 10⁻⁴: a face externa pede ∂θ/∂ξ = −Bi·θ com Bi ≈ 4·10⁻⁴, e os coeficientes Fo_f ≈ 4·10⁴ e Γ ≈ 8·10³ "
    "dividem os outros termos. Ao quadrado, a física inteira vale ~10⁻⁸ na perda.\n"
    "2) Teste sem treinar: calculei a perda numa solução absurda em que o ar não repõe calor nenhum (h = 0; o GLP "
    "cai 9,6 K em vez de 3,1 K). Perda ingênua dessa solução absurda: 5,8·10⁻⁷. Perda com separação de escalas da "
    "mesma solução: 1,9, ou seja, 3 milhões de vezes maior. Na formulação ingênua, apagar a convecção quase não custa nada.\n"
    "3) A PINN ingênua terminou com perda 2,3·10⁻⁸ e erro de 0,66 K; a correta, com escalas, terminou com 1,3·10⁻⁶. "
    "A errada tem perda 54 vezes MENOR. Ela desenha uma reta de 25 °C até 21,9 °C: acerta o ponto final e erra o "
    "caminho em até 1 K. A diferença de perda entre a errada e a certa é da ordem de 10⁻⁸, então o otimizador não "
    "tem gradiente que o puxe para a resposta física.\n"
    "4) Controle: a mesma PINN ingênua no compósito (Fo_f = 100, Γ = 22, nada extremo) acerta, com MAE de 0,0015 K. "
    "Logo, não é bug: é a rigidez do aço.\n"
    "5) A separação de escalas, θ = θ_l + δ·φ com δ = h_nom·e/k, divide cada equação pelo seu tamanho natural. "
    "O termo do ar vira ∂φ/∂ξ + λθ com λ ≈ 0,8 (ordem 1), e os coeficientes ficam entre 4 e 23. Errar a física "
    "passa a custar caro em qualquer termo.\n"
    "Frase final: a perda só é confiável quando os termos físicos são de ordem 1, e sempre comparo com uma "
    "referência independente (DF implícito, BDF e série analítica)."))
imagem(s, PROJ / "fig03_direto_composito.png", Inches(0.35), Inches(1.3), w=Inches(6.6))
imagem(s, PROJ / "fig04_ingenua_vs_escalas.png", Inches(7.1), Inches(1.3), w=Inches(5.95))
tabela(s, Inches(7.15), Inches(3.45), Inches(5.9), [
    ["PINN direta", "MAE [K]", "Erro máx. [K]"],
    ["Aço – separação de escalas", "0,0063", "0,034"],
    ["Compósito – separação de escalas", "0,0045", "0,017"],
    ["Aço – formulação ingênua", "0,66", "1,03"],
], [3.3, 1.3, 1.3], tam=13)
caixa_destaque(s, Inches(0.45), Inches(5.15), Inches(12.5), Inches(1.55), [
    ("Compósito (esquerda): a superfície fica 0,48 K mais quente que o GLP, e a razão entre as quedas na parede e "
     "no ar é o próprio Bi = 0,16. Aço: parede isotérmica (1 mK), PINN = capacitância global.", 0),
    ("Ingênua × escalas (direita): **mesma rede, mesmo treino** – só a formulação mudou o erro em 100 vezes.", 0)],
    tam=15)

# ============ 5b. Inverso h e estudos ============
s = novo_slide("Inverso (h) e estudos comparativos", "5 · Resultados", notas=(
    "[9:00–10:15] No problema inverso, com o consumo conhecido num ensaio de calibração, 24 leituras de um único "
    "sensor na superfície bastaram para identificar h com 0,3 % de erro, partindo de um chute 25 % acima. A rede ainda "
    "reconstrói a temperatura do GLP, que não é medida. Nos estudos: 300 ou 1000 pontos dão erro semelhante; tanh e "
    "seno são equivalentes porque ambas têm derivada segunda, e ReLU não serviria; com 6 leituras o erro em h sobe para "
    "2 %; e outra semente muda h em 0,1 %. No aço, a PINN só reproduz a capacitância global.\n\n"
    "APOIO — POR QUE SENO NA COMPARAÇÃO DE ATIVAÇÕES (se perguntarem):\n"
    "O caso-base usa tanh, como nas aulas. O seno entra só no estudo (c), que o enunciado exige (compósito direto: "
    "MAE 0,0041 K com seno × 0,0045 K com tanh, ambos em 130 s; Tabela III e Fig. 6).\n"
    "ReLU: derivada segunda nula, não representa ∂²θ/∂ξ². Sigmoide: é um tanh deslocado e reescalado, "
    "σ(z) = [1 + tanh(z/2)]/2, então a comparação não traria informação. GELU: pensada para redes de linguagem, "
    "quase linear para entradas grandes, pouca tradição em PINNs.\n"
    "Seno: infinitamente derivável e com derivadas que não saturam. Além disso, a solução exata deste problema é "
    "uma soma de senos e cossenos (autofunções X_n = cos βξ − rβ sen βξ). É usada em PINNs e redes implícitas "
    "(SIREN, Sitzmann et al., 2020) e está disponível no DeepXDE.\n"
    "Conclusão: as duas empataram. A ativação mudou o erro em ~10 %; a formulação (separação de escalas) mudou "
    "em 100 vezes."))
imagem(s, PROJ / "fig05_inverso_h.png", Inches(0.35), Inches(1.3), w=Inches(12.6))
tabela(s, Inches(0.45), Inches(4.85), Inches(8.0), [
    ["Estudo (compósito)", "Variação", "Resultado"],
    ["(a) pontos de colocação", "1000 × 300", "MAE 0,0045 × 0,0031 K (−40 % tempo)"],
    ["(b) leituras do sensor", "24 × 6", "erro em h: 0,3 % × 2,1 %"],
    ["(c) ativação", "tanh × sin", "MAE 0,0045 × 0,0041 K"],
    ["(d) Biot", "aço × compósito", "h: 8,021 × 8,024 W/(m²K)"],
    ["repetibilidade", "semente 2024", "h = 8,013 (0,17 %)"],
], [2.6, 1.8, 3.6], tam=12, alt_linha=0.31)
caixa_destaque(s, Inches(8.7), Inches(4.85), Inches(4.25), Inches(1.85), [
    ("h é identificável porque aparece em **τ = C/(hA)** e em **ΔT_eq = ṁh_fg/(hA)**.", 0),
    ("Custo: 1–2 min por treino × < 1 s das DF.", 0)], tam=14)

# ============ 5c. Pergunta ============
s = novo_slide("Tá, mas por que então usei a vazão mássica?", "5 · Resultados", notas=(
    "[10:15–10:45] Até aqui o consumo foi só um dado de entrada. Mas olhem a fórmula do equilíbrio: a queda de "
    "temperatura é proporcional ao consumo. Se eu conheço h, o termômetro vira um medidor de vazão. Cada kelvin "
    "equivale a 0,062 kg/h."))
imagem(s, eq("pergunta", r"\Delta T_{eq}=\frac{\dot m\,h_{fg}}{h\,A}\quad\Longrightarrow\quad \dot m=\frac{h\,A}{h_{fg}}\,\Delta T", tam=30),
       Inches(2.2), Inches(1.9), w=Inches(8.9))
caixa_destaque(s, Inches(1.6), Inches(3.75), Inches(10.1), Inches(2.6), [
    ("Até aqui, ṁ era apenas um **dado de entrada** (o sumidouro da face interna).", 0),
    ("Mas, no equilíbrio, a queda de temperatura é **proporcional ao consumo**.", 0),
    ("Com h calibrado, o **termômetro vira um medidor de vazão**: 1 K ≈ 0,062 kg/h.", 0),
], tam=22)

# ============ 6. Bônus e aplicação prática ============
s = novo_slide("Bônus: por que a PINN responde a vazão", "6 · Aplicação", notas=(
    "[10:45–12:00] A motivação é prática. Medir consumo de GLP é caro: medidores mássicos custam caro e balanças "
    "quebram com os impactos na troca do botijão. Sensores de temperatura são baratos. A PINN responde a vazão porque "
    "o problema inverso é natural para ela: troco a incógnita, de h para ṁ, como uma variável treinável, e a mesma rede "
    "ajusta a física aos dados do sensor, sem laço externo de otimização. O fluxo de uso tem duas etapas: calibração, "
    "com consumo conhecido, para achar h; e monitoramento, com h conhecido, para estimar ṁ."))
texto(s, Inches(0.5), Inches(1.35), Inches(6.1), Inches(0.5), "Motivação", tam=20, cor=VERDE, negrito=True)
texto(s, Inches(0.5), Inches(1.9), Inches(6.1), Inches(2.4), [
    "medidores mássicos (Coriolis): **caros** para uso disperso",
    "balança com célula de carga: **danificada** pelos impactos na troca do botijão",
    "sensor de temperatura: **barato**, sem contato com o gás",
], tam=17)
texto(s, Inches(0.5), Inches(4.0), Inches(6.1), Inches(0.5), "Por que a PINN responde ṁ?", tam=20, cor=VERDE,
      negrito=True)
texto(s, Inches(0.5), Inches(4.55), Inches(6.1), Inches(2.3), [
    "a incógnita μ = ṁ/ṁ_nom é uma **variável treinável** (como h antes)",
    "a física (EDP + faces) amarra ṁ à **forma e ao nível** da curva medida",
    "um único treino ajusta modelo e parâmetro: **sem laço externo**",
], tam=17)
for k, (tit, linhas, cor) in enumerate([
    ("1 · Calibração", ["ṁ conhecido (balança, só no ensaio)", "PINN inversa → **h** da instalação"], AZUL),
    ("2 · Monitoramento", ["h conhecido", "PINN inversa → **ṁ** e massa ṁ·Δt"], LARANJA)]):
    cy = Inches(1.55 + k * 2.65)
    retangulo(s, Inches(7.1), cy, Inches(5.8), Inches(2.2), CINZA_CLARO, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    retangulo(s, Inches(7.1), cy, Inches(0.12), Inches(2.2), cor)
    texto(s, Inches(7.4), cy + Inches(0.15), Inches(5.4), Inches(0.5), tit, tam=21, cor=cor, negrito=True)
    texto(s, Inches(7.4), cy + Inches(0.8), Inches(5.4), Inches(1.3), linhas, tam=17)
a = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(9.7), Inches(3.8), Inches(0.6), Inches(0.38))
a.fill.solid(); a.fill.fore_color.rgb = VERDE; a.line.fill.background()
texto(s, Inches(7.1), Inches(6.45), Inches(5.8), Inches(0.5), "caso estudado: botijão de aço, 1 sensor de superfície",
      tam=14, alinh=PP_ALIGN.CENTER)

# ============ 7. Simulação da vazão ============
s = novo_slide("Simulação da vazão: resultados", "7 · Vazão", notas=(
    "[12:00–13:15] Com 6 horas de medição, o consumo saiu com 0,08 % de erro, partindo de um chute 75 % abaixo. Com 1 "
    "hora, 1,6 %. O ponto crítico é o viés do sensor: 0,2 K de erro sistemático deram 6,8 % de erro, exatamente o que a "
    "sensibilidade linear prevê, e o viés não diminui com mais leituras. Integrado no mês, isso seria um consumo "
    "fantasma de 9 kg, quase um botijão. A solução proposta é o auto-zero nos períodos sem consumo, feito ajustando o "
    "modelo com ṁ igual a zero, que reduz esse erro para menos de 1 kg/mês."))
imagem(s, PROJ / "fig07_bonus_consumo.png", Inches(0.35), Inches(1.3), w=Inches(12.6))
tabela(s, Inches(0.45), Inches(4.85), Inches(7.0), [
    ["Caso (aço, h calibrado)", "ṁ estimado", "Erro", "Massa em 6 h"],
    ["6 h, 24 leituras", "0,1998 kg/h", "0,08 %", "1,199 kg"],
    ["1 h, 12 leituras", "0,1968 kg/h", "1,6 %", "1,181 kg"],
    ["6 h, viés de +0,2 K", "0,1863 kg/h", "6,8 %", "1,118 kg"],
], [2.6, 1.6, 1.1, 1.7], tam=13)
caixa_destaque(s, Inches(7.75), Inches(4.85), Inches(5.2), Inches(1.85), [
    ("O **viés** é o ponto crítico: 0,2 K → ≈ 9 kg/mês de consumo fantasma.", 0),
    ("Auto-zero diário (ajuste com ṁ = 0): 0,02 K → **≈ 0,9 kg/mês**.", 0)], tam=14)

# ============ 8. Próximos passos ============
s = novo_slide("Conclusões, limitações e próximos passos", "8 · Próximos", notas=(
    "[13:15–14:30] Resumindo: no aço, a capacitância global basta para o problema direto, e a PINN só faz sentido "
    "com a separação de escalas. No compósito, o modelo distribuído é necessário, mas diferenças finitas resolvem em "
    "menos de um segundo. A vantagem real da PINN está nos problemas inversos. As limitações estão à esquerda; a maior "
    "omissão é a resistência do lado do líquido, que não muda o balanço na superfície mas muda a temperatura inferida "
    "do GLP. A agenda segue a disciplina dos estudos comparativos: uma variável por vez, até a validação em bancada."))
texto(s, Inches(0.5), Inches(1.3), Inches(6.2), Inches(0.5), "Quando a PINN é necessária?", tam=19, cor=VERDE,
      negrito=True)
texto(s, Inches(0.5), Inches(1.8), Inches(6.2), Inches(2.1), [
    "**aço (Bi ≪ 0,1):** capacitância global resolve; PINN exige separação de escalas",
    "**compósito (Bi > 0,1):** modelo distribuído necessário, mas DF leva < 1 s",
    "**vantagem real: problemas inversos** (h, ṁ) com um sensor",
], tam=15)
texto(s, Inches(0.5), Inches(3.95), Inches(6.2), Inches(0.5), "Limitações (o que o modelo ignora)", tam=19,
      cor=VERDE, negrito=True)
texto(s, Inches(0.5), Inches(4.45), Inches(6.2), Inches(2.5), [
    "resistência do lado do líquido: 0,09–0,26 K; τ +3 a 8 %",
    "região da parede em contato com o vapor",
    "h constante (convecção ∝ ΔT^¼, radiação ∝ T³); vento",
    "propano puro; massa constante; consumo constante; dados sintéticos",
], tam=14)
tabela(s, Inches(7.0), Inches(1.35), Inches(6.0), [
    ["", "Próximo passo (uma variável por vez)"],
    ["1", "h(T_s) com emissividade por tipo de recipiente"],
    ["2", "consumo intermitente, recuperação e auto-zero"],
    ["3", "ambiente radiativo e ciclo diário do ar"],
    ["4", "nível do líquido e C variável (tira de sensores)"],
    ["5", "composição propano/butano (Raoult)"],
    ["6", "condensação e gelo como diagnóstico"],
    ["7", "fusão das estimativas de massa (Kalman)"],
    ["8", "PINN paramétrica embarcada + bancada com balança"],
], [0.5, 5.5], tam=13, alt_linha=0.5)

# ============ 9. Agradecimentos ============
s = prs.slides.add_slide(BLANK)
contador["n"] += 1
retangulo(s, 0, 0, W, H, VERDE)
retangulo(s, 0, Inches(4.6), W, Inches(0.1), AMARELO)
texto(s, Inches(0.8), Inches(1.4), Inches(11.7), Inches(1.2), "Obrigado!", tam=54, cor=BRANCO, negrito=True)
texto(s, Inches(0.8), Inches(2.7), Inches(11.7), Inches(1.8), [
    ("Agradeço aos professores Daniel Jonas Dezan e Paulo de Souza Silva pela disciplina e pelo material do "
     "repositório HeatTransferPINN.", 0)], tam=22, cor=BRANCO)
texto(s, Inches(0.8), Inches(5.0), Inches(11.7), Inches(1.6), [
    ("Códigos, notebook e artigo:  github.com/engnivaldop/projeto-opcao3-pinns", 0),
    ("Perguntas?", 0)], tam=20, cor=AMARELO)
s.notes_slide.notes_text_frame.text = (
    "[14:30–15:00] Agradeço aos professores pela disciplina e pelo material. Os códigos, o notebook e o artigo estão "
    "no repositório. Fico à disposição para perguntas.")

saida = AQUI / "Apresentacao_Opcao3_Botijao_P13.pptx"
prs.save(saida)
print("salvo:", saida, "| slides:", len(prs.slides))
