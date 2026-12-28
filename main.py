# Triagem de crédito com dados FICTÍCIOS (etapa 2: regras + resumo com LLM)
import csv

MODELO = "gemini-3.5-flash-lite"  # confira no AI Studio os modelos gratuitos

clientes = [
    {"nome": "Cliente A", "renda": 5000, "dividas": 500, "parcela": 400, "atrasos": 0},
    {"nome": "Cliente B", "renda": 3000, "dividas": 900, "parcela": 500, "atrasos": 0},
    {"nome": "Cliente C", "renda": 8000, "dividas": 1000, "parcela": 800, "atrasos": 3},
    {"nome": "Cliente D", "renda": 0,    "dividas": 200, "parcela": 300, "atrasos": 0},
    {"nome": "Cliente E", "renda": 1000, "dividas": -500, "parcela": 600, "atrasos": 0},
]

# Limites de exemplo, escolhidos para o exercício
LIMITE_COMPROMETIMENTO = 0.30
LIMITE_ATRASOS = 2


def analisar(cliente):
    """Devolve a lista de motivos para análise manual."""
    motivos = []
    if min(cliente["dividas"], cliente["parcela"], cliente["atrasos"]) < 0:
        motivos.append("valor negativo nos dados")
    if cliente["renda"] <= 0:
        motivos.append("renda ausente ou inválida")
    else:
        comprometimento = (cliente["dividas"] + cliente["parcela"]) / cliente["renda"]
        if comprometimento > LIMITE_COMPROMETIMENTO:
            motivos.append(f"comprometimento de {comprometimento:.1%} da renda")
    if cliente["atrasos"] >= LIMITE_ATRASOS:
        motivos.append(f"{cliente['atrasos']} atrasos")
    return motivos


def resumir(client, cliente, motivos):
    """Pede ao LLM um resumo. Ele não aprova nem reprova."""
    if "valor negativo nos dados" in motivos:
        return "Há valor negativo nos dados. Corrija antes de analisar.", True
    dados = {k: v for k, v in cliente.items() if k != "nome"}
    prompt = (
        "Resuma em até 2 frases o risco deste caso fictício de crédito. "
        "Use somente os dados informados e não recomende aprovar ou reprovar. "
        f"Dados (em reais): {dados}. Exceções apontadas pelas regras: {motivos}."
    )
    try:
        resposta = client.models.generate_content(model=MODELO, contents=prompt)
        texto = (resposta.text or "").strip()
        if not texto:
            raise ValueError("resposta vazia")
        return texto, True
    except Exception as erro:
        return f"ERRO ao gerar resumo: {erro}", False


CABECALHO = ["cliente", "situacao", "motivos", "resumo"]


def main():
    from google import genai
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font

    client = genai.Client()  # lê a variável de ambiente GEMINI_API_KEY

    linhas = []
    falhas = 0
    for c in clientes:
        motivos = analisar(c)
        if motivos:
            situacao = "ANÁLISE MANUAL"
            resumo, ok = resumir(client, c, motivos)
            if not ok:
                falhas += 1
        else:
            situacao, resumo = "sem exceções", "-"
        linhas.append([c["nome"], situacao, "; ".join(motivos) or "-", resumo])
        print(c["nome"], "-", situacao, resumo)

    with open("resultado.csv", "w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(CABECALHO)
        escritor.writerows(linhas)

    # Planilha com colunas largas e texto quebrado, para ler sem cortes
    planilha = Workbook()
    aba = planilha.active
    aba.title = "Triagem"
    aba.append(CABECALHO)
    for linha in linhas:
        aba.append(linha)
    for coluna, largura in zip("ABCD", (14, 20, 34, 80)):
        aba.column_dimensions[coluna].width = largura
    for linha in aba.iter_rows():
        for celula in linha:
            celula.alignment = Alignment(wrap_text=True, vertical="top")
            celula.font = Font(name="Arial", bold=celula.row == 1)
    planilha.save("resultado.xlsx")

    if falhas:
        print(f"ATENÇÃO: {falhas} resumo(s) não foram gerados.")


if __name__ == "__main__":
    main()
