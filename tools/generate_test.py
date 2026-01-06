from controllers.pdf_controller import PDFController
p = PDFController()
dados = {'mes_referencia':'Dezembro','data_doc':'15/12/2025','nup':'24001.082890/2025-84','lotacao':'Test','municipios':'A'}
path = p.generate(dados, [])
print('PDF gerado em:', path)