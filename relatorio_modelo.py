"""
Nome(s): José Eduardo Silva Vidal Pereira

relatorio_modelo.py - único lugar do projeto que grava arquivos de relatório.
Os módulos montam o conteúdo e chamam salvar_relatorio().
"""
import json
import os
from datetime import datetime

import config

FORMATOS_VALIDOS = ("txt", "json")
LARGURA = 60


def criar_cabecalho(modulo, titulo, autores):
    """Retorna o dicionário de cabeçalho (empresa, módulo, título, data/hora e autores)."""
    return {
        "empresa": config.EMPRESA,
        "modulo": modulo,
        "titulo": titulo,
        "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "autores": list(autores),
    }


def _caminho_arquivo(modulo, extensao):
    """Monta pasta/<modulo>_<AAAAMMDD_HHMMSS>.<extensao>."""
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(config.PASTA_RELATORIOS, f"{modulo}_{carimbo}.{extensao}")


def _gravar(caminho, conteudo):
    """Grava o texto em UTF-8; em caso de falha avisa o usuário e devolve None."""
    try:
        os.makedirs(config.PASTA_RELATORIOS, exist_ok=True)
        with open(caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write(conteudo)
    except OSError as erro:  # inclui PermissionError
        print(f"Não foi possível gravar o relatório ({erro}). "
              f"Verifique a permissão da pasta '{config.PASTA_RELATORIOS}' e o espaço em disco.")
        return None
    return caminho


def gerar_txt(cabecalho, secoes):
    """Grava o relatório .txt no layout padrão. Retorna o caminho (ou None se falhar)."""
    gerado = datetime.strptime(cabecalho["gerado_em"], "%Y-%m-%d %H:%M:%S")
    nome_modulo = cabecalho["modulo"].replace("_", " ").upper()
    linhas = [
        "=" * LARGURA,
        f"{cabecalho['empresa'].upper()} - RELATÓRIO {nome_modulo} - {cabecalho['titulo'].upper()}",
        f"Gerado em: {gerado.strftime('%d/%m/%Y %H:%M:%S')} Autor(es): {', '.join(cabecalho['autores'])}",
        "=" * LARGURA,
    ]
    for numero, secao in enumerate(secoes, start=1):
        linhas.append(f"[{numero}] {secao['titulo']}")
        linhas.extend(secao["linhas"])
        linhas.append("")
    linhas.append("=" * LARGURA)
    return _gravar(_caminho_arquivo(cabecalho["modulo"], "txt"), "\n".join(linhas) + "\n")


def gerar_json(cabecalho, dados, resumo):
    """Grava o relatório .json (indent=4, ensure_ascii=False). Retorna o caminho (ou None)."""
    conteudo = dict(cabecalho)
    conteudo["dados"] = dados
    conteudo["resumo"] = resumo
    texto = json.dumps(conteudo, indent=4, ensure_ascii=False, default=str)
    return _gravar(_caminho_arquivo(cabecalho["modulo"], "json"), texto + "\n")


def salvar_relatorio(cabecalho, secoes, dados, resumo, formato):
    """Chama gerar_txt ou gerar_json conforme `formato`. Formato inválido -> ValueError."""
    formato = str(formato).strip().lower()
    if formato not in FORMATOS_VALIDOS:
        raise ValueError(f"formato '{formato}' inválido. Use 'txt' ou 'json'")
    if formato == "txt":
        return gerar_txt(cabecalho, secoes)
    return gerar_json(cabecalho, dados, resumo)
