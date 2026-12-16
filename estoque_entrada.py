"""
Nome(s): José Eduardo Silva Vidal Pereira

Módulo 2A - Entrada de produtos (estoque_entrada.py)
A lista de produtos (lista de dicionários) é recebida e devolvida por parâmetro/retorno;
não há variável global. Cada produto é um dicionário com as chaves:
codigo, nome, data_fabricacao, fornecedor, quantidade, local, valor_unitario.
"""
import config
import relatorio_modelo
import utils

FORMATOS = {"1": "txt", "2": "json"}


# ---------------------------------------------------------------- buscas e regras
def buscar_por_codigo(produtos, codigo):
    """Retorna o produto com o código informado (ignora maiúsculas) ou None."""
    for produto in produtos:
        if produto["codigo"].upper() == codigo.strip().upper():
            return produto
    return None


def buscar_por_nome(produtos, nome):
    """Retorna o produto com o nome informado (ignora maiúsculas e espaços extras) ou None."""
    for produto in produtos:
        if utils.normalizar_texto(produto["nome"]) == utils.normalizar_texto(nome):
            return produto
    return None


def verificar_duplicidade(produtos, codigo, nome):
    """
    Aplica as regras de duplicidade. Retorna "novo" ou "fusao" (nova entrada de um
    produto já cadastrado). Levanta ValueError nos conflitos de código ou de nome.
    """
    por_codigo = buscar_por_codigo(produtos, codigo)
    if por_codigo is not None:
        if utils.normalizar_texto(por_codigo["nome"]) == utils.normalizar_texto(nome):
            return "fusao"
        raise ValueError(f"conflito de código: '{por_codigo['codigo']}' já pertence ao produto "
                         f"'{por_codigo['nome']}'")
    por_nome = buscar_por_nome(produtos, nome)
    if por_nome is not None:
        raise ValueError(f"produto já cadastrado com o código {por_nome['codigo']}")
    return "novo"


# ---------------------------------------------------------------- cálculos
def calcular_custo_medio(qtd_atual, valor_atual, qtd_nova, valor_novo):
    """Custo médio ponderado = (qtd_atual*valor_atual + qtd_nova*valor_novo) / (qtd_atual+qtd_nova)."""
    try:
        return (qtd_atual * valor_atual + qtd_nova * valor_novo) / (qtd_atual + qtd_nova)
    except ZeroDivisionError:
        raise ValueError("a quantidade total do produto não pode ser zero") from None


def calcular_valor_total_estoque(produtos):
    """Soma quantidade x valor unitário de todos os produtos."""
    return sum(p["quantidade"] * p["valor_unitario"] for p in produtos)


# ---------------------------------------------------------------- cadastro
def criar_produto(codigo, nome, data_fabricacao, fornecedor, quantidade, local, valor_unitario):
    """Monta o dicionário do produto, validando as regras de negócio (ValueError se violadas)."""
    if quantidade <= 0:
        raise ValueError("a quantidade deve ser maior que zero")
    if valor_unitario <= 0:
        raise ValueError("o valor unitário deve ser maior que zero")
    return {
        "codigo": codigo,
        "nome": nome,
        "data_fabricacao": data_fabricacao,
        "fornecedor": fornecedor,
        "quantidade": quantidade,
        "local": local,
        "valor_unitario": float(valor_unitario),
    }


def fundir_entrada(produto, quantidade_nova, valor_novo):
    """Nova entrada de produto existente: soma a quantidade e recalcula o custo médio."""
    if quantidade_nova <= 0 or valor_novo <= 0:
        raise ValueError("quantidade e valor unitário devem ser maiores que zero")
    # o custo médio usa a quantidade ANTES da soma, por isso é calculado primeiro
    produto["valor_unitario"] = calcular_custo_medio(
        produto["quantidade"], produto["valor_unitario"], quantidade_nova, valor_novo)
    produto["quantidade"] += quantidade_nova


def ler_produto_novo(codigo, nome):
    """Lê os demais dados de um produto novo e devolve o dicionário pronto."""
    data = utils.ler_data("Data de fabricação (DD/MM/AAAA): ")
    fornecedor = utils.ler_texto("Fornecedor: ")
    quantidade = utils.ler_inteiro("Quantidade (inteiro maior que 0): ", minimo=1)
    local = utils.ler_texto("Local de armazenagem (ex.: A-01-02 = rua-coluna-nível): ").upper()
    valor = utils.ler_float("Valor unitário em R$ (maior que 0): ", minimo=0, exclusivo=True)
    return criar_produto(codigo, nome, data, fornecedor, quantidade, local, valor)


def cadastrar_produtos(produtos):
    """
    Laço de cadastro: repete até haver no mínimo config.MINIMO_PRODUTOS produtos distintos.
    Código/nome repetidos seguem as regras de duplicidade. Devolve a mesma lista.
    """
    print("\n--- Entrada de produtos ---")
    while True:
        try:
            codigo = utils.ler_texto("Código do produto: ").upper()
            nome = utils.ler_texto("Nome do produto: ")
            situacao = verificar_duplicidade(produtos, codigo, nome)
        except ValueError as erro:
            print(f"Cadastro recusado: {erro}.")
        else:
            if situacao == "fusao":
                existente = buscar_por_codigo(produtos, codigo)
                print(f"Produto já cadastrado: será uma nova entrada de '{existente['nome']}'.")
                quantidade = utils.ler_inteiro("Quantidade recebida (inteiro maior que 0): ", minimo=1)
                valor = utils.ler_float("Valor unitário desta entrada em R$: ", minimo=0, exclusivo=True)
                fundir_entrada(existente, quantidade, valor)
                print(f"Entrada registrada: {existente['quantidade']} un, custo médio "
                      f"{utils.formatar_moeda(existente['valor_unitario'])}.")
            else:
                produtos.append(ler_produto_novo(codigo, nome))
                print("Produto cadastrado com sucesso.")

        faltam = config.MINIMO_PRODUTOS - len(produtos)
        if faltam > 0:
            print(f"Produtos distintos cadastrados: {len(produtos)}. "
                  f"Faltam {faltam} para o mínimo de {config.MINIMO_PRODUTOS}.")
        elif utils.ler_opcao("Cadastrar outro produto? (S/N): ", ["S", "N"]) == "N":
            break
    return produtos


# ---------------------------------------------------------------- exibição
def listar_posicao_estoque(produtos):
    """Exibe a posição do estoque e devolve o valor total do estoque."""
    if not produtos:
        print("Nenhum produto cadastrado ainda.")
        return 0.0
    print(f"\n{'Código':<8}{'Nome':<22}{'Local':<10}{'Qtd':>6}{'Valor unit.':>14}{'Valor total':>16}")
    print("-" * 76)
    for p in produtos:
        total = p["quantidade"] * p["valor_unitario"]
        print(f"{p['codigo']:<8}{p['nome'][:21]:<22}{p['local']:<10}{p['quantidade']:>6}"
              f"{utils.formatar_moeda(p['valor_unitario']):>14}{utils.formatar_moeda(total):>16}")
    total_estoque = calcular_valor_total_estoque(produtos)
    print("-" * 76)
    print(f"Valor total do estoque: {utils.formatar_moeda(total_estoque)}")
    return total_estoque


# ---------------------------------------------------------------- relatório
def gerar_relatorio_estoque_entrada(produtos, formato, autores=None):
    """Gera o relatório de entrada (txt/json) pelo modelo. Devolve o caminho ou None."""
    if not produtos:
        print("Não há produtos cadastrados para gerar o relatório.")
        return None
    total = calcular_valor_total_estoque(produtos)
    linhas = ["Código | Nome | Local | Quantidade | Valor unitário | Valor total"]
    for p in produtos:
        linhas.append(f"{p['codigo']} | {p['nome']} | {p['local']} | {p['quantidade']} | "
                      f"{utils.formatar_moeda(p['valor_unitario'])} | "
                      f"{utils.formatar_moeda(p['quantidade'] * p['valor_unitario'])}")
    secoes = [
        {"titulo": "POSIÇÃO DO ESTOQUE", "linhas": linhas},
        {"titulo": "RESUMO", "linhas": [f"Produtos distintos: {len(produtos)}",
                                        f"Valor total do estoque: {utils.formatar_moeda(total)}"]},
    ]
    resumo = {"produtos_distintos": len(produtos), "valor_total_estoque": round(total, 2)}
    cabecalho = relatorio_modelo.criar_cabecalho(
        "estoque_entrada", "Entrada de produtos", autores or config.AUTORES)
    try:
        caminho = relatorio_modelo.salvar_relatorio(
            cabecalho, secoes, {"produtos": produtos}, resumo, formato)
    except ValueError as erro:
        print(f"Relatório não gerado: {erro}.")
        return None
    if caminho:
        print(f"Relatório gerado: {caminho}")
    return caminho


# ---------------------------------------------------------------- menu
def menu_entrada(produtos=None):
    """Menu do módulo 2A. Recebe e devolve a lista de produtos (compartilhada com a saída)."""
    if produtos is None:
        produtos = []
    try:
        while True:
            print("\n=== ESTOQUE - ENTRADA DE PRODUTOS ===")
            print("1 - Cadastrar produtos\n2 - Posição do estoque\n3 - Gerar relatório (1-TXT / 2-JSON)\n0 - Voltar")
            opcao = utils.ler_opcao("Escolha: ", ["1", "2", "3", "0"])
            if opcao == "1":
                cadastrar_produtos(produtos)
            elif opcao == "2":
                listar_posicao_estoque(produtos)
            elif opcao == "3":
                formato = utils.ler_opcao("Formato (1-TXT / 2-JSON): ", ["1", "2"])
                gerar_relatorio_estoque_entrada(produtos, FORMATOS[formato])
            else:
                break
    finally:
        print("Retornando ao menu...")
    return produtos


if __name__ == "__main__":
    menu_entrada()
