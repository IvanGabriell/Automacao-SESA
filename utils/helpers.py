import re

def formatar_moeda(valor):
    try:
        return f"R$ {float(valor):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    except:
        return "R$ 0,00"

def para_float(valor):
    if valor is None: return 0.0
    if isinstance(valor, (int, float)): return float(valor)
    try:
        if isinstance(valor, float): return valor
        s = str(valor).strip()
        s = re.sub(r'[^\d,\-.]', '', s)
        if not s: return 0.0
        if ',' in s:
            if s.count(',') == 1: s = s.replace(',', '.')
            else: 
                parts = s.split(',')
                s = ''.join(parts[:-1]) + '.' + parts[-1]
        return float(s)
    except:
        return 0.0

def calcular_total(qte, valor_unitario):
    try:
        return round(float(qte) * float(valor_unitario), 2)
    except:
        return 0.0

def parse_dias_input(entrada_raw):
    """
    Lógica 'Força Bruta': Extrai todos os dias válidos.
    Ex: '16, 17, 18' -> '16, 17, 18.' (QTE 1.5)
    """
    if entrada_raw is None:
        return 0.0, ""

    s = str(entrada_raw).strip()
    # Limpeza básica
    s = re.sub(r'\bdias?\b\.?', '', s, flags=re.IGNORECASE).strip()
    s = s.replace(';', ',').replace('.', ',') # Transforma tudo em separador comum
    
    if not s: return 0.0, ""

    qte_total = 0.0
    dias_processados = set() # Evita duplicatas
    partes_formatadas = []

    # 1. Primeiro procuramos por INTERVALOS (Hífen)
    # Regex para pegar coisas como '08-10' ou '08 a 10'
    s_temp = re.sub(r'\s+(a|ao)\s+', '-', s, flags=re.IGNORECASE)
    ranges = re.findall(r'(\d+)\s*-\s*(\d+)', s_temp)
    
    for inicio_s, fim_s in ranges:
        try:
            ini, fim = int(inicio_s), int(fim_s)
            if 1 <= ini <= 31 and 1 <= fim <= 31 and ini <= fim:
                # Adiciona ao set para não contar como dia solto depois
                dias_novos = 0
                for d in range(ini, fim + 1):
                    if d not in dias_processados:
                        dias_processados.add(d)
                        dias_novos += 1
                
                if dias_novos > 0:
                    # Regra SESA para Range: N - 0.5
                    qtd_dias = fim - ini + 1
                    val = 0.5 if qtd_dias == 1 else qtd_dias - 0.5
                    qte_total += val
                    partes_formatadas.append(f"{ini:02d}-{fim:02d}")
        except: pass

    # 2. Agora procuramos por NÚMEROS SOLTOS na string original
    # Substituímos os hifens por espaço para não pegar os números do range de novo
    s_sem_range = re.sub(r'\d+\s*-\s*\d+', '', s_temp)
    numeros = re.findall(r'\d+', s_sem_range)

    # Lista temporária para ordenar os dias soltos
    dias_soltos_temp = []

    for num_s in numeros:
        try:
            d = int(num_s)
            if 1 <= d <= 31:
                if d not in dias_processados:
                    dias_processados.add(d)
                    dias_soltos_temp.append(d)
                    # Regra SESA para Solto: 0.5
                    qte_total += 0.5
        except: pass

    # Adiciona os dias soltos ordenados
    dias_soltos_temp.sort()
    for d in dias_soltos_temp:
        partes_formatadas.append(f"{d:02d}")

    if not partes_formatadas:
        # Se falhou tudo mas tem texto, retorna o texto bruto e tenta chutar QTE
        # Isso garante que apareça ALGO no PDF em vez de nada.
        return 0.0, s

    texto_final = ", ".join(partes_formatadas) + "."
    return qte_total, texto_final


def title_case_name(name: str) -> str:
    """Normaliza nomes para Title Case, mantendo conectivos em minúsculo.
    Exemplos:
    - "IVAN GABRIEL" -> "Ivan Gabriel"
    - "rafaelle dantas Bezerra" -> "Rafaelle Dantas Bezerra"
    - "MARIA DE SOUZA" -> "Maria de Souza"  ("de" em minúsculo)
    Preserva espaços múltiplos e trata hífens corretamente (ex.: "Joao-Pedro" -> "Joao-Pedro").
    """
    if not name:
        return ''
    try:
        s = str(name).strip()
        s = re.sub(r'\s+', ' ', s)
        smalls = {'de', 'do', 'da', 'dos', 'das', 'e', 'em', 'a', 'o', 'as', 'os'}

        def cap_word(w, is_first=False):
            # Mantém partes com hífen e apóstrofo corretas
            parts = re.split(r"([-'])", w)
            res_parts = []
            for p in parts:
                if p in "-'":
                    res_parts.append(p)
                else:
                    p_low = p.lower()
                    if not p_low:
                        res_parts.append(p)
                    else:
                        # Se for pequeno conectivo e não for a primeira palavra, deixar minúsculo
                        if not is_first and p_low in smalls:
                            res_parts.append(p_low)
                        else:
                            res_parts.append(p_low.capitalize())
            return ''.join(res_parts)

        words = s.split(' ')
        new_words = [cap_word(words[0], is_first=True)] if words else []
        for w in words[1:]:
            new_words.append(cap_word(w, is_first=False))
        return ' '.join(new_words)
    except Exception:
        return str(name)