# 📐 PyLat — Validador e Gerador de Grafos de Conhecimento para Código

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Framework: Typer](https://img.shields.io/badge/CLI-Typer-red.svg)](https://typer.tiangolo.com/)
[![Graphics: NetworkX](https://img.shields.io/badge/Network-NetworkX-green.svg)](https://networkx.org/)

**PyLat** é uma ferramenta CLI (Interface de Linha de Comando) desenvolvida em Python para criar, analisar e validar **Grafos de Conhecimento** a partir do código-fonte e arquivos de documentação Markdown do seu projeto. 

Inspirada no conceito de `latmd`, a ferramenta conecta o mundo do código estático com a documentação em linguagem natural, garantindo que suas referências explicativas nunca fiquem desatualizadas. É a ferramenta perfeita para desenvolvedores, arquitetos de software e, especialmente, para fornecer contexto hiper-estruturado e validado para **IAs e LLMs** trabalharem no seu projeto.

---

## 🚀 Principais Funcionalidades

* 🔍 **Varredura Estática Inteligente (AST):** Analisa recursivamente arquivos Python usando o módulo nativo de Árvore Sintática Abstrata (`ast`), detectando e catalogando arquivos, classes e funções.
* 📝 **Mapeamento de Documentação:** Identifica conexões bidirecionais e referências explícitas dentro de arquivos Markdown usando a sintaxe clássica de WikiLinks `[[caminho/do/arquivo.py#NomeDoSimbolo]]`.
* 🛡️ **Validação de Sincronização (`check`):** Compara automaticamente a documentação com o código e aponta referências quebradas (links que apontam para arquivos, funções ou classes que foram deletados ou renomeados).
* 💾 **Exportação Estruturada para IA (`export`):** Gera um arquivo JSON contendo a estrutura de rede do grafo (nós e conexões) no formato `node-link-data` do NetworkX. Ideal para contextualização precisa de LLMs (como GPT, Claude, Gemini).
* 🎨 **Interface Rica no Terminal:** Utiliza a biblioteca `Rich` para exibir tabelas estilizadas, animações de carregamento e relatórios coloridos de erros ou sucessos diretamente no terminal.

---

## 🛠️ Configuração e Instalação

Siga os passos abaixo para preparar seu ambiente local e começar a usar o **PyLat**.

### 1. Criar e Ativar Ambiente Virtual (Recomendado)

No terminal do seu sistema operacional (Windows/Linux/macOS), navegue até a pasta do projeto e execute:

```bash
# Criar ambiente virtual
python -m venv .venv

# Ativar ambiente virtual (Windows)
.venv\Scripts\activate

# Ativar ambiente virtual (Linux/macOS)
source .venv/bin/activate
```

### 2. Instalar Dependências

Instale os pacotes principais utilizados pelo PyLat (`typer`, `networkx` e `rich`):

```bash
pip install -r requirements.txt
```

---

## 💡 Como Funciona? (Sintaxe de Referência)

Para criar conexões no seu Grafo de Conhecimento, você simplesmente escreve documentação normal em Markdown (`.md`) e referencia arquivos e símbolos do código usando **colchetes duplos** `[[ ... ]]`.

### Exemplos de Sintaxe de Referência:

1. **Referência a um Arquivo de Código Completo:**
   ```markdown
   Veja a lógica central de validação no arquivo [[latpy.py]].
   ```

2. **Referência a uma Classe Específica:**
   ```markdown
   Para realizar operações financeiras, utilizamos a classe [[calculadora.py#CalculadoraFinanceira]].
   ```

3. **Referência a um Método ou Função:**
   ```markdown
   A soma dos valores é computada através da função [[calculadora.py#somar]].
   ```

Quando o PyLat varre o projeto, ele cria nós para cada um desses arquivos e símbolos e estabelece conexões direcionadas (arestas) das páginas de documentação para o código correspondente.

---

## 📖 Guia de Uso da CLI

O PyLat disponibiliza uma interface CLI elegante baseada em comandos. Veja como utilizar cada um deles:

### 1. `init` — Inicializar a Estrutura Básica

Cria um arquivo inicializador `latpy_config.md` que serve como ponto de partida da sua base de conhecimento ligada ao código.

```bash
python latpy.py init
```

* **Saída esperada:** Um novo arquivo `latpy_config.md` é criado com instruções básicas de uso.

### 2. `check` — Validar Integridade e Links

Analisa o diretório especificado, mapeia todos os arquivos Python/Markdown e verifica se há algum link quebrado (referências na documentação que não existem fisicamente no código).

```bash
# Validar o diretório atual
python latpy.py check

# Validar um diretório específico
python latpy.py check /caminho/do/projeto
```

* **Sucesso (Verde):** Se todos os links estiverem perfeitamente corretos e apontando para arquivos e símbolos existentes.
* **Falha (Vermelho):** Exibe uma tabela limpa e bem organizada com o arquivo Markdown de origem e o link quebrado para que você possa corrigi-lo imediatamente.

### 3. `export` — Gerar o Grafo de Conhecimento para IA

Exporta toda a topologia estrutural do grafo de conhecimento (arquivos, classes, funções e seus respectivos links e dependências) para um arquivo JSON legível por humanos e ideal para IAs interpretarem.

```bash
# Exportar para o arquivo padrão (grafo_projeto.json)
python latpy.py export

# Exportar para um arquivo personalizado
python latpy.py export --output meu_grafo.json
```

---

## 📊 Estrutura do JSON Exportado

O arquivo JSON exportado segue a especificação padrão de dados de rede, mapeando `nodes` (nós) e `edges` (arestas/conexões):

```json
{
    "directed": true,
    "multigraph": false,
    "graph": {},
    "nodes": [
        {
            "tipo": "codigo",
            "id": "calculadora.py#somar"
        },
        {
            "tipo": "codigo",
            "id": "calculadora.py#CalculadoraFinanceira"
        },
        {
            "tipo": "documento",
            "id": "documentacao.md"
        }
    ],
    "edges": [
        {
            "source": "documentacao.md",
            "target": "calculadora.py#CalculadoraFinanceira"
        },
        {
            "source": "documentacao.md",
            "target": "calculadora.py#somar"
        }
    ]
}
```

---

## 📁 Estrutura do Repositório

```struct
PyLat/
│
├── calculadora.py         # Exemplo de código Python (Classe e Função)
├── documentacao.md        # Exemplo de documentação Markdown com links [[...]]
├── latpy.py               # Código-fonte principal da CLI PyLat
├── grafo_projeto.json     # Saída JSON gerada pelo export
├── latpy_config.md        # Configuração/template gerado pelo comando `init`
└── README.md              # Este guia de documentação
```

---

## 🔮 Futuras Melhorias & Roadmap

- [ ] **Suporte a Múltiplas Linguagens:** Expandir o parser sintático para suportar TypeScript, JavaScript, Rust e Go.
- [ ] **Visualização Interativa:** Interface web interativa nativa para visualizar o grafo gerado em 3D ou 2D (usando D3.js ou PyVis).
- [ ] **Extensão para VS Code:** Integração automática com o editor para autocompletar os links `[[...]]` e destacar links quebrados em tempo real.
- [ ] **Integração CI/CD:** Plugin nativo para o GitHub Actions bloquear Pull Requests que quebrem a sincronia entre documentação e código.

---

Desenvolvido com 🧠 e 🐍 para ajudar desenvolvedores e IAs a navegarem em sistemas complexos com clareza.
