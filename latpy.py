import os
import re
import ast
import json
import typer
import networkx as nx
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="LatPy - Validador e Gerador de Grafos de Conhecimento para Código.")
console = Console()

LINK_PATTERN = re.compile(r'\[\[(.*?)\]\]')

def scan_python_symbols(diretorio_raiz: str) -> set:
    simbolos_encontrados = set()
    for root, _, files in os.walk(diretorio_raiz):
        if any(p in root for p in ['.git', '.venv', '__pycache__', 'env']):
            continue
        for file in files:
            if file.endswith(".py") and file != "latpy.py":
                caminho_completo = os.path.join(root, file)
                caminho_relativo = os.path.relpath(caminho_completo, diretorio_raiz).replace("\\", "/")
                simbolos_encontrados.add(caminho_relativo)
                
                try:
                    with open(caminho_completo, "r", encoding="utf-8") as f:
                        codigo_fonte = f.read()
                    árvore_sintática = ast.parse(codigo_fonte)
                    for node in ast.walk(árvore_sintática):
                        if isinstance(node, ast.ClassDef):
                            simbolos_encontrados.add(f"{caminho_relativo}#{node.name}")
                        elif isinstance(node, ast.FunctionDef):
                            simbolos_encontrados.add(f"{caminho_relativo}#{node.name}")
                except Exception:
                    pass
    return simbolos_encontrados

def scan_markdown_links(diretorio_raiz: str) -> dict:
    documentos = {}
    for root, _, files in os.walk(diretorio_raiz):
        if any(p in root for p in ['.git', '.venv', 'env']):
            continue
        for file in files:
            if file.endswith(".md"):
                caminho_completo = os.path.join(root, file)
                caminho_relativo = os.path.relpath(caminho_completo, diretorio_raiz).replace("\\", "/")
                with open(caminho_completo, 'r', encoding='utf-8') as f:
                    conteudo = f.read()
                    links = LINK_PATTERN.findall(conteudo)
                    documentos[caminho_relativo] = links
    return documentos

def construir_grafo(path: str):
    """Função utilitária para centralizar a criação do Grafo."""
    simbolos_codigo = scan_python_symbols(path)
    docs_links = scan_markdown_links(path)
    
    grafo = nx.DiGraph()
    for simbolo in simbolos_codigo:
        grafo.add_node(simbolo, tipo="codigo")
        
    erros = []
    for doc, links in docs_links.items():
        grafo.add_node(doc, tipo="documento")
        for link in links:
            grafo.add_edge(doc, link)
            if link not in simbolos_codigo:
                erros.append({"doc": doc, "link_quebrado": link})
                
    return grafo, erros

@app.command()
def check(path: str = typer.Argument(".", help="Caminho para o projeto")):
    """Analisa o projeto e valida a integridade do Grafo de Conhecimento."""
    console.print(f"🔍 [bold blue]Analisando o projeto em:[/bold blue] {path}\n")
    
    with console.status("[bold green]Mapeando projeto...[/bold green]"):
        grafo, erros_encontrados = construir_grafo(path)

    console.print(f"✅ [bold green]Grafo Construído![/bold green] {grafo.number_of_nodes()} nós e {grafo.number_of_edges()} conexões.\n")

    if erros_encontrados:
        console.print("[bold red]❌ Foram encontrados links quebrados na sua documentação![/bold red]")
        table = Table("Arquivo Markdown", "Referência Quebrada (Não encontrada no código)")
        for erro in erros_encontrados:
            table.add_row(f"[yellow]{erro['doc']}[/yellow]", f"[red]{erro['link_quebrado']}[/red]")
        console.print(table)
        raise typer.Exit(code=1)
    else:
        console.print("[bold green]🎉 Sucesso! Sua documentação e seu código estão perfeitamente sincronizados.[/bold green]")

@app.command()
def export(path: str = typer.Argument(".", help="Caminho para o projeto"), 
           output: str = typer.Option("grafo_projeto.json", help="Arquivo de saída")):
    """Exporta o Grafo de Conhecimento em formato JSON para ser lido por IAs."""
    grafo, _ = construir_grafo(path)
    
    # Transforma o grafo do NetworkX em um formato JSON estruturado (Nós e Conexões)
    dados_grafo = nx.node_link_data(grafo)
    
    with open(output, "w", encoding="utf-8") as f:
        json.dump(dados_grafo, f, indent=4, ensure_ascii=False)
        
    console.print(f"💾 [bold green]Grafo exportado com sucesso para:[/bold green] {output}")

@app.command()
def init():
    """Inicializa a estrutura básica do LatPy."""
    with open("latpy_config.md", "w", encoding="utf-8") as f:
        f.write("# Configuração do LatPy\n\nUse sintaxe `[[arquivo.py#NomeDaClasse]]` para referenciar o código.")
    console.print("[bold green]✅ Arquivo latpy_config.md criado com sucesso![/bold green]")

if __name__ == "__main__":
    app()