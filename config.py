"""
Nome(s): José Eduardo Silva Vidal Pereira

config.py - constantes do projeto Estoque Certo Ltda.
Este arquivo traz as constantes usadas pelo Módulo 2 (Estoque) e pelo modelo de
relatório. Os demais módulos acrescentam aqui as suas (turnos, sócios, tabelas de RH).
"""

EMPRESA = "Estoque Certo Ltda."
AUTORES = ["José Eduardo Silva Vidal Pereira"]          # trocar pelo(s) nome(s) da equipe

PASTA_RELATORIOS = "relatorios"   # pasta onde os .txt/.json são gravados

# Módulo 2A - entrada de produtos
MINIMO_PRODUTOS = 10              # mínimo de produtos distintos a cadastrar

# Módulo 2B - saída de produtos / pedidos
LIMITE_PEDIDOS_DIA = 10           # máximo de pedidos por dia
PREFIXO_PEDIDO = "PED"            # PED-001, PED-002, ...
