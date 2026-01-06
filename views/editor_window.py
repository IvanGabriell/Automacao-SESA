# views/editor_window.py
import tkinter as tk
from tkinter import ttk, messagebox
import copy 

# --- IMPORTANTE: NÃO IMPORTE EditorWindow AQUI ---
# Apenas importamos as funções auxiliares
from utils.helpers import parse_dias_input, calcular_total, para_float, formatar_moeda

class EditorWindow(tk.Toplevel):
    def __init__(self, parent, servidores, dados_processo, pdf_controller):
        super().__init__(parent)
        self.title("📝 Editor de Dados - Gerador SESA")
        self.geometry("1100x700")
        
        self.transient(parent) 
        self.grab_set() 
        self.focus_force()
        
        self.servidores = servidores
        self.dados_processo = dados_processo
        self.pdf_controller = pdf_controller
        
        self.history = []
        self._save_state()  # Salva estado inicial
        
        self._setup_ui()
        self._atualizar_lista()
        
        # Bind global para Ctrl+Z
        self.bind_all('<Control-z>', self._undo)
        self.bind_all('<Control-Z>', self._undo)
        
    def _setup_ui(self):
        """Configura toda a interface"""
        # Frame superior
        top_frame = ttk.LabelFrame(self, text="🛠️ Ajustes Globais", padding=15)
        top_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Valor unitário
        valor_frame = ttk.Frame(top_frame)
        valor_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        ttk.Label(valor_frame, text="Novo Valor Unitário (R$):", 
                 font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.ent_valor_global = ttk.Entry(valor_frame, width=15, font=("Arial", 10))
        self.ent_valor_global.insert(0, "137,78") 
        self.ent_valor_global.pack(side=tk.LEFT, padx=5)
        
        # Botão aplicar
        btn_aplicar = ttk.Button(valor_frame, text="✅ Aplicar a Todos", 
                                command=self._aplicar_valor_a_todos)
        btn_aplicar.pack(side=tk.LEFT, padx=10)
        
        # Instruções
        instrucoes_frame = ttk.Frame(top_frame)
        instrucoes_frame.pack(side=tk.RIGHT)
        
        ttk.Label(instrucoes_frame, 
                 text="• Duplo-clique para editar célula\n• DEL: Apaga linha | Ctrl+Z: Desfaz",
                 font=("Arial", 9), 
                 foreground="blue").pack(side=tk.RIGHT, padx=10)
        
        # Frame da tabela
        table_frame = ttk.Frame(self)
        table_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=5)
        
        # Colunas da tabela
        colunas = ("Nome", "Matrícula", "Cargo", "QTE", "V. Unit.", "V. Total", "DIAS")
        self.tree = ttk.Treeview(table_frame, columns=colunas, show="headings",
                               selectmode="extended", height=25)

        # Configura cabeçalhos
        self.tree.heading("Nome", text="Nome", anchor="w")
        self.tree.heading("Matrícula", text="Matrícula", anchor="center")
        self.tree.heading("Cargo", text="Cargo", anchor="w")
        self.tree.heading("QTE", text="QTE", anchor="center")
        self.tree.heading("V. Unit.", text="V. Unit.", anchor="e")
        self.tree.heading("V. Total", text="V. Total", anchor="e")
        self.tree.heading("DIAS", text="DIAS", anchor="center")

        # Configura larguras
        self.tree.column("Nome", width=250, minwidth=200)
        self.tree.column("Matrícula", width=100, minwidth=80, anchor="center")
        self.tree.column("Cargo", width=200, minwidth=150, anchor="w")
        self.tree.column("QTE", width=70, minwidth=50, anchor="center")
        self.tree.column("V. Unit.", width=100, minwidth=80, anchor="e")
        self.tree.column("V. Total", width=100, minwidth=80, anchor="e")
        self.tree.column("DIAS", width=120, minwidth=100, anchor="center")
        
        # Scrollbar vertical
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        
        # Scrollbar horizontal
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=hsb.set)
        
        # Layout
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Bindings
        self.tree.bind("<Double-1>", self._on_double_click)
        self.tree.bind("<Delete>", self._deletar_linha)
        self.tree.bind("<BackSpace>", self._deletar_linha)
        
        # Frame inferior
        bottom_frame = ttk.Frame(self, padding=15)
        bottom_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Informações
        info_frame = ttk.Frame(bottom_frame)
        info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.lbl_total = ttk.Label(info_frame, 
                                  text="Total Geral: R$ 0,00", 
                                  font=("Arial", 12, "bold"))
        self.lbl_total.pack(side=tk.LEFT, padx=10)
        
        self.lbl_contador = ttk.Label(info_frame,
                                     text="Servidores: 0",
                                     font=("Arial", 10))
        self.lbl_contador.pack(side=tk.LEFT, padx=20)
        
        # Botões
        btn_frame = ttk.Frame(bottom_frame)
        btn_frame.pack(side=tk.RIGHT)
        
        btn_pdf = ttk.Button(btn_frame, text="📄 GERAR PDF", 
                           command=self._gerar_pdf, width=15)
        btn_pdf.pack(side=tk.RIGHT, padx=5)
        
        btn_fechar = ttk.Button(btn_frame, text="❌ Fechar", 
                              command=self.destroy, width=10)
        btn_fechar.pack(side=tk.RIGHT)
        
    def _save_state(self):
        """Salva o estado atual para poder desfazer depois"""
        if hasattr(self, 'servidores') and self.servidores:
            self.history.append(copy.deepcopy(self.servidores))
            if len(self.history) > 20:
                self.history.pop(0)

    def _undo(self, event=None):
        """Reverte para o estado anterior"""
        if len(self.history) > 1:
            self.history.pop()
            if self.history:
                self.servidores = copy.deepcopy(self.history[-1])
                self._atualizar_lista()
                messagebox.showinfo("Desfazer", "Ação desfeita com sucesso!")
        else:
            messagebox.showinfo("Desfazer", "Não há ações para desfazer.")

    def _deletar_linha(self, event):
        """Apaga linha(s) selecionada(s)"""
        selected = self.tree.selection()
        if not selected: return
        
        if len(selected) == 1:
            msg = f"Deseja apagar este servidor?"
        else:
            msg = f"Deseja apagar {len(selected)} servidores?"
        
        if not messagebox.askyesno("Confirmar Exclusão", msg): return
        
        self._save_state()
        
        indices = sorted([int(item) for item in selected], reverse=True)
        for idx in indices:
            if 0 <= idx < len(self.servidores):
                del self.servidores[idx]
        
        self._atualizar_lista()
        messagebox.showinfo("Sucesso", f"{len(indices)} servidor(es) removido(s).")

    def _atualizar_lista(self):
        """Atualiza a lista de servidores na tabela"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for idx, servidor in enumerate(self.servidores):
            dias_edit = servidor.get('dias_editados')
            if dias_edit and dias_edit != 'A DEFINIR':
                dias_exibicao = dias_edit
            else:
                dias_exibicao = servidor.get('dias_formatado') or servidor.get('dias') or 'A DEFINIR'

            valores = (
                servidor.get('nome', ''),
                servidor.get('matricula', ''),
                servidor.get('cargo', ''),
                servidor.get('qte', 0),
                formatar_moeda(servidor.get('valor_unitario', 0)),
                formatar_moeda(servidor.get('valor_total', 0)),
                dias_exibicao
            )
            self.tree.insert("", "end", iid=str(idx), values=valores)
        
        self._calcular_totais()

    def _calcular_totais(self):
        total = 0
        for servidor in self.servidores:
            total += servidor.get('valor_total', 0)
        
        self.lbl_total.config(text=f"Total Geral: {formatar_moeda(total)}")
        self.lbl_contador.config(text=f"Servidores: {len(self.servidores)}")

    def _aplicar_valor_a_todos(self):
        try:
            novo_valor = para_float(self.ent_valor_global.get())
            if novo_valor <= 0:
                messagebox.showwarning("Aviso", "Valor deve ser maior que zero.")
                return
            
            self._save_state()
            for servidor in self.servidores:
                servidor['valor_unitario'] = novo_valor
                servidor['valor_total'] = calcular_total(servidor['qte'], novo_valor)
            
            self._atualizar_lista()
            messagebox.showinfo("Sucesso", f"Aplicado para {len(self.servidores)} servidores!")
        except Exception as e:
            messagebox.showerror("Erro", f"Valor inválido: {str(e)}")

    def _on_double_click(self, event):
        item_id = self.tree.identify_row(event.y)
        coluna_id = self.tree.identify_column(event.x)
        
        if not item_id: return
        try:
            idx = int(item_id)
            servidor = self.servidores[idx]
        except: return
        
        # Mapeamento de colunas
        if coluna_id == "#7":  # Coluna DIAS
            dias_existente = servidor.get('dias_editados', servidor.get('dias_formatado', ''))
            self._editar_dias(servidor, dias_existente)
            
        elif coluna_id == "#4":  # Coluna QTE
            self._editar_campo(servidor, "qte", "Quantidade (QTE)", servidor.get('qte', 0))
            
        elif coluna_id == "#5":  # Coluna Valor Unitário
            self._editar_campo(servidor, "valor_unitario", "Valor Unitário", servidor.get('valor_unitario', 0))

    def _editar_campo(self, servidor, campo, titulo, valor_atual):
        def salvar_edicao():
            try:
                novo_valor = para_float(entry.get())
                
                if campo == 'qte' and novo_valor < 0:
                    messagebox.showerror("Erro", "Quantidade não pode ser negativa!")
                    return
                if campo == 'valor_unitario' and novo_valor <= 0:
                    messagebox.showerror("Erro", "Valor deve ser > 0!")
                    return
                
                self._save_state()
                servidor[campo] = novo_valor
                
                # Recalcula Total
                if campo == 'qte' or campo == 'valor_unitario':
                    servidor['valor_total'] = calcular_total(servidor['qte'], servidor['valor_unitario'])
                
                self._atualizar_lista()
                janela_edicao.destroy()
            except Exception as e:
                messagebox.showerror("Erro", f"Valor inválido: {str(e)}")
        
        janela_edicao = tk.Toplevel(self)
        janela_edicao.title(f"Editar {titulo}")
        janela_edicao.geometry("300x150")
        janela_edicao.transient(self)
        janela_edicao.grab_set()
        
        frame = ttk.Frame(janela_edicao, padding=20)
        frame.pack(expand=True, fill=tk.BOTH)
        
        ttk.Label(frame, text=f"Novo valor para {titulo}:", font=("Arial", 10)).pack(pady=5)
        entry = ttk.Entry(frame, font=("Arial", 11))
        entry.insert(0, str(valor_atual))
        entry.pack(pady=10, fill=tk.X)
        entry.focus()
        entry.select_range(0, tk.END)
        
        ttk.Button(frame, text="💾 Salvar", command=salvar_edicao).pack(pady=5)
        entry.bind('<Return>', lambda e: salvar_edicao())

    def _editar_dias(self, servidor, dias_atual):
        """Janela para editar os dias com lógica SESA"""
        def salvar_edicao_dias():
            entrada = entry.get().strip()
            
            # Importa do helper (O CÉREBRO)
            from utils.helpers import parse_dias_input, calcular_total

            if entrada == "":
                self._save_state()
                servidor.pop('dias_editados', None)
                servidor.pop('dias_formatado', None)
                servidor['qte'] = 0.0
                servidor['valor_total'] = 0.0
            else:
                try:
                    # 1. PARSE: Detecta a lógica (Hífen vs Vírgula)
                    novo_qte, dias_editado = parse_dias_input(entrada)
                    
                    if novo_qte < 0:
                        messagebox.showerror("Erro", "Quantidade negativa!")
                        return

                    self._save_state()

                    # 2. UPDATE: Salva os valores calculados
                    servidor['qte'] = float(novo_qte)
                    servidor['dias_editados'] = dias_editado
                    servidor.pop('dias_formatado', None) # Remove legado

                    # 3. RECALCULATE: Atualiza financeiro
                    servidor['valor_total'] = calcular_total(
                        servidor['qte'],
                        servidor['valor_unitario']
                    )

                except ValueError as ve:
                    messagebox.showerror("Erro de Formato", f"Entrada inválida:\n{str(ve)}")
                    return
                except Exception as e:
                    messagebox.showerror("Erro Crítico", f"Erro: {str(e)}")
                    return

            self._atualizar_lista()
            janela_edicao.destroy()

        # --- Interface Popup ---
        janela_edicao = tk.Toplevel(self)
        janela_edicao.title("Editar Dias (Automático)")
        janela_edicao.geometry("480x280")
        janela_edicao.transient(self)
        janela_edicao.grab_set()

        frame = ttk.Frame(janela_edicao, padding=20)
        frame.pack(expand=True, fill=tk.BOTH)

        ttk.Label(frame, text="Digite os dias (Lista ou Intervalo):", 
                 font=("Arial", 11, "bold")).pack(pady=5)

        entry = ttk.Entry(frame, font=("Arial", 11))
        valor_inicial = dias_atual if dias_atual and dias_atual != 'A DEFINIR' else ''
        entry.insert(0, valor_inicial)
        entry.pack(pady=10, fill=tk.X, ipady=5)
        entry.focus()
        entry.select_range(0, tk.END)

        # --- TEXTO DE REGRAS ATUALIZADO ---
        regras_texto = (
            "REGRAS DE CÁLCULO FINANCEIRO:\n"
            "• HÍFEN (-) para SEGUIDOS: 08-10\n"
            "   -> Cálculo: (Dias - 0.5) = 2.5 Diárias\n"
            "• VÍRGULA (,) para QUEBRADOS: 08, 09, 10\n"
            "   -> Cálculo: (Dias x 0.5) = 1.5 Diárias\n"
            "• MISTO: 08-10, 15 (Soma as lógicas)"
        )
        
        regras = ttk.Label(frame, text=regras_texto,
                          font=("Arial", 9), foreground="#B22222",
                          justify="left", background="#f0f0f0", padding=5)
        regras.pack(pady=5, fill=tk.X)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)

        btn_salvar = ttk.Button(btn_frame, text="✅ Calcular e Salvar",
                               command=salvar_edicao_dias, width=20)
        btn_salvar.pack(side=tk.LEFT, padx=5)

        btn_cancelar = ttk.Button(btn_frame, text="❌ Cancelar",
                                 command=janela_edicao.destroy, width=15)
        btn_cancelar.pack(side=tk.RIGHT, padx=5)

        entry.bind('<Return>', lambda e: salvar_edicao_dias())

    def _gerar_pdf(self):
        """Gera o PDF"""
        if not self.pdf_controller:
            messagebox.showerror("Erro", "Controlador PDF não configurado!")
            return
        
        if not self.servidores:
            messagebox.showwarning("Aviso", "Sem dados para gerar PDF!")
            return
        
        try:
            self.config(cursor="wait")
            self.update()
            
            caminho = self.pdf_controller.generate(self.dados_processo, self.servidores)
            
            self.config(cursor="")
            messagebox.showinfo("✅ Sucesso", f"PDF salvo em:\n{caminho}")
            self.destroy()
            self.master.quit()
            
        except Exception as e:
            self.config(cursor="")
            messagebox.showerror("❌ Erro", f"Falha ao gerar PDF:\n{str(e)}")

    def destroy(self):
        self.unbind_all('<Control-z>')
        self.unbind_all('<Control-Z>')
        super().destroy()