import openpyxl
import re
import unicodedata
from utils.helpers import parse_dias_input, calcular_total, para_float

def _normalize_str(s):
    if not s: return ''
    try:
        return unicodedata.normalize('NFKD', str(s)).encode('ASCII','ignore').decode('ASCII').upper()
    except:
        return str(s).upper()

class ExcelReader:
    def __init__(self, config_manager=None):
        self.config_manager = config_manager
        self.valor_padrao = 137.78
    
    def read(self, filepath):
        try:
            print(f"🔍 Lendo Excel: {filepath}")
            wb = openpyxl.load_workbook(filepath, data_only=True)
            ws = wb.active
            
            servidores = self._leitura_direta(ws)
            servidores_unicos = self._remover_duplicatas(servidores)
            
            print(f"✅ Processamento concluído. {len(servidores_unicos)} servidores lidos.")
            return servidores_unicos, "Periodo Auto"
        except Exception as e:
            print(f"❌ Erro Excel: {e}")
            return [], ""

    def _leitura_direta(self, ws):
        servidores = []
        col_dias_idx = -1
        
        # 1. Procura Cabeçalho (DIAS/PERIODO)
        for col in range(1, 31):
            for r in range(1, 10): # Olha nas 10 primeiras linhas
                val = _normalize_str(ws.cell(row=r, column=col).value)
                if ("DIAS" in val or "PERIODO" in val) and "QTE" not in val and "VALOR" not in val:
                    col_dias_idx = col
                    break
            if col_dias_idx != -1: break

        # 2. Scanner de Conteúdo (Se não achar cabeçalho)
        if col_dias_idx == -1:
            melhor_col = -1
            max_numeros = 0
            for col in range(4, 26):
                contagem = 0
                for r in range(15, 60):
                    val = str(ws.cell(row=r, column=col).value).strip()
                    # Se tiver vírgula e número, conta ponto
                    if re.search(r'\d', val) and (',' in val or '-' in val or len(val) < 5):
                        contagem += 1
                if contagem > max_numeros:
                    max_numeros = contagem
                    melhor_col = col
            
            if max_numeros > 0:
                col_dias_idx = melhor_col

        # 3. Leitura das Linhas
        for row_idx in range(1, ws.max_row + 1):
            row = [ws.cell(row=row_idx, column=c).value for c in range(1, 21)]
            
            if len(row) > 8 and row[1] and str(row[1]).strip().replace('-','').isdigit():
                nome = str(row[3]).strip()
                if "NOME" in nome.upper(): continue

                # Pega QTE original do Excel (Coluna G = índice 6)
                qte_excel = para_float(row[6])
                
                # Pega Texto dos Dias
                raw_dias = ""
                if col_dias_idx:
                    val = ws.cell(row=row_idx, column=col_dias_idx).value
                    if val: raw_dias = str(val).strip()

                # --- PROCESSAMENTO PRINCIPAL ---
                # Passa o texto cru para o Helper fazer a mágica
                qte_calc, dias_fmt = parse_dias_input(raw_dias)
                
                # Lógica de Decisão:
                # 1. Se o Helper achou dias válidos, usa o cálculo dele (QTE Calculada) e o texto formatado.
                if qte_calc > 0:
                    qte_final = qte_calc
                    dias_final = dias_fmt
                # 2. Se o Helper falhou (texto estranho), mas tem QTE no Excel, usa QTE do Excel e Texto Bruto.
                elif qte_excel > 0:
                    qte_final = qte_excel
                    dias_final = dias_fmt if dias_fmt else raw_dias
                # 3. Zerado
                else:
                    qte_final = 0.0
                    dias_final = ""

                valor_unit = para_float(row[7]) if row[7] else self.valor_padrao
                
                servidor = {
                    'nome': nome,
                    'matricula': str(row[1]).strip(),
                    'cargo': str(row[4]).strip() if row[4] else "",
                    'nivel': str(row[5]).strip() if row[5] else "",
                    'qte': float(qte_final),
                    'valor_unitario': valor_unit,
                    'valor_total': calcular_total(qte_final, valor_unit),
                    'dias_editados': dias_final,
                    'dias': dias_final,
                    'dias_formatado': dias_final
                }
                servidores.append(servidor)
        
        return servidores

    def _remover_duplicatas(self, servidores):
        agrupados = {}
        for s in servidores:
            key = s['matricula']
            if key not in agrupados:
                agrupados[key] = s
            else:
                agrupados[key]['valor_total'] += s['valor_total']
                
                # Junta os textos
                t1 = agrupados[key]['dias_editados']
                t2 = s['dias_editados']
                
                if t1 and t2:
                    combinado = f"{t1}, {t2}"
                    # Recalcula tudo junto
                    nova_qte, novo_texto = parse_dias_input(combinado)
                    agrupados[key]['qte'] = nova_qte
                    agrupados[key]['dias_editados'] = novo_texto
                    agrupados[key]['dias_formatado'] = novo_texto
                    agrupados[key]['valor_total'] = calcular_total(nova_qte, agrupados[key]['valor_unitario'])
                elif t2:
                    agrupados[key]['dias_editados'] = t2
                    agrupados[key]['qte'] += s['qte']

        return list(agrupados.values())