#!/usr/bin/env python3
"""
Gerador de Diárias SESAP - Sistema de Geração de Documentos de Diárias
Secretaria da Saúde do Estado do Ceará

Versão: 3.0.0 (Refatorada)
"""

import sys
import os
import json
import argparse
import logging
from pathlib import Path
from datetime import datetime
import traceback
from typing import Optional

# Garante que o diretório atual esteja no path
sys.path.insert(0, os.path.dirname(__file__))

# Configuração de logging (usa pasta segura em %LOCALAPPDATA% quando possível)
# Evita erro quando a pasta 'logs' não existe no diretório atual (especialmente em executáveis)
user_local = os.getenv('LOCALAPPDATA') or os.getenv('APPDATA') or os.path.expanduser('~')
log_dir = os.path.join(user_local, 'Gerador_SESA', 'logs')
log_file = None
handlers = [logging.StreamHandler(sys.stdout)]
try:
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, 'gerador_sesa.log')
    handlers.insert(0, logging.FileHandler(log_file, encoding='utf-8'))
except Exception as e:
    # Se não for possível criar o diretório de logs, continua com output no stdout apenas
    print(f"⚠️ Aviso: não foi possível criar pasta de logs em {log_dir}: {e}")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=handlers
)
logger = logging.getLogger(__name__)
if log_file:
    logger.info(f"Logs sendo gravados em: {log_file}")
else:
    logger.info("Logs sendo impressos no stdout (nenhum arquivo de log disponível)")
class GeradorSESAP:
    """Classe principal do Gerador de Diárias SESAP"""

    VERSION = "3.0.0"
    CONFIG_FILE = "config_gerador_sesa.json"

    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.config = {}
        self.required_dirs = ["Documentos_Gerados", "templates", "logs"]
        self.required_templates = ["image.png", "rodape.jpeg"] # Ajustado para os nomes usados no PDFController

    def criar_estrutura_diretorios(self) -> bool:
        """Cria estrutura de diretórios necessária"""
        logger.info("Verificando estrutura de diretórios...")

        for dir_name in self.required_dirs:
            path = self.base_dir / dir_name
            if not path.exists():
                try:
                    path.mkdir(parents=True, exist_ok=True)
                    logger.info(f"✅ Diretório criado: {dir_name}")
                except Exception as e:
                    logger.error(f"❌ Erro ao criar diretório {dir_name}: {e}")
                    return False
        return True

    def validar_arquivos_necessarios(self) -> bool:
        """Valida se templates existem"""
        templates_dir = self.base_dir / "templates"
        for template in self.required_templates:
            # Verifica extensões flexíveis
            path = templates_dir / template
            if not path.exists():
                # Tenta variações (png/jpg/jpeg)
                alternatives = [template.rsplit('.', 1)[0] + ext for ext in ['.png', '.jpg', '.jpeg']]
                found = any((templates_dir / alt).exists() for alt in alternatives)
                if not found:
                    logger.warning(f"⚠️ Template não encontrado: {template}")
        return True

    def carregar_configuracao(self) -> bool:
        """Carrega configuração do JSON e garante valores padrão para chaves ausentes"""
        config_path = self.base_dir / self.CONFIG_FILE
        # Valores padrão mínimos que o app espera
        padrao = {
            "nup": "24001.082890/2025-84",
            "lotacao": "COORDENADORIA REGIONAL DE SAÚDE",
            "municipio": "Quixadá, Boa Viagem, Itatira, Quixeramobim, Fortaleza e Maracanaú",
            "mes_referencia": "Novembro",
            "data_doc": datetime.now().strftime("%d/%m/%Y"),
            "assinante_nome": "Carla Cristina Fonteles Barroso",
            "assinante_cargo": "SECRETÁRIA EXECUTIVA DE PLANEJAMENTO E GESTÃO INTERNA",
        }

        if not config_path.exists():
            # cria um arquivo com a configuração padrão e usa esses valores
            self.criar_configuracao_padrao()
            # após criar, garante que self.config tem pelo menos os padrões
            for k, v in padrao.items():
                self.config.setdefault(k, v)
            return True

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
            # Mescla valores carregados com os padrões para evitar chaves vazias
            self.config = {**padrao, **loaded}
            return True
        except Exception as e:
            logger.error(f"❌ Erro ao carregar configuração: {e}")
            return False

    def criar_configuracao_padrao(self) -> None:
        """Cria JSON padrão se não existir"""
        config_path = self.base_dir / self.CONFIG_FILE
        config_padrao = {
            "nup": "24001.082890/2025-84",
            "lotacao": "COORDENADORIA REGIONAL DE SAÚDE",
            "municipio": "Quixadá, Boa Viagem, Itatira, Quixeramobim, Fortaleza e Maracanaú",
            "mes_referencia": "Novembro",
            "assinante_nome": "Cristina Fonteles Barroso",
            "assinante_cargo": "SECRETÁRIA EXECUTIVA"
        }
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config_padrao, f, ensure_ascii=False, indent=2)
            self.config = config_padrao
        except Exception:
            pass

    def gerar_pdf_interativo(self) -> None:
        """Executa a GUI (Tkinter)"""
        logger.info("Iniciando modo interativo (GUI)...")
        try:
            from views.main_window_ctk import App
            app = App()
            app.mainloop()
            logger.info("Aplicação encerrada.")
        except Exception as e:
            logger.error(f"❌ Erro fatal na GUI: {e}")
            traceback.print_exc()
            sys.exit(1)

    def gerar_pdf_batch(self, excel_file: str, output_file: Optional[str] = None) -> bool:
        """
        Gera PDF em modo batch (Corrigido para nova arquitetura)
        """
        logger.info(f"Iniciando modo batch: {excel_file}")

        try:
            # Importar módulos atualizados
            from models.excel_reader import ExcelReader
            from controllers.pdf_controller import PDFController

            # 1. Ler dados (CORREÇÃO AQUI: read retorna tupla)
            logger.info("Lendo Excel...")
            reader = ExcelReader()
            servidores, periodo_detectado = reader.read(excel_file)

            if not servidores:
                logger.error("❌ Nenhum servidor válido encontrado.")
                return False

            logger.info(f"✅ {len(servidores)} servidores processados.")

            # 2. Preparar metadados
            # Usa periodo detectado ou do config
            mes_ref = periodo_detectado if periodo_detectado else self.config.get("mes_referencia", "")
            
            dados_pdf = {
                "nup": self.config.get("nup", "SEM_NUP"),
                "lotacao": self.config.get("lotacao", ""),
                "municipios": self.config.get("municipio", ""),
                "mes_referencia": mes_ref,
                "data_doc": datetime.now().strftime("%d/%m/%Y"),
                "assinante_nome": self.config.get("assinante_nome", ""),
                "assinante_cargo": self.config.get("assinante_cargo", "")
            }

            # 3. Gerar PDF
            logger.info("Gerando PDF...")
            controller = PDFController()
            pdf_path = controller.generate(dados_pdf, servidores)

            if pdf_path and Path(pdf_path).exists():
                logger.info(f"✅ SUCESSO: PDF salvo em {pdf_path}")
                return True
            else:
                logger.error("❌ Falha na geração do arquivo PDF.")
                return False

        except Exception as e:
            logger.error(f"❌ Erro Batch: {e}")
            traceback.print_exc()
            return False

def main():
    parser = argparse.ArgumentParser(description="Gerador SESA v3.0")
    parser.add_argument('--batch', '-b', metavar='FILE', help='Modo Batch: processar arquivo Excel')
    parser.add_argument('--verbose', '-v', action='store_true', help='Logs detalhados')
    
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    app = GeradorSESAP()
    
    # Inicialização básica
    if not app.criar_estrutura_diretorios(): sys.exit(1)
    app.carregar_configuracao()
    app.validar_arquivos_necessarios()

    # Seletor de Modo
    if args.batch:
        if not Path(args.batch).exists():
            logger.error(f"Arquivo não encontrado: {args.batch}")
            sys.exit(1)
        success = app.gerar_pdf_batch(args.batch)
        sys.exit(0 if success else 1)
    else:
        app.gerar_pdf_interativo()

if __name__ == "__main__":
    main()