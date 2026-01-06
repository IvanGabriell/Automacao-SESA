# config_manager.py
import json
import os

class ConfigManager:
    def __init__(self, config_path='config_sesa.json'):
        self.config_path = config_path
        self.config = self._carregar_config()
    
    def _carregar_config(self):
        default = {
            'valor_unitario': 137.78,
            'nup_padrao': '_________',
            'lotacao_padrao': 'SECRETARIA DA SAÚDE',
            'municipio_padrao': 'FORTALEZA'
        }
        
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        
        return default
    
    def get_valor_unitario(self):
        return float(self.config.get('valor_unitario', 137.78))