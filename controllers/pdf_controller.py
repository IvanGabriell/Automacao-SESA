# controllers/pdf_controller.py
import os
import re
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, Flowable
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT

from utils.helpers import formatar_moeda, title_case_name
import logging

logger = logging.getLogger(__name__)

# --- CLASSE ESPECIAL: RODAPÉ FINAL ---
class RodapeFinal(Flowable):
    def __init__(self, templates_dir):
        Flowable.__init__(self)
        self.templates_dir = templates_dir
        self.width = A4[0]
        self.height = 0.1 

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        x_atual, y_atual = canvas.absolutePosition(0, 0)
        canvas.translate(-x_atual, -y_atual)
        
        # 1. Barra Colorida
        layout_path = os.path.join(self.templates_dir, 'layout_estado.png')
        layout_height_final = 0
        page_w, page_h = A4

        if os.path.exists(layout_path):
            try:
                from PIL import Image as PILImage
                pil_layout = PILImage.open(layout_path)
                img_w, img_h = pil_layout.size
                aspect = img_w / img_h if img_h else 1
                target_width = page_w 
                target_height = target_width / aspect
                layout_height_final = target_height
                canvas.drawImage(layout_path, 0, 0, width=target_width, height=target_height, mask='auto')
            except: pass

        # 2. Endereço
        rodape_path = os.path.join(self.templates_dir, 'rodape-sem_fundo.png')
        if os.path.exists(rodape_path):
            try:
                from PIL import Image as PILImage
                pil_img = PILImage.open(rodape_path)
                w_px, h_px = pil_img.size
                aspect = w_px / h_px if h_px else 1
                
                target_height_end = 2.8*cm 
                target_width_end = aspect * target_height_end
                
                x_pos = 1.47*cm
                y_pos = layout_height_final + 0.1*cm 
                
                canvas.drawImage(rodape_path, x_pos, y_pos, width=target_width_end, height=target_height_end, mask='auto')
            except: pass
            
        canvas.restoreState()

class PDFController:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.templates_dir = os.path.join(self.base_dir, 'templates')
        
    def generate(self, dados, servidores):
        # Cria pasta base para documentos gerados por mês/ano
        mes_nome = dados.get('mes_referencia', '').strip()
        data_doc = dados.get('data_doc', '')
        try:
            ano = data_doc.split('/')[-1] if '/' in data_doc else str(datetime.now().year)
        except:
            ano = str(datetime.now().year)

        if not mes_nome:
            # tenta inferir do data_doc
            try:
                dt = datetime.strptime(data_doc, "%d/%m/%Y")
                mes_nome = dt.strftime("%B")
            except:
                mes_nome = "Indefinido"

        # Normaliza o nome do mês (Primeira letra maiúscula)
        mes_nome_clean = mes_nome.strip().capitalize()
        pasta_mes = f"Diarias_{mes_nome_clean}{ano}"

        output_dir = os.path.join(self.base_dir, "Documentos_Gerados", pasta_mes)
        os.makedirs(output_dir, exist_ok=True)

        # Nomeia o arquivo com timestamp para evitar sobreescrita
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        nome_arquivo = f"Diarias_{mes_nome_clean}{ano}_{timestamp}.pdf"
        filename = os.path.join(output_dir, nome_arquivo)

        # --- CONFIGURAÇÃO DA PÁGINA ---
        # topMargin reduzido para 1.0cm para subir o cabeçalho (remover espaço em branco do topo)
        doc = SimpleDocTemplate(
            filename,
            pagesize=A4,
            leftMargin=1.47*cm,
            rightMargin=1.47*cm,
            topMargin=1.0*cm, 
            # Aumenta bottomMargin para reservar espaço do rodapé e evitar sobreposição da assinatura
            bottomMargin=4.0*cm,
            _pageBreakQuick=0
        )

        elements = []
        styles = getSampleStyleSheet()

        style_texto = ParagraphStyle('Texto', parent=styles['Normal'], fontName='Times-Roman', fontSize=10, leading=12, alignment=TA_JUSTIFY, spaceAfter=6)
        style_cell = ParagraphStyle('Cell', parent=styles['Normal'], fontName='Times-Roman', fontSize=8, leading=9, alignment=TA_CENTER)
        style_cell_dias = ParagraphStyle('CellDias', parent=styles['Normal'], fontName='Times-Roman', fontSize=8, leading=9, alignment=TA_LEFT)
        
        style_ass_left = ParagraphStyle('AssLeft', parent=styles['Normal'], fontName='Times-Roman', fontSize=10, alignment=TA_LEFT, leading=12, leftIndent=0, firstLineIndent=0, spaceBefore=0, spaceAfter=0)
        style_ass_center = ParagraphStyle('AssCenter', parent=styles['Normal'], fontName='Times-Roman', fontSize=10, alignment=TA_CENTER, leading=10, spaceBefore=0, spaceAfter=0)
        style_ass_center_bold = ParagraphStyle('AssCenterBold', parent=styles['Normal'], fontName='Times-Bold', fontSize=10, alignment=TA_CENTER, leading=10, spaceBefore=0, spaceAfter=0)
        
        # Estilo para nome do servidor (mais legível, alinhado à esquerda)
        style_name = ParagraphStyle('Name', parent=styles['Normal'], fontName='Times-Roman', fontSize=9, alignment=TA_LEFT, leading=10)

        # 1. Logo
        logo_path = os.path.join(self.templates_dir, 'image.png')
        if os.path.exists(logo_path):
            try:
                # VOLTEI PARA AS MEDIDAS EXATAS QUE VOCÊ QUERIA
                logo = Image(logo_path, width=5.9*cm, height=4.7*cm)
                logo.hAlign = 'CENTER'
                logo.preserveAspectRatio = True
                elements.append(logo)
                elements.append(Spacer(1, 0.2*cm))
            except Exception: pass

        # 2. Texto
        data_doc = dados.get('data_doc', datetime.now().strftime("%d/%m/%Y"))
        try: ano = data_doc.split('/')[-1]
        except: ano = str(datetime.now().year)

        texto = f"A SECRETÁRIA EXECUTIVA DE PLANEJAMENTO E GESTÃO INTERNA DA SECRETARIA DA SAÚDE DO ESTADO DO CEARÁ, no uso de suas atribuições legais, e tendo em vista o que consta no Processo NUP: {dados.get('nup', '______')} (SUITE), Resolve conceder diárias o(a) servidor(a) lotado(a) na {dados.get('lotacao', '______')}, abaixo mencionado(a), a fim de que o(a) mesmo(a) possa, no mês de {dados.get('mes_referencia', '______')}/{ano}, deslocar-se ao(s) município(s) de {dados.get('municipios', '______')}, com a finalidade de tratar de assuntos do interesse daquela unidade administrativa, concedendo-lhe diárias em conformidade com o Decreto nº 35.922, de 27 de março de 2024 e a Portaria 143/2025 - SEPLAG, publicada em 19 de fevereiro de 2025, devendo a despesa correr à conta da dotação orçamentária da Secretaria da Saúde do Estado do Ceará."
        
        elements.append(Paragraph(texto, style_texto))
        elements.append(Spacer(1, 0.3*cm))

        # 3. Tabela
        header1 = ['NOME DO(A) SERVIDOR(A)', 'MATRÍCULA', 'CARGO /\nFUNÇÃO', 'DIÁRIAS', '', '', 'VALOR\nTOTAL', 'DIAS']
        header2 = ['', '', '', 'NÍVEL', 'QTE', 'VALOR\nUNITÁRIO', '', '']
        table_data = [header1, header2]
        total_geral = 0.0

        for s in servidores:
            # Normaliza nome para Title Case e usa estilo left para melhor leitura
            nome_formatado = title_case_name(s.get('nome', ''))
            v_uni = formatar_moeda(s.get('valor_unitario', 0)).replace("R$ ", "")
            v_tot = formatar_moeda(s.get('valor_total', 0)).replace("R$ ", "")
            qte = s.get('qte', 0)
            if isinstance(qte, (int, float)) and qte == int(qte): qte_str = str(int(qte))
            else: qte_str = str(qte).replace('.', ',')
            texto_dias = self._texto_dias_para_servidor(s)

            linha = [
                Paragraph(nome_formatado, style_name),
                s.get('matricula',''),
                Paragraph(s.get('cargo',''), style_cell),
                s.get('nivel',''),
                qte_str,
                v_uni,
                v_tot,
                Paragraph(texto_dias, style_cell_dias)
            ]
            table_data.append(linha)
            total_geral += s.get('valor_total', 0)

        table_data.append(['TOTAL', '', '', '', '', '', formatar_moeda(total_geral).replace("R$ ",""), ''])
        col_widths = [5.8*cm, 2.0*cm, 2.7*cm, 1.0*cm, 1.0*cm, 1.9*cm, 1.6*cm, 2.0*cm]
        
        t = Table(table_data, colWidths=col_widths, repeatRows=2)
        t.hAlign = 'LEFT' 
        
        t.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.black),
            ('BOX', (0,-1), (-1,-1), 0.5, colors.black),
            ('FONTNAME', (0,0), (-1,-1), 'Times-Roman'),
            ('FONTSIZE', (0,0), (-1,-1), 8),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('ALIGN', (0,2), (0,-2), 'LEFT'),
            ('ALIGN', (7,2), (7,-2), 'LEFT'),
            ('SPAN', (3,0), (5,0)), ('SPAN', (0,0), (0,1)), ('SPAN', (1,0), (1,1)),
            ('SPAN', (2,0), (2,1)), ('SPAN', (6,0), (6,1)), ('SPAN', (7,0), (7,1)),
            ('SPAN', (0,-1), (5,-1)),
            ('ALIGN', (0,-1), (5,-1), 'CENTER'),
            ('ALIGN', (6,-1), (6,-1), 'CENTER'),
            ('BACKGROUND', (0,-1), (-1,-1), colors.white),
            ('FONTNAME', (0,0), (-1,1), 'Times-Bold'),
            ('FONTNAME', (0,-1), (-1,-1), 'Times-Bold'),
        ]))
        elements.append(t)
        
        # 4. Assinatura
        meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
        try:
            dt_obj = datetime.strptime(data_doc, "%d/%m/%Y")
            dia_atual = dt_obj.day
            mes_atual = meses[dt_obj.month - 1]
            ano_atual = dt_obj.year
        except:
            dt_obj = datetime.now()
            dia_atual = dt_obj.day
            mes_atual = meses[dt_obj.month - 1]
            ano_atual = dt_obj.year

        assinante_nome = title_case_name(dados.get('assinante_nome', 'Carla Cristina Fonteles Barroso'))
        # Cargo do assinante em CAIXA ALTA (conforme solicitado) e sem negrito
        assinante_cargo = str(dados.get('assinante_cargo', 'SECRETÁRIA EXECUTIVA DE PLANEJAMENTO E GESTÃO INTERNA')).upper()

        bloco_assinatura = KeepTogether([
            Spacer(1, 0.2*cm), 
            Paragraph(f"SECRETARIA DA SAÚDE DO ESTADO DO CEARÁ, em Fortaleza, aos {dia_atual} de {mes_atual} de {ano_atual}.", style_ass_left),
            Spacer(1, 0.15*cm), 
            Paragraph(assinante_nome, style_ass_center),
            Spacer(1, 0.05*cm),
            Paragraph(assinante_cargo, style_ass_center),
        ])
        elements.append(bloco_assinatura)

        # 5. Spacer Mágico (fixo maior para garantir espaço entre assinatura e rodapé)
        elements.append(Spacer(1, 1.8*cm, isGlue=False))

        # 6. Rodapé Final
        elements.append(RodapeFinal(self.templates_dir))

        # Gera o PDF
        doc.build(elements)
        return filename

    def _texto_dias_para_servidor(self, s):
        texto = s.get('dias_editados')
        if not texto: texto = s.get('dias_formatado') or s.get('dias')
        if texto:
            s_texto = str(texto).strip()
            if s_texto and s_texto != 'A DEFINIR': return s_texto
        return "---"