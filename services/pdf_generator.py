# pdf_generator.py - GERADOR PARA SEU MODELO ESPECÍFICO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime
import locale

class PDFGerador:
    def __init__(self, config_manager=None):
        self.config_manager = config_manager
        # Configurar locale para português
        try:
            locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
        except:
            pass
    
    def gerar_pdf(self, servidores, dados_complementares, output_path):
        """Gera PDF no formato do modelo_padrao.pdf"""
        try:
            c = canvas.Canvas(output_path, pagesize=A4)
            width, height = A4
            
            # Configurações
            c.setFont("Helvetica", 10)
            
            # Cabeçalho
            self._desenhar_cabecalho(c, width, height, dados_complementares)
            
            # Tabela
            y_position = height - 8 * cm  # Posição inicial da tabela
            self._desenhar_tabela(c, servidores, y_position, width, height)
            
            # Rodapé
            self._desenhar_rodape(c, width, dados_complementares)
            
            c.save()
            return output_path
            
        except Exception as e:
            raise Exception(f"Erro ao gerar PDF: {str(e)}")
    
    def _desenhar_cabecalho(self, c, width, height, dados):
        """Desenha o cabeçalho do documento"""
        # Texto superior
        texto = [
            "A SECRETÁRIA EXECUTIVA DE PLANEJAMENTO E GESTÃO INTERNA DA SECRETARIA DA SAÚDE",
            "DO ESTADO DO CEARÁ, no uso de suas atribuições legais, e tendo em vista o que",
            f"consta no Processo NUP: {dados.get('nup', '__________')} {dados.get('SUITE', '___')}, Resolve",
            f"conceder diárias aos servidores lotados na {dados.get('lotacao', '__________')},",
            f"abaixo mencionado(a), a fim de que o(a) mesmo(a) possa, no mês de {dados.get('mes_extenso', '__________')}/{dados.get('ano_viagem', '____')},",
            f"deslocar-se ao(s) município(s) de {dados.get('municipio', '__________')}, com",
            "a finalidade de tratar de assuntos do interesse daquela unidade administrativa,",
            "concedendo-lhe diárias em conformidade com o Decreto nº 35.922, de 27 de março",
            "de 2024 e a Portaria 143/2025 - SEPLAG, publicada em 19 de fevereiro de 2025,",
            "devendo a despesa correr à conta da dotação orçamentária da Secretaria da",
            "Saúde do Estado do Ceará."
        ]
        
        y = height - 3 * cm
        for linha in texto:
            c.drawString(2 * cm, y, linha)
            y -= 0.5 * cm
    
    def _desenhar_tabela(self, c, servidores, y_start, width, height):
        """Desenha a tabela no formato do modelo"""
        # Cabeçalho da tabela
        headers = ["NOME DO(A) SERVIDOR(A)", "MATRÍCULA", "CARGO/ FUNÇÃO", "D I Á R I A S", "VALOR TOTAL", "DIAS"]
        subheaders = ["", "", "", "NÍVEL", "QTE", "VALOR UNITÁRIO", "", ""]
        
        # Coordenadas das colunas
        col_positions = [2*cm, 7*cm, 9.5*cm, 13.5*cm, 16*cm, 18.5*cm, 21*cm]
        col_widths = [5*cm, 2.5*cm, 4*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm]
        
        # Desenhar cabeçalho principal
        c.setFont("Helvetica-Bold", 9)
        for i, header in enumerate(headers):
            if i == 3:  # Coluna "D I Á R I A S"
                c.drawString(col_positions[i], y_start, "D I Á R I A S")
                # Desenhar linha divisória para subcabeçalhos
                c.line(col_positions[3], y_start - 0.2*cm, col_positions[6], y_start - 0.2*cm)
            elif i > 3:
                c.drawString(col_positions[i+2], y_start, header)
            else:
                c.drawString(col_positions[i], y_start, header)
        
        # Desenhar subcabeçalhos
        y_sub = y_start - 0.4*cm
        c.setFont("Helvetica", 8)
        sub_cols = ["", "", "", "NÍVEL", "QTE", "VALOR UNITÁRIO", "", ""]
        for i, sub in enumerate(sub_cols):
            if i < len(col_positions):
                c.drawString(col_positions[i], y_sub, sub)
        
        # Linhas da tabela
        y_current = y_start - 0.8*cm
        
        # Dados dos servidores
        c.setFont("Helvetica", 9)
        total_geral = 0
        
        for servidor in servidores:
            # Quebrar texto longo do nome
            nome = servidor['nome']
            if len(nome) > 30:
                nome = nome[:27] + "..."
            
            # Formatar valores
            qte = f"{servidor['qte']:.0f}" if servidor['qte'].is_integer() else f"{servidor['qte']:.2f}"
            valor_u = f"R$ {servidor['valor_u']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
            valor_total = f"R$ {servidor['valor']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
            
            # Desenhar linha
            c.drawString(col_positions[0], y_current, nome)
            c.drawString(col_positions[1], y_current, servidor['matricula'])
            c.drawString(col_positions[2], y_current, servidor['cargo'])
            c.drawString(col_positions[3], y_current, servidor['nivel'])
            c.drawString(col_positions[4], y_current, qte)
            c.drawString(col_positions[5], y_current, valor_u)
            c.drawString(col_positions[6], y_current, valor_total)
            # Dias - você pode adicionar a data se tiver
            # c.drawString(col_positions[7], y_current, servidor['dias'])
            
            total_geral += servidor['valor']
            y_current -= 0.5*cm
            
            # Quebra de página se necessário
            if y_current < 5*cm:
                c.showPage()
                y_current = height - 3*cm
        
        # Linha de total
        c.setFont("Helvetica-Bold", 10)
        y_current -= 0.3*cm
        c.drawString(col_positions[0], y_current, "T O T A L")
        total_formatado = f"R$ {total_geral:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        c.drawString(col_positions[6], y_current, total_formatado)
    
    def _desenhar_rodape(self, c, width, dados):
        """Desenha o rodapé do documento"""
        # Data atual
        hoje = datetime.now()
        dia = hoje.day
        mes = hoje.strftime("%B")  # Nome do mês
        ano = hoje.year
        
        # Traduzir mês para português
        meses_pt = {
            'January': 'janeiro', 'February': 'fevereiro', 'March': 'março',
            'April': 'abril', 'May': 'maio', 'June': 'junho',
            'July': 'julho', 'August': 'agosto', 'September': 'setembro',
            'October': 'outubro', 'November': 'novembro', 'December': 'dezembro'
        }
        mes_extenso = meses_pt.get(mes, mes)
        
        # Texto do rodapé
        c.setFont("Helvetica", 10)
        c.drawString(2*cm, 4*cm, f"SECRETARIA DA SAÚDE DO ESTADO DO CEARÁ, em Fortaleza, aos {dia} de {mes_extenso} de {ano}.")
        c.drawString(2*cm, 3.5*cm, "Carla Cristina Fonteles Barroso")
        c.drawString(2*cm, 3*cm, "SECRETÁRIA EXECUTIVA DE PLANEJAMENTO E GESTÃO INTERNA")
        
        # Informações de contato
        c.setFont("Helvetica", 8)
        c.drawString(2*cm, 2*cm, "Secretaria da Saúde do Estado do Ceará")
        c.drawString(2*cm, 1.7*cm, "Av. Almirante Barroso, 600 – Praia de Iracema CEP: 60060–440")
        c.drawString(2*cm, 1.4*cm, "Fortaleza / CE • Fone: (85) 3101.5123")