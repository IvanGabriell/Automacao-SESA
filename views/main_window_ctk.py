import customtkinter as ctk
from tkinter import ttk, filedialog, messagebox, Menu, Canvas
from PIL import Image
import os
import json
import logging
import sys
from datetime import datetime

# --- CONFIGURAÇÃO DE PATH ---
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
sys.path.append(root_dir)

from models.excel_reader import ExcelReader
from controllers.pdf_controller import PDFController
from views.editor_window import EditorWindow
from utils.helpers import parse_dias_input, calcular_total, para_float, formatar_moeda, title_case_name

# --- TEMA ---
# Modo mais claro e elegante por padrão (mais amigável para impressão em telas)
ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("green")

# Fonte padrão para elementos (CTk usa fontes por widget; usamos padrões em labels/buttons)

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- CONFIGURAÇÃO DA JANELA ---
        self.title("Gerador SESA - Governo do Estado do Ceará")
        self.geometry("1200x800")
        # Abrir em tela cheia por padrão; permite sair temporariamente com ESC e alternar com F11
        self.after(0, self._go_fullscreen)
        
        # Grid Principal
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Dados e Controladores
        self.servidores = []
        self.config_data = self.carregar_config()
        # Aplica tema salvo (ou mantém padrão)
        theme = self.config_data.get('theme', 'Light')
        ctk.set_appearance_mode(theme)

        self.excel_reader = ExcelReader()
        self.pdf_controller = PDFController()
        self.img_folder = os.path.join(root_dir, "templates")

        # --- UI: SIDEBAR ---
        self.setup_sidebar()

        # --- UI: ÁREA PRINCIPAL ---
        self.setup_main_area()

        # --- UI: CONTROLES DE TEMA ---
        self._add_theme_toggle()

        # --- UI: MENU DE CONTEXTO (Botão Direito) ---
        self.context_menu = Menu(self, tearoff=0)
        self.context_menu.add_command(label="✏️ Editar Servidor", command=self.editar_selecionado)
        self.context_menu.add_command(label="🗑️ Excluir Servidor", command=self.excluir_selecionado)

        # --- FULLSCREEN HANDLERS ---
        # Sempre abre em tela cheia (kiosk-like) por padrão, mas permite sair com ESC (temporariamente)
        self.fullscreen = True
        self.bind("<Escape>", lambda e: self._end_fullscreen())
        self.bind("<F11>", lambda e: self._toggle_fullscreen())

    def _go_fullscreen(self):
        try:
            self.attributes("-fullscreen", True)
            self.fullscreen = True
        except Exception:
            # Fallback para maximizar se atributo não suportado
            try:
                self.state('zoomed')
            except Exception:
                pass

    def _end_fullscreen(self):
        try:
            self.attributes("-fullscreen", False)
            self.fullscreen = False
        except Exception:
            try:
                self.state('normal')
            except Exception:
                pass

    def _toggle_fullscreen(self):
        if self.fullscreen:
            self._end_fullscreen()
        else:
            self._go_fullscreen()

    def setup_sidebar(self):
        # Sidebar com visual mais espaçado e elegante
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=12, fg_color=("#F7F9F8","#1F2B2F"))
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=(10,6), pady=10)
        self.sidebar.grid_rowconfigure(6, weight=1)

        # Logo
        logo_path = os.path.join(self.img_folder, "image.png")
        if os.path.exists(logo_path):
            pil_img = Image.open(logo_path)
            w_percent = (200 / float(pil_img.size[0]))
            h_size = int((float(pil_img.size[1]) * float(w_percent)))
            self.logo_image = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(200, h_size))
            ctk.CTkLabel(self.sidebar, text="", image=self.logo_image, fg_color="transparent").grid(row=0, column=0, padx=20, pady=(20, 10))

        # Título
        ctk.CTkLabel(self.sidebar, text="GERADOR DE DIÁRIAS", font=ctk.CTkFont(size=20, weight="bold")).grid(row=1, column=0, padx=20, pady=(0, 12))

        # Botões Principais (mais chamativos e com cantos arredondados)
        self.btn_import = ctk.CTkButton(self.sidebar, text="📂 Importar Excel", command=self.importar_excel, height=50, fg_color="#007A3A", hover_color="#00642E", font=ctk.CTkFont(size=14, weight="bold"), corner_radius=10)
        self.btn_import.grid(row=2, column=0, padx=20, pady=(6,8), sticky="ew")

        self.btn_add = ctk.CTkButton(self.sidebar, text="➕ Adicionar Manual", command=self.adicionar_manual, height=44, fg_color="#2F2F2F", hover_color="#3A3A3A", font=ctk.CTkFont(size=13), corner_radius=10)
        self.btn_add.grid(row=3, column=0, padx=20, pady=8, sticky="ew")

        self.btn_gerar = ctk.CTkButton(self.sidebar, text="🚀 Gerar PDFs", command=self.gerar_pdfs, height=48, fg_color="transparent", border_width=2, text_color=("gray10", "#0B5E2E"), border_color="#007A3A", font=ctk.CTkFont(size=14, weight="bold"), corner_radius=10)
        self.btn_gerar.grid(row=4, column=0, padx=20, pady=8, sticky="ew")

        # Espaço antes do rodapé
        ctk.CTkLabel(self.sidebar, text="", fg_color="transparent").grid(row=6, column=0, pady=(6,0))

        # Rodapé
        ctk.CTkLabel(self.sidebar, text="Versão 3.1 - Interativa", text_color="gray", font=ctk.CTkFont(size=11)).grid(row=8, column=0, pady=8)

        # Toggle Tema (Light / Dark) - switch com label
        self.theme_var = ctk.StringVar(value=self.config_data.get('theme', 'Light'))
        self.theme_switch_var = ctk.BooleanVar(value=(self.theme_var.get() == 'Dark'))
        switch_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        switch_frame.grid(row=9, column=0, padx=20, pady=(4, 14), sticky="ew")
        ctk.CTkLabel(switch_frame, text="Tema Escuro:", font=ctk.CTkFont(size=12)).pack(side="left", padx=(0,10))
        self.theme_switch = ctk.CTkSwitch(switch_frame, variable=self.theme_switch_var, command=self._on_theme_switch)
        self.theme_switch.pack(side="left")

    def setup_main_area(self):
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        # Faz a área da tabela (row=3) crescer para preencher espaço
        self.main_frame.grid_rowconfigure(3, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        # 1. Painel de Dados do Documento (cores dependem do tema)
        # Use cores mais suaves no modo claro e tons escuros no modo escuro
        doc_light = "#F3F6F8"
        doc_dark = "#0b1216"
        self.doc_frame = ctk.CTkFrame(self.main_frame, fg_color=(doc_light, doc_dark), corner_radius=8)
        self.doc_frame.grid(row=0, column=0, sticky="ew", pady=(6, 12), padx=6)
        self.doc_frame.columnconfigure((0,1,2,3), weight=1)

        # Header bars (decorative) - will be drawn and respond to theme/resize
        self._create_header_bars()

        # NUP
        ctk.CTkLabel(self.doc_frame, text="NUP (Processo):").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.entry_nup = ctk.CTkEntry(self.doc_frame, placeholder_text="Ex: 24001.082890/2025-84")
        self.entry_nup.grid(row=2, column=0, padx=10, pady=(0,10), sticky="ew")
        self.entry_nup.insert(0, self.config_data.get('nup', '24001.082890/2025-84'))

        # Data Documento
        ctk.CTkLabel(self.doc_frame, text="Data Documento:").grid(row=1, column=1, padx=10, pady=5, sticky="w")
        self.entry_data = ctk.CTkEntry(self.doc_frame, placeholder_text="DD/MM/AAAA")
        self.entry_data.grid(row=2, column=1, padx=10, pady=(0,10), sticky="ew")
        self.entry_data.insert(0, datetime.now().strftime("%d/%m/%Y"))

        # Localização
        ctk.CTkLabel(self.doc_frame, text="Localização (Alocação):").grid(row=1, column=2, padx=10, pady=5, sticky="w")
        self.entry_lotacao = ctk.CTkEntry(self.doc_frame, placeholder_text="Ex: COORDENADORIA REGIONAL DE SAÚDE")
        self.entry_lotacao.grid(row=2, column=2, padx=10, pady=(0,10), sticky="ew")
        self.entry_lotacao.insert(0, self.config_data.get('lotacao', 'COORDENADORIA REGIONAL DE SAÚDE'))

        # Mês Referência
        ctk.CTkLabel(self.doc_frame, text="Mês Referência:").grid(row=1, column=3, padx=10, pady=5, sticky="w")
        meses = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
        self.cb_mes = ctk.CTkComboBox(self.doc_frame, values=meses, width=120)
        self.cb_mes.grid(row=2, column=3, padx=10, pady=(0,10), sticky="ew")
        self.cb_mes.set(self.config_data.get('mes_referencia', 'Novembro'))

        # Municípios
        ctk.CTkLabel(self.doc_frame, text="Municípios:").grid(row=3, column=0, columnspan=4, padx=10, pady=5, sticky="w")
        self.entry_municipios = ctk.CTkTextbox(self.doc_frame, height=60, wrap="word")
        self.entry_municipios.grid(row=4, column=0, columnspan=4, padx=10, pady=(0,10), sticky="ew")
        self.entry_municipios.insert("0.0", self.config_data.get('municipio', 'Quixadá, Boa Viagem, Itatira, Quixeramobim, Fortaleza e Maracanaú'))

        # Assinante (Nome e Cargo) - permite editar diretamente na tela
        ctk.CTkLabel(self.doc_frame, text="Nome do Assinante:").grid(row=5, column=0, padx=10, pady=5, sticky="w")
        self.entry_assinante_nome = ctk.CTkEntry(self.doc_frame, placeholder_text="Ex: Carla Cristina Fonteles Barroso")
        self.entry_assinante_nome.grid(row=6, column=0, padx=10, pady=(0,10), sticky="ew")
        self.entry_assinante_nome.insert(0, self.config_data.get('assinante_nome', 'Carla Cristina Fonteles Barroso'))

        ctk.CTkLabel(self.doc_frame, text="Cargo do Assinante:").grid(row=5, column=1, padx=10, pady=5, sticky="w")
        self.entry_assinante_cargo = ctk.CTkEntry(self.doc_frame, placeholder_text="Ex: SECRETÁRIA EXECUTIVA DE PLANEJAMENTO E GESTÃO INTERNA")
        self.entry_assinante_cargo.grid(row=6, column=1, padx=10, pady=(0,10), sticky="ew")
        self.entry_assinante_cargo.insert(0, self.config_data.get('assinante_cargo', 'SECRETÁRIA EXECUTIVA DE PLANEJAMENTO E GESTÃO INTERNA'))

        # 2. Painel Superior (Inputs Globais) - cores mais amenas
        top_light = "#F7F9FB"
        top_dark = "#0f1620"
        self.top_frame = ctk.CTkFrame(self.main_frame, fg_color=(top_light, top_dark), corner_radius=6)
        self.top_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10), padx=4)
        self.top_frame.columnconfigure((0,1,2,3), weight=1)

        # Valor Unitário Global
        ctk.CTkLabel(self.top_frame, text="Ajuste Valor Unitário (Todos):").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.entry_valor_global = ctk.CTkEntry(self.top_frame, placeholder_text="R$ 0,00")
        self.entry_valor_global.grid(row=1, column=0, padx=10, pady=(0,10), sticky="ew")

        self.btn_aplicar_valor = ctk.CTkButton(self.top_frame, text="Aplicar a Todos", command=self.aplicar_valor_global, width=100, fg_color="#555")
        self.btn_aplicar_valor.grid(row=1, column=1, padx=10, pady=(0,10))

        # Botão Processar
        self.btn_processar = ctk.CTkButton(self.top_frame, text="🚀 PROCESSAR DADOS E EDITAR →", command=self.processar_dados, height=35, fg_color="#009F4D", hover_color="#007F3D", font=ctk.CTkFont(size=14, weight="bold"))
        self.btn_processar.grid(row=1, column=2, columnspan=2, padx=10, pady=(0,10), sticky="ew")

        # 3. Barra de Instruções
        self.info_frame = ctk.CTkFrame(self.main_frame, height=30, fg_color="transparent")
        self.info_frame.grid(row=2, column=0, sticky="ew", pady=(0, 5))
        ctk.CTkLabel(self.info_frame, text="ℹ️ Dica: Duplo clique para editar | DEL para excluir | Botão Direito para opções", text_color="gray").pack(side="left")

        # 4. Tabela (Treeview)
        # Área da tabela; garante cor de fundo coerente com o tema
        self.tree_frame = ctk.CTkFrame(self.main_frame, fg_color=("#FFFFFF", "#0b0f12"))
        self.tree_frame.grid(row=3, column=0, sticky="nsew")
        self.tree_frame.grid_columnconfigure(0, weight=1)
        self.tree_frame.grid_rowconfigure(0, weight=1)

        self.style_tree()

        cols = ("nome", "matricula", "cargo", "nivel", "qte", "valor", "total", "dias")
        self.tree = ttk.Treeview(self.tree_frame, columns=cols, show="headings", selectmode="browse")

        headers = ["Nome", "Matrícula", "Cargo", "Nível", "Qte", "V. Unit", "V. Total", "Dias"]
        widths = [260, 100, 180, 60, 50, 80, 80, 150]

        for col, title, w in zip(cols, headers, widths):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=w, anchor="center" if col in ["nivel","qte", "valor", "total"] else "w")

        self.tree.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)

        # Alternância de cores por linha para melhor leitura (ajustada por tema)
        mode = ctk.get_appearance_mode()
        if mode == 'Dark':
            self.tree.tag_configure('even', background="#081012")
            self.tree.tag_configure('odd', background="#0E1416")
        else:
            self.tree.tag_configure('even', background="#FFFFFF")
            self.tree.tag_configure('odd', background="#F6FBF6")

        scroll = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scroll.set)
        scroll.grid(row=0, column=1, sticky="ns")

        # Eventos da Tabela
        self.tree.bind("<Double-1>", self.on_double_click)
        self.tree.bind("<Delete>", self.excluir_selecionado)
        self.tree.bind("<Button-3>", self.mostrar_menu_contexto) # Botão direito

        # 5. Rodapé Totais (sem banner — layout removido a pedido)
        # Espaçador simples para separar a tabela do rodapé
        ctk.CTkLabel(self.main_frame, text="", fg_color="transparent").grid(row=4, column=0, pady=(6,6), padx=6)

        # Rodapé Totais (Cartão discreto para destaque)
        footer_frame = ctk.CTkFrame(self.main_frame, fg_color=("#F7F9F8", "#141414"), corner_radius=8)
        footer_frame.grid(row=5, column=0, sticky="ew", pady=10, padx=6)
        footer_frame.grid_columnconfigure(0, weight=1)
        self.lbl_total_geral = ctk.CTkLabel(footer_frame, text="Total Geral: R$ 0,00 | Servidores: 0", font=ctk.CTkFont(size=15, weight="bold"))
        self.lbl_total_geral.grid(row=0, column=0, sticky="e", pady=8, padx=10)

    # --- LÓGICA DE EVENTOS ---

    def style_tree(self):
        style = ttk.Style()
        style.theme_use("clam")
        # Ajusta cores dependendo do modo (Light / Dark)
        mode = ctk.get_appearance_mode()
        if mode == 'Dark':
            bg = "#0B0F12"
            fg = "#E6F0E8"
            sel = "#0F6A3A"
            head = "#0E1A1C"
            head_fg = "#CDEAD6"
            even_bg = "#081012"
            odd_bg = "#0E1416"
        else:
            bg = "#FFFFFF"
            fg = "#1F2933"
            sel = "#007A3A"
            head = "#E6F4EA"
            head_fg = "#00321A"
            even_bg = "#FFFFFF"
            odd_bg = "#F6FBF6"

        style.configure("Treeview", background=bg, foreground=fg, fieldbackground=bg, rowheight=36, font=("Segoe UI", 11))
        style.configure("Treeview.Heading", background=head, foreground=head_fg, font=("Segoe UI", 11, "bold"))
        style.map("Treeview", background=[("selected", sel)])
        # Cabeçalho com borda mais clara
        style.configure("Treeview.Heading", relief="flat")

        # Atualiza tags de linha se a tree já existir
        if hasattr(self, 'tree'):
            try:
                self.tree.tag_configure('even', background=even_bg)
                self.tree.tag_configure('odd', background=odd_bg)
            except Exception:
                pass

        # Redesenha as barras do header para harmonizar com o tema
        try:
            self._draw_header_bars()
        except Exception:
            pass

    def _create_header_bars(self):
        # Canvas responsivo para desenhar barras decorativas no topo do painel de documento
        if hasattr(self, 'header_canvas') and self.header_canvas.winfo_exists():
            return
        self.header_canvas = Canvas(self.doc_frame, height=12, highlightthickness=0)
        self.header_canvas.grid(row=0, column=0, columnspan=4, sticky="ew")
        # Redesenha quando o widget mudar de tamanho
        self.header_canvas.bind("<Configure>", lambda e: self._draw_header_bars())

    def _draw_header_bars(self, event=None):
        c = self.header_canvas
        c.delete("all")
        w = c.winfo_width() or 800
        mode = ctk.get_appearance_mode()
        # Paleta de barras sutis conforme o tema
        if mode == 'Dark':
            top = "#063B2B"
            band = "#0A4934"
        else:
            top = "#EAF6ED"
            band = "#DBF1DF"
        # Desenha duas faixas horizontais discretas
        c.create_rectangle(0, 0, w, 4, fill=top, outline=top)
        c.create_rectangle(0, 4, w, 12, fill=band, outline=band)

    def carregar_config(self):
        """Carrega o arquivo de configuração e garante valores padrão para chaves ausentes.
        Se o arquivo não existir, cria um com os valores padrão.
        """
        padrao = {
            "nup": "24001.082890/2025-84",
            "lotacao": "COORDENADORIA REGIONAL DE SAÚDE",
            "municipio": "Quixadá, Boa Viagem, Itatira, Quixeramobim, Fortaleza e Maracanaú",
            "mes_referencia": "Novembro",
            "data_doc": datetime.now().strftime("%d/%m/%Y"),
            "assinante_nome": "Carla Cristina Fonteles Barroso",
            "assinante_cargo": "SECRETÁRIA EXECUTIVA DE PLANEJAMENTO E GESTÃO INTERNA",
            "theme": "Light"
        }
        config_path = os.path.join(root_dir, "config_gerador_sesa.json")
        try:
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                cfg = {**padrao, **loaded}
                # Persiste as chaves faltantes para facilitar edição posterior
                try:
                    with open(config_path, 'w', encoding='utf-8') as f:
                        json.dump(cfg, f, indent=4, ensure_ascii=False)
                except: pass
                return cfg
            else:
                # Cria arquivo com padrões
                try:
                    with open(config_path, 'w', encoding='utf-8') as f:
                        json.dump(padrao, f, indent=4, ensure_ascii=False)
                except: pass
                return padrao
        except Exception:
            return padrao

    def atualizar_tabela(self):
        """Redesenha a tabela com base na lista self.servidores"""
        for i in self.tree.get_children(): self.tree.delete(i)
        
        total_geral = 0
        for idx, s in enumerate(self.servidores):
            # Recalcula QTE a partir do texto de dias (se informado)
            dias_text = s.get('dias_editados') or s.get('dias_formatado') or s.get('dias') or ""
            qte_calc, dias_fmt = parse_dias_input(dias_text)
            if qte_calc > 0:
                s['qte'] = float(qte_calc)
                s['dias_formatado'] = dias_fmt
                s['dias_editados'] = dias_fmt
            # Recalcula total da linha por garantia
            try:
                qte = float(str(s.get('qte', 0)).replace(',', '.'))
                val = float(str(s.get('valor_unitario', 0)).replace(',', '.'))
                s['valor_total'] = round(qte * val, 2)
            except:
                s['valor_total'] = 0.0

            total_geral += s.get('valor_total', 0)
            
            # Formatação para exibição
            dias_display = s.get('dias_editados') or s.get('dias_formatado') or s.get('dias') or ""

            # Formata QTE e valores
            qte_display = s.get('qte')
            if isinstance(qte_display, float) and qte_display == int(qte_display):
                qte_display = str(int(qte_display))
            else:
                qte_display = str(qte_display).replace('.', ',')

            val_unit = para_float(s.get('valor_unitario', 0))
            val_total = para_float(s.get('valor_total', 0))

            tag = 'even' if idx % 2 == 0 else 'odd'
            nome_display = title_case_name(s.get('nome', ''))
            self.tree.insert("", "end", iid=idx, values=(
                nome_display,
                s.get('matricula'),
                s.get('cargo'),
                s.get('nivel', 'II'),
                qte_display,
                f"R$ {val_unit:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                f"R$ {val_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                dias_display
            ), tags=(tag,))
        
        self.lbl_total_geral.configure(text=f"Total Geral: R$ {total_geral:,.2f} | Servidores: {len(self.servidores)}".replace(",", "X").replace(".", ",").replace("X", "."))

    # --- IMPORTAÇÃO E ADIÇÃO ---

    def importar_excel(self):
        path = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx *.xls")])
        if not path: return

        try:
            self.servidores, periodo = self.excel_reader.read(path)
            if periodo: self.cb_mes.set(periodo)
            self.atualizar_tabela()
            messagebox.showinfo("Sucesso", f"{len(self.servidores)} servidores carregados!")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def adicionar_manual(self):
        # Cria um servidor vazio e abre edição
        novo = {'nome': 'NOVO SERVIDOR', 'matricula': '', 'cargo': '', 'nivel': 'II', 'qte': 0.0, 'valor_unitario': 0.0, 'valor_total': 0.0, 'dias': ''}
        self.servidores.append(novo)
        self.atualizar_tabela()
        # Seleciona o último e edita
        last_id = len(self.servidores) - 1
        self.tree.selection_set(last_id)
        self.tree.focus(last_id)
        self.editar_selecionado()

    # --- EDIÇÃO E EXCLUSÃO ---

    def on_double_click(self, event):
        self.editar_selecionado()

    def mostrar_menu_contexto(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def excluir_selecionado(self, event=None):
        selected = self.tree.selection()
        if not selected: return
        
        if messagebox.askyesno("Excluir", "Remover servidor selecionado?"):
            idx = int(selected[0])
            del self.servidores[idx]
            self.atualizar_tabela()

    def editar_selecionado(self):
        selected = self.tree.selection()
        if not selected: return
        
        idx = int(selected[0])
        servidor = self.servidores[idx]

        # Janela de Edição (Pop-up)
        dialog = ctk.CTkToplevel(self)
        dialog.title("Editar Servidor")
        dialog.geometry("400x500")
        dialog.attributes("-topmost", True)
        
        def save():
            try:
                servidor['nome'] = entry_nome.get()
                servidor['matricula'] = entry_mat.get()
                servidor['cargo'] = entry_cargo.get()
                servidor['valor_unitario'] = float(entry_val.get().replace(',', '.'))
                servidor['dias_editados'] = entry_dias.get().strip()
                
                # Tenta extrair QTE a partir do texto de dias; se não houver, usa o campo QTE manual
                try:
                    qte_from_text, dias_fmt = parse_dias_input(servidor['dias_editados'])
                    if qte_from_text > 0:
                        servidor['qte'] = float(qte_from_text)
                        servidor['dias_editados'] = dias_fmt
                        servidor['dias_formatado'] = dias_fmt
                    else:
                        servidor['qte'] = float(entry_qte.get().replace(',', '.'))
                except:
                    servidor['qte'] = float(entry_qte.get().replace(',', '.'))

                # Atualiza total
                servidor['valor_total'] = round(servidor['qte'] * servidor['valor_unitario'], 2)
                
                self.atualizar_tabela()
                dialog.destroy()
            except ValueError:
                messagebox.showerror("Erro", "Valores numéricos inválidos!")

        # Campos
        fields = [("Nome:", 'nome'), ("Matrícula:", 'matricula'), ("Cargo:", 'cargo'), ("Dias (Texto):", 'dias_editados')]
        entries = {}
        
        for i, (label, key) in enumerate(fields):
            ctk.CTkLabel(dialog, text=label).pack(pady=(10,0))
            e = ctk.CTkEntry(dialog, width=300)
            e.pack()
            val = servidor.get(key, '') or servidor.get('dias_formatado', '') if key == 'dias_editados' else servidor.get(key, '')
            e.insert(0, str(val))
            if key == 'nome': entry_nome = e
            if key == 'matricula': entry_mat = e
            if key == 'cargo': entry_cargo = e
            if key == 'dias_editados': entry_dias = e

        # Numéricos
        ctk.CTkLabel(dialog, text="Quantidade:").pack(pady=(10,0))
        entry_qte = ctk.CTkEntry(dialog, width=300)
        entry_qte.pack()
        entry_qte.insert(0, str(servidor.get('qte', 0)))

        ctk.CTkLabel(dialog, text="Valor Unitário (R$):").pack(pady=(10,0))
        entry_val = ctk.CTkEntry(dialog, width=300)
        entry_val.pack()
        entry_val.insert(0, str(servidor.get('valor_unitario', 0)))

        ctk.CTkButton(dialog, text="Salvar Alterações", command=save, fg_color="#007A3A", corner_radius=8, font=ctk.CTkFont(size=13, weight="bold")).pack(pady=20)

    def aplicar_valor_global(self):
        try:
            novo_valor = float(self.entry_valor_global.get().replace(',', '.'))
            for s in self.servidores:
                s['valor_unitario'] = novo_valor
            self.atualizar_tabela()
            messagebox.showinfo("Sucesso", "Valor aplicado a todos!")
        except:
            messagebox.showerror("Erro", "Valor inválido")

    # --- TEMA ---
    def _on_theme_switch(self):
        # Chamado quando o switch é alternado
        new = 'Dark' if self.theme_switch_var.get() else 'Light'
        ctk.set_appearance_mode(new)
        # Persiste a escolha
        try:
            self.config_data['theme'] = new
            with open(os.path.join(root_dir, "config_gerador_sesa.json"), 'w', encoding='utf-8') as f:
                json.dump(self.config_data, f, indent=4, ensure_ascii=False)
        except: pass

        # Reaplica estilos que dependem do tema
        try:
            self.style_tree()
            if hasattr(self, 'header_canvas'):
                self._draw_header_bars()
        except Exception:
            pass

    def _apply_theme_to_widgets(self):
        # Espaço para ajustes visuais por tema (se necessário)
        mode = ctk.get_appearance_mode()
        # Hoje o CustomTkinter aplica a maior parte automaticamente. Mantemos para possíveis ajustes futuros.
        return

    def _add_theme_toggle(self):
        # Define o estado inicial do switch com base na config salva
        try:
            modo = self.config_data.get('theme', ctk.get_appearance_mode())
            self.theme_switch_var.set(modo == 'Dark')
        except:
            pass

    def processar_dados(self):
        """Processa os dados e abre a janela de edição, seguindo a lógica do main_window.py"""
        if not self.servidores:
            messagebox.showwarning("Aviso", "Importe dados do Excel primeiro!")
            return

        try:
            # Atualiza configs com os valores da tela
            self.config_data['nup'] = self.entry_nup.get()
            self.config_data['lotacao'] = self.entry_lotacao.get()
            self.config_data['municipio'] = self.entry_municipios.get("1.0", "end-1c")
            self.config_data['mes_referencia'] = self.cb_mes.get()
            self.config_data['data_doc'] = self.entry_data.get()

            # Salva as configurações
            with open(os.path.join(root_dir, "config_gerador_sesa.json"), 'w', encoding='utf-8') as f:
                json.dump(self.config_data, f, indent=4, ensure_ascii=False)

            # Abre a janela de edição
            editor = EditorWindow(self, self.servidores, self.config_data, self.pdf_controller)
            editor.grab_set()  # Modal
            self.wait_window(editor)

            # Após fechar o editor, atualiza a tabela
            self.atualizar_tabela()

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao processar dados: {str(e)}")

    # --- GERAÇÃO ---

    def gerar_pdfs(self):
        if not self.servidores:
            messagebox.showwarning("Aviso", "A lista está vazia!")
            return

        try:
            # Atualiza configs com o que está na tela
            self.config_data['nup'] = self.entry_nup.get()
            self.config_data['lotacao'] = self.entry_lotacao.get()
            self.config_data['municipio'] = self.entry_municipios.get("1.0", "end-1c")
            self.config_data['mes_referencia'] = self.cb_mes.get()
            self.config_data['data_doc'] = self.entry_data.get()
            # Garante que os valores de assinante venham da UI (se editados)
            # (são persistidos no arquivo ao salvar)
            self.config_data['assinante_nome'] = self.entry_assinante_nome.get()
            self.config_data['assinante_cargo'] = self.entry_assinante_cargo.get()

            dados_pdf = {
                "nup": self.config_data.get("nup", "SEM NUP"),
                "lotacao": self.config_data.get("lotacao", ""),
                "municipios": self.config_data.get("municipio", ""),
                "mes_referencia": self.config_data.get("mes_referencia", ""),
                "data_doc": self.config_data.get("data_doc", ""),
                "assinante_nome": self.config_data.get("assinante_nome", ""),
                "assinante_cargo": self.config_data.get("assinante_cargo", "")
            }

            path = self.pdf_controller.generate(dados_pdf, self.servidores)

            messagebox.showinfo("Sucesso", f"PDF Gerado!\n\nSalvo em: {path}")
            os.startfile(os.path.dirname(path))

        except Exception as e:
            messagebox.showerror("Erro Fatal", str(e))

if __name__ == "__main__":
    app = App()
    app.mainloop()