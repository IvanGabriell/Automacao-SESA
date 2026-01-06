# 🏥 Gerador de Diárias - SESA/CE

> **Sistema de Automação de Documentos Oficiais** > *Secretaria da Saúde do Estado do Ceará*

Este software é uma solução desktop desenvolvida para automatizar a criação, formatação e cálculo de relatórios de diárias para servidores da  **Secretaria da Saúde do Estado do Ceará (SESA)** . Ele elimina o trabalho manual repetitivo, garante a padronização visual conforme as normas do estado e minimiza erros de cálculo financeiro.

---

## 🚀 Funcionalidades Principais

O sistema foi projetado com foco em **agilidade** e  **experiência do usuário (UX)** :

* **📂 Importação Inteligente:** Leitura automática de planilhas Excel (`.xlsx`), detectando colunas e dados dos servidores.
* **✏️ Editor Interativo:** Interface moderna (Modo Escuro) que permite visualizar, editar e excluir dados antes da geração do documento.
* **🧮 Cálculos Automáticos:**
  * **Cálculo de QTE:** O sistema infere a quantidade de diárias lendo o texto do campo "Dias" (ex: "02, 03 e 04" converte automaticamente para QTE 3.0).
  * **Cálculo Financeiro:** Alterar a QTE ou o Valor Unitário atualiza o Valor Total instantaneamente.
* **📄 Geração de PDF Oficial:** Produz documentos PDF com layout fiel à identidade visual do Governo do Ceará (Cabeçalho, Rodapé e Assinaturas posicionados milimetricamente).
* **⚡ Ajustes em Lote:** Permite alterar o valor da diária para todos os servidores da lista com um único clique.

---

## 📦 Como Usar (Para o Usuário Final)

Este software não requer instalação. Ele funciona diretamente via  **Executável (.exe)** .

### 1. Preparação

Certifique-se de que a pasta do programa (no Pen Drive ou Computador) contenha os seguintes arquivos essenciais:

* `GeradorSESA.exe` (O aplicativo)
* `config_gerador_sesa.json` (Arquivo que salva suas preferências)

### 2. Passo a Passo

1. **Abrir:** Clique duas vezes em `GeradorSESA.exe`.
2. **Configurar Cabeçalho:**
   * Preencha o  **NUP** ,  **Data** , **Lotação** e selecione o  **Mês de Referência** .
   * No campo  **Municípios** , digite as cidades de destino.
3. **Importar Dados:**
   * Clique em **"📂 Importar Excel"** e selecione a planilha de diárias.
   * *Opcional:* Se precisar adicionar alguém que não estava na planilha, clique em  **"➕ Adicionar Manual"** .
4. **Conferir e Editar:**
   * A tabela mostrará os dados.
   * **Para Editar:** Dê um **duplo clique** sobre o nome do servidor. Uma janela abrirá para ajustar valores, dias ou nomes.
   * **Para Excluir:** Selecione a linha e aperte a tecla `DELETE` no teclado.
5. **Gerar Documento:**
   * Clique no botão  **"🚀 Gerar PDFs"** .
   * O sistema avisará quando concluir e abrirá a pasta onde o arquivo foi salvo automaticamente.

---

## 🛠️ Instalação e Desenvolvimento (Para Desenvolvedores)

Se você deseja alterar o código fonte ou gerar uma nova versão do executável, siga as instruções abaixo.

### Pré-requisitos

* Python 3.10 ou superior
* Git

### Instalação das Dependências

1. Clone o repositório ou extraia os arquivos.
2. Crie um ambiente virtual (recomendado):
   **Bash**

   ```
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. Instale as bibliotecas necessárias:
   **Bash**

   ```
   pip install customtkinter packaging pillow reportlab openpyxl pyinstaller
   ```

### Estrutura do Projeto

A arquitetura segue o padrão **MVC (Model-View-Controller)** para facilitar a manutenção:

```
GERADOR_SESA/
│
├── controllers/        # Lógica de controle e geração de PDF
│   └── pdf_controller.py
│
├── models/             # Leitura e processamento de dados (Excel)
│   └── excel_reader.py
│
├── views/              # Interface Gráfica (CustomTkinter)
│   └── main_window_ctk.py
│
├── templates/          # Imagens e assets (Logos, Rodapés)
│   ├── image.png
│   ├── rodape-sem_fundo.png
│   └── layout_estado.png
│
├── utils/              # Funções auxiliares de formatação
│   └── helpers.py
│
├── main.py             # Ponto de entrada da aplicação
└── config_gerador_sesa.json
```

### 🔨 Como Compilar (Gerar o .exe)

Para criar o executável final para distribuição (Windows):

1. Abra o terminal na raiz do projeto.
2. Execute o comando do PyInstaller:

**Bash**

```
pyinstaller --noconsole --onefile --name="GeradorSESA" --add-data "templates;templates" --icon="templates/image.png" main.py
```

* **--noconsole:** Não abre a tela preta do terminal.
* **--onefile:** Gera um único arquivo .exe.
* **--add-data:** Inclui a pasta de imagens dentro do executável.

O arquivo final estará na pasta `dist/`.

---

## 🛡️ Tecnologias Utilizadas

* [Python](https://www.python.org/): Linguagem base.
* [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter): Para a interface gráfica moderna e responsiva.
* [ReportLab](https://www.reportlab.com/): Motor robusto para geração e desenho de PDFs "pixel-perfect".
* [OpenPyXL](https://openpyxl.readthedocs.io/): Leitura e manipulação de arquivos Excel.

---

## 📝 Licença e Créditos

Desenvolvido por **Ivan Gabriel** para uso interno na Secretaria da Saúde do Estado do Ceará.
*Todos os direitos sobre a identidade visual pertencem ao Governo do Estado do Ceará.*

## ⚖️ Aviso Legal e Créditos

Este software foi desenvolvido **voluntariamente** por **Ivan Gabriel** como um projeto de iniciativa pessoal para fins de **aprendizado, portfólio e contribuição tecnológica**.

* **Natureza do Projeto:** Trabalho voluntário (não remunerado) visando otimização de processos.
* **Isenção de Responsabilidade:** Este software não é um produto oficial comercializado pelo Governo do Estado do Ceará. Ele é uma ferramenta de automação auxiliar.
* **Propriedade Intelectual:** O código-fonte pertence ao desenvolvedor, enquanto os **ativos visuais (Logos, Brasões)** são de propriedade exclusiva do Governo do Estado do Ceará e são utilizados aqui estritamente para fins de identificação no contexto da ferramenta.

**Desenvolvedor:** https://github.com/IvanGabriell
