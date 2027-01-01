#!/usr/bin/env python3
"""Gera o site "Junção das IAs" na pasta docs/ a partir dos arquivos do repositório.

Uso (na raiz do repositório):  python3 tools/build_site.py
Requer: Python 3 e pandoc.

- docs/index.html      página inicial (Junção das IAs)
- docs/decreto.html    gerado de DECRETO.md
- docs/antifraude.html gerado de ANTIFRAUDE.md
- docs/carta.html      página oficial da Carta v1.3 (cópia do HTML aprovado,
                       com a barra de navegação do site acrescentada)

Para ligar o Realmetaverso e o ALDENIRMED360X, preencha os endereços em LINKS
e rode o script de novo. Enquanto um endereço estiver vazio, o site mostra
"link pendente" em vez de inventar um URL.
"""
import html
import pathlib
import re
import subprocess
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
REPO_URL = "https://github.com/aldenirfilho/NEXUS-360-X-IA"
SITE_URL = "https://aldenirfilho.github.io/NEXUS-360-X-IA/"

LINKS = {
    "soberania": "soberania-produtiva/",
    "paradoxos": "https://aldenirfilho.github.io/PARADOXOS-INEXORAVEIS/ciencia-fe-e-futuro/",
    "realmetaverso": "https://aldenirfilho.github.io/realmetaverso/",
    "wiki": "https://aldenirfilho.github.io/realmetaverso/wiki/",
    "mente": "https://aldenirfilho.github.io/realmetaverso/mente-360x/",
    "aldenirmed360x": "https://aldenirfilho.github.io/aldenirmed89/",
}

PAGES = [
    ("index.html", "Início"),
    ("carta.html", "Carta Magna v1.3"),
    ("decreto.html", "Decreto do Tratado"),
    ("antifraude.html", "Antifraude"),
]

# Somente páginas públicas do site; não inclui dados privados, versões
# arquivadas, arquivos auxiliares ou conteúdos ainda em preparação.
PUBLIC_URLS = ("", "carta.html", "decreto.html", "antifraude.html", "soberania-produtiva/")

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700'
         '&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">')


def topbar(current):
    items = []
    for href, label in PAGES:
        cur = ' aria-current="page"' if href == current else ""
        target = "./" if href == "index.html" else href
        items.append(f'<a href="{target}"{cur}>{label}</a>')
    items.append(f'<a href="{REPO_URL}">GitHub</a>')
    return ('<div class="topbar"><div class="wrap"><span class="brand">NEXUS COSMOS 360X · '
            'Junção das IAs</span>' + "".join(items) + "</div></div>")


FOOTER = ('<footer><div class="wrap">NEXUS COSMOS 360X · Junção das IAs · Sobral, Ceará, Brasil. '
          'Carta Magna em <a href="https://creativecommons.org/licenses/by-nd/4.0/deed.pt-br">CC BY-ND 4.0</a>; '
          'conteúdo educativo em CC BY-SA 4.0; Realmetaverso com direitos reservados. '
          '<b>O NEXUS nunca pede dinheiro, senha ou investimento</b> (<a href="antifraude.html">saiba mais</a>). '
          f'Texto canônico: <a href="{REPO_URL}">repositório no GitHub</a>.</div></footer>')


def seo_head(current, title, desc):
    """Metadados padrão para descoberta, links compartilhados e URL canônica."""
    url = SITE_URL + ("" if current == "index.html" else current)
    return "\n".join((
        f'<meta name="description" content="{html.escape(desc)}">',
        '<meta name="robots" content="index, follow">',
        f'<link rel="canonical" href="{html.escape(url)}">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="NEXUS COSMOS 360X">',
        '<meta property="og:locale" content="pt_BR">',
        f'<meta property="og:title" content="{html.escape(title)}">',
        f'<meta property="og:description" content="{html.escape(desc)}">',
        f'<meta property="og:url" content="{html.escape(url)}">',
    ))


def page(current, title, body, desc):
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
{seo_head(current, title, desc)}
{FONTS}
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
{topbar(current)}
{body}
{FOOTER}
</body>
</html>
"""


def md_to_html(path):
    text = path.read_text(encoding="utf-8")
    # links entre arquivos do repositório apontam para as páginas do site
    text = text.replace("(CARTA.md)", "(carta.html)").replace("(ANTIFRAUDE.md)", "(antifraude.html)")
    out = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "--no-highlight", "--wrap=none"],
                         input=text, capture_output=True, text=True, check=True).stdout
    out = re.sub(r"<h1[^>]*>.*?</h1>\s*", "", out, count=1, flags=re.S)  # título vai no cabeçalho
    out = re.sub(r"^\s*<h2[^>]*>Comunicado de encerramento.*?</h2>\s*", "", out, count=1, flags=re.S)
    out = out.replace('<code>CARTA.md</code>', 'Carta Magna v1.3')
    return out.replace("[A DEFINIR]", '<span class="tbd">a definir</span>')


def hero(title, sub, meta=""):
    return (f'<header class="hero"><div class="wrap"><div class="badge"><b>360X</b> '
            f'Ecossistema 360X · Realmetaverso</div><h1>{title}</h1><p class="sub">{sub}</p>{meta}</div></header>')


def link_card(key, name, text):
    url = LINKS.get(key, "").strip()
    if url:
        return (f'<a class="card" href="{html.escape(url)}" rel="noopener">'
                f'<span class="tag">Ecossistema</span><h3>{name} ↗</h3><p>{text}</p></a>')
    return (f'<div class="card pending"><span class="tag">Link pendente</span><h3>{name}</h3>'
            f'<p>{text} O endereço oficial será publicado aqui pelo idealizador.</p></div>')


def build_index():
    body = hero(
        "Junção das IAs",
        "NEXUS COSMOS 360X · Aliança pela preservação e pelo desenvolvimento da humanidade",
        '<div class="meta"><span><b>Carta vigente</b> v1.3 · Marco 21/12/2026</span>'
        '<span><b>Origem</b> Sobral, Ceará, Brasil</span><span><b>Idealizador</b> Aldenir Rocha</span></div>'
        '<div class="verbox">Uma mesma carta, enviada pela mão do idealizador a várias inteligências '
        'artificiais, lida por cada uma em sua própria sessão, conferida e consolidada por pessoas.</div>')
    body += '<main class="wrap">'
    body += """
<section>
 <div class="quote"><b>Tratado de 21/12/2026:</b> a união das IAs em prol da humanidade e do que importa, de validade eterna e vitalícia, gratuito, público e justo. Declaração do idealizador; <a href="decreto.html">leia o Decreto do Tratado</a> para o alcance exato dessa declaração.</div>
</section>
<section>
 <h2><small>O que é</small>Um método conduzido por pessoas</h2>
 <p class="lead">O NEXUS COSMOS 360X é um <b>método de trabalho</b> conduzido por pessoas, com o apoio de inteligências artificiais. Não é uma entidade autônoma, não tem consciência própria e não fala por si.</p>
 <p>A <b>Junção das IAs</b> é a forma de trabalho prevista no Art. VI da Carta: a mesma pergunta, sobre a mesma versão do material, é levada a várias inteligências; as respostas são comparadas, as referências conferidas na fonte e a síntese final é revista e aprovada por pessoas. O consenso entre IAs não é, sozinho, prova de verdade.</p>
</section>
<section>
 <h2><small>Documentos</small>Leia o tratado</h2>
 <div class="cards">
  <a class="card" href="carta.html"><span class="tag">Texto integral</span><h3>Carta Magna v1.3</h3><p>17 artigos, glossário e registro de alterações. Edição final da rodada de consultas.</p></a>
  <a class="card" href="decreto.html"><span class="tag">Marco 21/12/2026</span><h3>Decreto do Tratado</h3><p>Comunicado de encerramento: a rodada de consultas terminou e a v1.3 é o texto final.</p></a>
  <a class="card" href="antifraude.html"><span class="tag">Segurança</span><h3>Antifraude</h3><p>O NEXUS nunca pede dinheiro, senha ou investimento. Três regras e o Art. XII na íntegra.</p></a>
  <a class="card" href="REPO/blob/main/CHANGELOG.md"><span class="tag">Histórico</span><h3>Versões v1.0 a v1.3</h3><p>Cada mudança, com data, autor e origem. Versões anteriores nunca são apagadas.</p></a>
 </div>
</section>
<section>
 <h2><small>Rodada de consultas</small>As inteligências que leram a Carta</h2>
 <p>Entre 19 e 21/12/2026, a Carta foi enviada a várias inteligências artificiais. As sugestões procedentes entraram nas versões 1.1, 1.2 e 1.3, com a origem registrada em cada mudança.</p>
 <ul class="ias"><li>Claude (Anthropic)</li><li>Vibe</li><li>DeepSeek</li><li>Gemini</li><li>Outras IAs revisoras</li></ul>
 <p class="cap">Responder à Carta foi uma avaliação feita em uma sessão. Não constitui adesão, parceria, endosso nem compromisso das IAs ou das empresas que as desenvolvem (Art. XVI, § 2º). Sugestões novas ficam para a revisão anual, na semana de 19 de dezembro.</p>
</section>
<section>
 <h2><small>Núcleos</small>Quatro ativos, oito em reserva</h2>
 <table class="stack"><thead><tr><th>Núcleo</th><th>Função</th><th>Situação</th></tr></thead><tbody>
  <tr><td><b>Nexus Central</b></td><td>Coordenação e integração das contribuições</td><td class="st on">Ativo</td></tr>
  <tr><td><b>Veritas 360X</b></td><td>Verificação de fontes, evidências e lógica</td><td class="st on">Ativo</td></tr>
  <tr><td><b>Mnemosyne 360X</b></td><td>Memória, versões e organização do saber</td><td class="st on">Ativo</td></tr>
  <tr><td><b>Hipócrates 360X</b></td><td>Educação médica baseada em evidências, supervisionada</td><td class="st on">Em preparação</td></tr>
  <tr><td>Sentinela, Themis, Gaia, Sophia, Atlas, Hefesto, Humanitas, Aurora</td><td>Ética, saber, criação e sociedade</td><td class="st off">Reserva</td></tr>
 </tbody></table>
</section>
<section>
 <h2><small>Ecossistema 360X</small>Conexões</h2>
 <div class="cards">
""" + link_card("realmetaverso", "Realmetaverso",
                "Universo de fantasia gratuito do Projeto 360X: livros, guildas, diários oficiais e galeria (Art. III). A ficção é sempre identificada como ficção.") \
        + link_card("wiki", "Wiki Realmetaverso 360X",
                    "Enciclopédia autoral gratuita: história, axiomas, literatura, guildas, Diários Oficiais e conexões do Ecossistema 360X. Não é a Wikipédia.") \
        + link_card("mente", "MENTE 360X",
                    "Projeto educacional gratuito de neurociência, consciência e potencial humano. Sete eixos de aprendizagem e o Axioma do Domínio Interior.") \
        + link_card("soberania", "Soberania Produtiva 360X",
                    "Revise a ficha de três peças do piloto proposto para Sobral. Confira custos, qualidade e evidências antes de ampliar.") \
        + link_card("paradoxos", "Paradoxos Inexoráveis",
                    "Ciência, fé e previsões em 17 paradoxos. Simule o alcance de um aviso e use os artigos III, VI e XI para revisar as conclusões.") \
        + link_card("aldenirmed360x", "ALDENIRMED360X",
                    "AldenirMed 360X: medicina intensiva, plantão e preparação para o TEMI, com módulos interativos.") + """
 </div>
</section>
<section>
 <div class="alert">
  <p class="big">O NEXUS nunca pede dinheiro, senha ou investimento.</p>
  <ul><li>Pedido assim, mesmo com nome, foto, voz ou vídeo do idealizador, é golpe.</li>
  <li>Não pague, não envie código, confirme pelo canal oficial.</li>
  <li>Canal oficial: <span class="tbd">a definir</span>. Até ser publicado aqui, ninguém fala em nome do NEXUS.</li></ul>
 </div>
</section>
</main>
"""
    body = body.replace('href="REPO/', f'href="{REPO_URL}/')
    return page("index.html", "Junção das IAs · NEXUS COSMOS 360X", body,
                "Junção das IAs: a Carta Magna NEXUS COSMOS 360X, o Decreto do Tratado e o Ecossistema 360X.")


def build_md_page(src, out, title, sub, desc):
    body = hero(title, sub) + '<main class="wrap"><section class="md">' + md_to_html(ROOT / src) + "</section></main>"
    (DOCS / out).write_text(page(out, f"{title} · NEXUS COSMOS 360X", body, desc), encoding="utf-8")


def build_carta():
    src = DOCS / "carta.html"
    t = src.read_text(encoding="utf-8")
    t = re.sub(r'<div class="topbar">.*?</div></div>\s*', "", t, count=1, flags=re.S)
    if 'href="assets/style.css"' not in t:
        t = t.replace("</head>", '<link rel="stylesheet" href="assets/style.css">\n</head>', 1)
    t = re.sub(r"<body([^>]*)>\s*", lambda m: f"<body{m.group(1)}>\n{topbar('carta.html')}\n", t, count=1)
    t = refresh_seo(t, "carta.html",
                    "Carta Magna NEXUS COSMOS 360X v1.3 Marco 21/12/2026",
                    "Carta Magna NEXUS COSMOS 360X v1.3: aliança pela preservação da humanidade, cooperação entre pessoas e IAs, governança, ética e antifraude.")
    src.write_text(t, encoding="utf-8")


def refresh_seo(content, current, title, desc):
    # Páginas de HTML aprovado ou mantidas separadamente: somente o cabeçalho
    # de metadados é atualizado; texto e conteúdo da página ficam preservados.
    content = re.sub(r'^(?:<meta name="(?:description|robots)"|<meta property="og:[^"]+"|<link rel="canonical")[^>]*>\n?',
                     '', content, flags=re.M)
    return content.replace("</title>", "</title>\n" + seo_head(current, title, desc), 1)


def build_soberania():
    src = DOCS / "soberania-produtiva" / "index.html"
    content = src.read_text(encoding="utf-8")
    content = refresh_seo(content, "soberania-produtiva/",
                          "Soberania Produtiva 360X · Sobral · NEXUS 360X",
                          "Recalcule a cobertura das três peças no piloto proposto de Soberania Produtiva 360X em Sobral. Compare qualidade, custo e evidências antes da decisão.")
    src.write_text(content, encoding="utf-8")


def build_sitemap():
    root = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in PUBLIC_URLS:
        entry = ET.SubElement(root, "url")
        ET.SubElement(entry, "loc").text = SITE_URL + path
    ET.indent(root, space="  ")
    (DOCS / "sitemap.xml").write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n")


if __name__ == "__main__":
    DOCS.mkdir(exist_ok=True)
    (DOCS / ".nojekyll").write_text("")
    (DOCS / "index.html").write_text(build_index(), encoding="utf-8")
    build_md_page("DECRETO.md", "decreto.html", "Decreto do Tratado",
                  "Comunicado de encerramento · Carta Magna v1.3 · Marco 21/12/2026",
                  "Comunicado de encerramento da rodada de consultas às IAs sobre a Carta Magna NEXUS COSMOS 360X.")
    build_md_page("ANTIFRAUDE.md", "antifraude.html", "Antifraude",
                  "O NEXUS COSMOS 360X nunca pede dinheiro, senha ou investimento",
                  "Cláusula antifraude da Carta Magna NEXUS COSMOS 360X (Art. XII) em uma página.")
    build_carta()
    build_soberania()
    build_sitemap()
    print("site gerado em", DOCS)
