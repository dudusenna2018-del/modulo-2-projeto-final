"""
Nome(s): José Eduardo Silva Vidal Pereira

Módulo 2B - Saída de produtos / pedidos (estoque_saida.py)
Usa a MESMA lista de produtos do módulo 2A (recebida como parâmetro, sem global).
Cada pedido é um dicionário; os pedidos do dia ficam em uma lista que o main.py guarda.
"""
import config
import relatorio_modelo
import utils

FORMATOS = {"1": "txt", "2": "json"}


# ---------------------------------------------------------------- regras
def buscar_produto(produtos, termo):
    """Procura por código ou nome (sem diferenciar maiúsculas). KeyError se não existir."""
    alvo = utils.normalizar_texto(termo)
    for produto in produtos:
        if produto["codigo"].lower() == alvo or utils.normalizar_texto(produto["nome"]) == alvo:
            return produto
    raise KeyError("produto não encontrado")


def definir_status(estoque, solicitado):
    """
    Retorna (status, atendido, pendente):
      estoque >= solicitado -> ATENDIDO | 0 < estoque < solicitado -> PARCIAL | estoque = 0 -> NÃO ATENDIDO
    """
    if solicitado <= 0:
        raise ValueError("a quantidade solicitada deve ser maior que zero")
    if estoque >= solicitado:
        return "ATENDIDO", solicitado, 0
    if estoque > 0:
        return "PARCIAL", estoque, solicitado - estoque
    return "NÃO ATENDIDO", 0, solicitado


def limite_atingido(pedidos_dia):
    """True quando já foram registrados config.LIMITE_PEDIDOS_DIA pedidos no dia."""
    return len(pedidos_dia) >= config.LIMITE_PEDIDOS_DIA


def gerar_codigo_pedido(pedidos_dia):
    """Gera PED-001, PED-002... a partir do contador de pedidos do dia."""
    return f"{config.PREFIXO_PEDIDO}-{len(pedidos_dia) + 1:03d}"


def registrar_pedido(produto, pedidos_dia, cliente, solicitado):
    """Cria o pedido, atualiza o estoque do produto e guarda o pedido na lista do dia."""
    if limite_atingido(pedidos_dia):
        raise ValueError(f"limite de {config.LIMITE_PEDIDOS_DIA} pedidos por dia atingido; "
                         "novos pedidos só no próximo dia")
    estoque_antes = produto["quantidade"]
    status, atendido, pendente = definir_status(estoque_antes, solicitado)
    produto["quantidade"] = estoque_antes - atendido
    pedido = {
        "pedido": gerar_codigo_pedido(pedidos_dia),
        "codigo_produto": produto["codigo"],
        "produto": produto["nome"],
        "cliente": cliente,
        "estoque_antes": estoque_antes,
        "solicitado": solicitado,
        "atendido": atendido,
        "pendente": pendente,
        "status": status,
        "estoque_depois": produto["quantidade"],
        "valor_atendido": atendido * produto["valor_unitario"],
    }
    pedidos_dia.append(pedido)
    return pedido


def calcular_resumo_dia(pedidos_dia):
    """Totais do dia: itens atendidos, itens pendentes e valor atendido."""
    return {
        "pedidos": len(pedidos_dia),
        "itens_atendidos": sum(p["atendido"] for p in pedidos_dia),
        "itens_pendentes": sum(p["pendente"] for p in pedidos_dia),
        "valor_atendido": sum(p["valor_atendido"] for p in pedidos_dia),
    }


# ---------------------------------------------------------------- entrada de dados
def novo_pedido(produtos, pedidos_dia):
    """Lê os dados de um pedido e o registra. Devolve o pedido ou None se não foi registrado."""
    if limite_atingido(pedidos_dia):
        print(f"Pedido bloqueado: o limite de {config.LIMITE_PEDIDOS_DIA} pedidos por dia foi atingido.")
        return None
    termo = utils.ler_texto("Código ou nome do produto: ")
    try:
        produto = buscar_produto(produtos, termo)
    except KeyError as erro:
        print(f"Pedido não registrado: {erro.args[0]}. Confira o código/nome na posição do estoque.")
        return None
    print(f"Produto: {produto['nome']} (estoque atual: {produto['quantidade']})")
    cliente = utils.ler_texto("Nome do cliente: ")
    solicitado = utils.ler_inteiro("Quantidade solicitada (inteiro maior que 0): ", minimo=1)
    try:
        pedido = registrar_pedido(produto, pedidos_dia, cliente, solicitado)
    except ValueError as erro:
        print(f"Pedido não registrado: {erro}.")
        return None
    print(f"{pedido['pedido']}: {pedido['status']} - atendido {pedido['atendido']}, "
          f"pendente {pedido['pendente']}, estoque após: {pedido['estoque_depois']}.")
    return pedido


# ---------------------------------------------------------------- exibição
def exibir_resumo_dia(pedidos_dia):
    """Mostra a tabela de pedidos do dia e os totais."""
    if not pedidos_dia:
        print("Nenhum pedido registrado hoje.")
        return
    print(f"\n{'Pedido':<9}{'Produto (estoque)':<24}{'Solic.':>7}{'Atend.':>7}{'Pend.':>7}"
          f"  {'Status':<14}{'Estoque após':>12}")
    print("-" * 82)
    for p in pedidos_dia:
        produto = f"{p['produto'][:14]} ({p['estoque_antes']})"
        print(f"{p['pedido']:<9}{produto:<24}{p['solicitado']:>7}{p['atendido']:>7}{p['pendente']:>7}"
              f"  {p['status']:<14}{p['estoque_depois']:>12}")
    resumo = calcular_resumo_dia(pedidos_dia)
    print("-" * 82)
    print(f"Itens atendidos: {resumo['itens_atendidos']} | Itens pendentes: {resumo['itens_pendentes']} | "
          f"Valor atendido: {utils.formatar_moeda(resumo['valor_atendido'])}")


# ---------------------------------------------------------------- relatório
def gerar_relatorio_estoque_saida(pedidos_dia, formato, autores=None):
    """Gera o relatório de saída (txt/json) pelo modelo. Devolve o caminho ou None."""
    if not pedidos_dia:
        print("Não há pedidos registrados hoje para gerar o relatório.")
        return None
    resumo = calcular_resumo_dia(pedidos_dia)
    linhas = ["Pedido | Produto (estoque) | Cliente | Solicitado | Atendido | Pendente | Status | Estoque após"]
    for p in pedidos_dia:
        linhas.append(f"{p['pedido']} | {p['produto']} ({p['estoque_antes']}) | {p['cliente']} | "
                      f"{p['solicitado']} | {p['atendido']} | {p['pendente']} | {p['status']} | "
                      f"{p['estoque_depois']}")
    secoes = [
        {"titulo": "PEDIDOS DO DIA", "linhas": linhas},
        {"titulo": "RESUMO DO DIA", "linhas": [
            f"Itens atendidos: {resumo['itens_atendidos']}",
            f"Itens pendentes: {resumo['itens_pendentes']}",
            f"Valor atendido: {utils.formatar_moeda(resumo['valor_atendido'])}"]},
    ]
    resumo_json = dict(resumo, valor_atendido=round(resumo["valor_atendido"], 2))
    cabecalho = relatorio_modelo.criar_cabecalho(
        "estoque_saida", "Saída de produtos / pedidos", autores or config.AUTORES)
    try:
        caminho = relatorio_modelo.salvar_relatorio(
            cabecalho, secoes, {"pedidos": pedidos_dia}, resumo_json, formato)
    except ValueError as erro:
        print(f"Relatório não gerado: {erro}.")
        return None
    if caminho:
        print(f"Relatório gerado: {caminho}")
    return caminho


# ---------------------------------------------------------------- menu
def menu_saida(produtos, pedidos_dia=None):
    """Menu do módulo 2B. Recebe a lista de produtos e os pedidos do dia; devolve os pedidos do dia."""
    if pedidos_dia is None:
        pedidos_dia = []
    try:
        while True:
            print("\n=== ESTOQUE - SAÍDA DE PRODUTOS / PEDIDOS ===")
            print(f"Pedidos hoje: {len(pedidos_dia)}/{config.LIMITE_PEDIDOS_DIA}")
            print("1 - Registrar pedido\n2 - Resumo do dia\n3 - Gerar relatório (1-TXT / 2-JSON)\n0 - Voltar")
            opcao = utils.ler_opcao("Escolha: ", ["1", "2", "3", "0"])
            if opcao == "1":
                if not produtos:
                    print("Não há produtos em estoque. Cadastre produtos na entrada primeiro.")
                else:
                    novo_pedido(produtos, pedidos_dia)
            elif opcao == "2":
                exibir_resumo_dia(pedidos_dia)
            elif opcao == "3":
                formato = utils.ler_opcao("Formato (1-TXT / 2-JSON): ", ["1", "2"])
                gerar_relatorio_estoque_saida(pedidos_dia, FORMATOS[formato])
            else:
                break
    finally:
        print("Retornando ao menu...")
    return pedidos_dia


if __name__ == "__main__":
    # teste isolado: usa um estoque de exemplo, já que a lista real vem do módulo 2A
    estoque_teste = [{"codigo": "P001", "nome": "Parafuso", "data_fabricacao": "01/06/2026",
                      "fornecedor": "Fornecedor X", "quantidade": 150, "local": "A-01-02",
                      "valor_unitario": 2.20}]
    menu_saida(estoque_teste)
