import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from datetime import datetime
from models.excel_reader import ExcelReader
from controllers.pdf_controller import PDFController
from views.editor_window import EditorWindow

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gerador de Diárias - SESA CE")
        self.geometry("850x700")
        
        # Configuração de estilo
        self.configure(bg="#f0f0f0")
        
        # Inicializa controladores
        self.excel_reader = ExcelReader()
        self.pdf_controller = PDFController()
        
        # Variáveis de controle
        self.servidores = []
        self.arquivo_selecionado = tk.StringVar()
        self.dados_processo = {
            'nup': '',
            'lotacao': '',
            'mes_referencia': '',
            'municipios': '',
            'data_doc': datetime.now().strftime("%d/%m/%Y")
        }
        
        self._setup_ui()
        
    def _setup_ui(self):
        """Configura a interface principal"""
        # Frame principal com scroll
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(
            title_frame, 
            text="📋 Gerador de Diárias - SESA CE", 
            font=("Arial", 16, "bold")
        ).pack(side=tk.LEFT)
        
        ttk.Label(
            title_frame,
            text="Versão 2.1 - Regional de Saúde",
            font=("Arial", 8, "italic"),
            foreground="gray"
        ).pack(side=tk.RIGHT)
        
        # Frame para dados do documento
        frame_dados = ttk.LabelFrame(
            main_frame, 
            text="1. Dados do Documento", 
            padding=20
        )
        frame_dados.pack(fill=tk.X, pady=(0, 20))
        
        # Grid para organizar os campos
        row = 0
        
        # NUP (Processo)
        ttk.Label(frame_dados, text="NUP (Processo):").grid(
            row=row, column=0, sticky="w", padx=5, pady=5
        )
        self.ent_processo = ttk.Entry(frame_dados, width=40)
        self.ent_processo.grid(row=row, column=1, padx=5, pady=5, sticky="w")
        self.ent_processo.insert(0, "24001.082890/2025-84")
        row += 1
        
        # Data do Documento
        ttk.Label(frame_dados, text="Data do Documento:").grid(
            row=row, column=0, sticky="w", padx=5, pady=5
        )
        self.ent_data = ttk.Entry(frame_dados, width=20)
        self.ent_data.grid(row=row, column=1, padx=5, pady=5, sticky="w")
        self.ent_data.insert(0, datetime.now().strftime("%d/%m/%Y"))
        row += 1
        
        # Localização (ALOCAÇÃO)
        ttk.Label(frame_dados, text="Localização (Alocação):").grid(
            row=row, column=0, sticky="w", padx=5, pady=5
        )
        self.ent_lotacao = ttk.Entry(frame_dados, width=40)
        self.ent_lotacao.grid(row=row, column=1, padx=5, pady=5, sticky="w")
        self.ent_lotacao.insert(0, "COORDENADORIA REGIONAL DE SAÚDE")
        row += 1
        
        # Municípios
        ttk.Label(frame_dados, text="Municípios:").grid(
            row=row, column=0, sticky="nw", padx=5, pady=5
        )
        self.ent_municipios = tk.Text(frame_dados, width=40, height=4)
        self.ent_municipios.grid(row=row, column=1, padx=5, pady=5, sticky="w")
        self.ent_municipios.insert("1.0", "Quixadá, Boa Viagem, Itatira, Quixeramobim, Fortaleza e Maracanaú")
        row += 1
        
        # Mês Referência
        ttk.Label(frame_dados, text="Mês Referência:").grid(
            row=row, column=0, sticky="w", padx=5, pady=5
        )
        
        meses = [
            "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
            "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
        ]
        
        self.cb_mes = ttk.Combobox(frame_dados, values=meses, width=18)
        self.cb_mes.grid(row=row, column=1, padx=5, pady=5, sticky="w")
        self.cb_mes.set("Novembro")
        row += 1
        
        # Frame para importar planilha
        frame_planilha = ttk.LabelFrame(
            main_frame, 
            text="2. Importar Planilha", 
            padding=20
        )
        frame_planilha.pack(fill=tk.X, pady=(0, 20))
        
        # Botão para selecionar arquivo
        ttk.Label(frame_planilha, text="Selecionar Excel (.xlsx):").pack(anchor="w", pady=(0, 10))
        
        file_frame = ttk.Frame(frame_planilha)
        file_frame.pack(fill=tk.X, pady=5)
        
        self.btn_selecionar = ttk.Button(
            file_frame, 
            text="📁 Procurar...", 
            command=self._selecionar_arquivo,
            width=15
        )
        self.btn_selecionar.pack(side=tk.LEFT, padx=(0, 10))
        
        self.lbl_arquivo = ttk.Label(
            file_frame, 
            text="Nenhum arquivo selecionado",
            foreground="gray"
        )
        self.lbl_arquivo.pack(side=tk.LEFT)
        
        # Frame para botão processar
        frame_botoes = ttk.Frame(main_frame)
        frame_botoes.pack(fill=tk.X, pady=20)
        
        self.btn_processar = ttk.Button(
            frame_botoes,
            text="🚀 PROCESSAR DADOS E EDITAR →",
            command=self._processar,
            width=30
        )
        self.btn_processar.pack(pady=10)
        
        # Status bar
        self.status_bar = ttk.Label(
            self, 
            text="Pronto para iniciar", 
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def _selecionar_arquivo(self):
        """Seleciona arquivo Excel"""
        filetypes = [
            ("Arquivos Excel", "*.xlsx *.xls"),
            ("Todos os arquivos", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Selecione a planilha Excel",
            initialdir=os.path.expanduser("~"),
            filetypes=filetypes
        )
        
        if filename:
            self.arquivo_selecionado.set(filename)
            nome_arquivo = os.path.basename(filename)
            self.lbl_arquivo.config(
                text=f"📄 {nome_arquivo}", 
                foreground="blue"
            )
            self.status_bar.config(text=f"Arquivo selecionado: {nome_arquivo}")
    
    def _validar_dados(self):
        """Valida os dados antes de processar"""
        erros = []
        
        # Verifica NUP
        nup = self.ent_processo.get().strip()
        if not nup:
            erros.append("O NUP do processo é obrigatório")
        
        # Verifica data
        data = self.ent_data.get().strip()
        try:
            datetime.strptime(data, "%d/%m/%Y")
        except ValueError:
            erros.append("Data inválida. Use o formato DD/MM/AAAA")
        
        # Verifica localização
        if not self.ent_lotacao.get().strip():
            erros.append("A localização (alocação) é obrigatória")
        
        # Verifica municípios
        if not self.ent_municipios.get("1.0", "end-1c").strip():
            erros.append("Os municípios são obrigatórios")
        
        # Verifica mês
        if not self.cb_mes.get().strip():
            erros.append("O mês de referência é obrigatório")
        
        # Verifica arquivo
        if not self.arquivo_selecionado.get():
            erros.append("Selecione um arquivo Excel")
        elif not os.path.exists(self.arquivo_selecionado.get()):
            erros.append("O arquivo selecionado não existe")
        
        return erros

    def _processar(self):
        """Processa o arquivo Excel e abre o editor"""
        # Valida dados
        erros = self._validar_dados()
        if erros:
            messagebox.showerror(
                "Erros de Validação",
                "\n".join(erros)
            )
            return

        try:
            # Atualiza status
            self.status_bar.config(text="Processando planilha...")
            self.update()

            # Coleta dados do processo
            self.dados_processo = {
                'nup': self.ent_processo.get().strip(),
                'lotacao': self.ent_lotacao.get().strip(),
                'mes_referencia': self.cb_mes.get().strip(),
                'municipios': self.ent_municipios.get("1.0", "end-1c").strip(),
                'data_doc': self.ent_data.get().strip()
            }

            # Lê o arquivo Excel
            servidores, periodo = self.excel_reader.read(
                self.arquivo_selecionado.get()
            )

            # Se período foi detectado, atualiza mês
            if periodo:
                self.dados_processo['mes_referencia'] = periodo
                self.cb_mes.set(periodo.split('/')[0] if '/' in periodo else periodo)

            if not servidores:
                # Mostrar mensagem mais detalhada
                resposta = messagebox.askyesno(
                    "Nenhum servidor encontrado",
                    "Não foram encontrados servidores na planilha.\n\n"
                    "Possíveis causas:\n"
                    "1. O arquivo está em formato diferente do esperado\n"
                    "2. A planilha está protegida ou em formato antigo\n"
                    "3. Os dados começam em uma linha muito abaixo\n\n"
                    "Deseja ver o conteúdo bruto do arquivo?"
                )

                if resposta:
                    # Mostrar preview do arquivo
                    self._mostrar_preview_arquivo()
                return

            # Atualiza status
            self.status_bar.config(text=f"Encontrados {len(servidores)} servidores")

            # Converte os dados para o formato do editor
            servidores_convertidos = []
            for s in servidores:
                servidores_convertidos.append({
                    'nome': s.get('nome', ''),
                    'matricula': s.get('matricula', ''),
                    'cargo': s.get('cargo', ''),
                    'nivel': s.get('nivel', ''),
                    'qte': float(s.get('qte', 0)),
                    'valor_unitario': float(s.get('valor_unitario', self.excel_reader.valor_padrao)),
                    'valor_total': float(s.get('valor_total', 0)),
                    # Passa campos de dias para o editor: não forçar 'A DEFINIR' aqui
                    'dias': s.get('dias', ''),
                    'dias_formatado': s.get('dias_formatado', ''),
                    'dias_editados': s.get('dias_editados', ''),
                    'cpf': s.get('cpf', '')
                })

            # Abre a janela de edição
            self.status_bar.config(text="Abrindo editor...")

            editor = EditorWindow(
                parent=self,
                servidores=servidores_convertidos,
                dados_processo=self.dados_processo,
                pdf_controller=self.pdf_controller
            )

            # Aguarda o editor fechar
            self.wait_window(editor)

            self.status_bar.config(text="Pronto para iniciar")

        except Exception as e:
            error_msg = f"Erro ao processar arquivo:\n\n{str(e)}"
            messagebox.showerror("Erro ao Processar", error_msg)
            self.status_bar.config(text=f"Erro: {str(e)[:50]}...")

            # Log do erro completo
            import traceback
            with open("error_log.txt", "w", encoding="utf-8") as f:
                f.write(f"Erro em {datetime.now()}\n")
                f.write(f"Arquivo: {self.arquivo_selecionado.get()}\n")
                f.write(f"Erro: {str(e)}\n")
                traceback.print_exc(file=f)

    def _on_closing(self):
        """Ação ao fechar a janela"""
        if messagebox.askyesno("Sair", "Deseja realmente sair?"):
            self.destroy()

if __name__ == "__main__":
    app = MainWindow()
    app.protocol("WM_DELETE_WINDOW", app._on_closing)
    app.mainloop()