"""
Nome(s): José Eduardo Silva Vidal Pereira

utils.py - funções de leitura com validação e de formatação, reutilizadas por
todos os módulos. Toda leitura repete a pergunta até receber um valor válido.
"""
import math
from datetime import datetime


def normalizar_texto(texto):
    """Remove espaços extras e ignora maiúsculas/minúsculas (para comparar nomes)."""
    return " ".join(str(texto).split()).lower()


def ler_inteiro(mensagem, minimo=None, maximo=None):
    """Lê um número inteiro, repetindo a pergunta até receber um valor válido."""
    while True:
        try:
            try:
                valor = int(input(mensagem).strip())
            except ValueError:
                raise ValueError("digite um número inteiro, sem letras nem vírgula") from None
            if minimo is not None and valor < minimo:
                raise ValueError(f"o valor deve ser maior ou igual a {minimo}")
            if maximo is not None and valor > maximo:
                raise ValueError(f"o valor deve ser menor ou igual a {maximo}")
            return valor
        except ValueError as erro:
            print(f"Entrada inválida: {erro}. Tente novamente.")


def ler_float(mensagem, minimo=None, maximo=None, exclusivo=False):
    """Lê um número decimal (aceita vírgula). Com exclusivo=True, o mínimo/máximo não valem."""
    while True:
        try:
            try:
                valor = float(input(mensagem).strip().replace(",", "."))
                if not math.isfinite(valor):
                    raise ValueError
            except ValueError:
                raise ValueError("digite um número, por exemplo 2,50") from None
            if minimo is not None and (valor <= minimo if exclusivo else valor < minimo):
                raise ValueError(f"o valor deve ser {'maior que' if exclusivo else 'maior ou igual a'} {minimo}")
            if maximo is not None and (valor >= maximo if exclusivo else valor > maximo):
                raise ValueError(f"o valor deve ser {'menor que' if exclusivo else 'menor ou igual a'} {maximo}")
            return valor
        except ValueError as erro:
            print(f"Entrada inválida: {erro}. Tente novamente.")


def ler_texto(mensagem):
    """Lê um texto não vazio, sem espaços sobrando nas pontas ou repetidos."""
    while True:
        try:
            texto = " ".join(input(mensagem).split())
            if not texto:
                raise ValueError("o campo não pode ficar vazio")
            return texto
        except ValueError as erro:
            print(f"Entrada inválida: {erro}. Tente novamente.")


def ler_data(mensagem, permitir_futura=False):
    """Lê uma data DD/MM/AAAA válida e devolve o texto no mesmo formato."""
    while True:
        try:
            try:
                data = datetime.strptime(input(mensagem).strip(), "%d/%m/%Y")
            except ValueError:
                raise ValueError("data inexistente ou fora do formato DD/MM/AAAA") from None
            if not permitir_futura and data.date() > datetime.now().date():
                raise ValueError("a data não pode ser futura")
            return data.strftime("%d/%m/%Y")
        except ValueError as erro:
            print(f"Entrada inválida: {erro}. Tente novamente.")


def ler_opcao(mensagem, opcoes):
    """Lê uma opção que precisa estar na lista `opcoes` (ignora maiúsculas)."""
    validas = {str(opcao).lower(): str(opcao) for opcao in opcoes}
    while True:
        try:
            escolha = input(mensagem).strip().lower()
            if escolha not in validas:
                raise ValueError(f"escolha uma das opções: {', '.join(validas.values())}")
            return validas[escolha]
        except ValueError as erro:
            print(f"Opção inválida: {erro}.")


def formatar_moeda(valor):
    """Formata como R$ 1.234,56 (arredonda só na exibição)."""
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_percentual(valor):
    """Formata percentual com 2 casas decimais, por exemplo 80,00%."""
    return f"{valor:.2f}".replace(".", ",") + "%"
