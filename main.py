# Triagem de crédito com dados FICTÍCIOS (etapa 2: regras + resumo com LLM)
import csv

from google import genai

MODELO = "gemini-3.5-flash-lite"  # confira no AI Studio os modelos gratuitos
client = genai.Client()  # lê a variável de ambiente GEMINI_API_KEY

clientes = [
    {"nome": "Cliente A", "renda": 5000, "dividas": 500, "parcela": 400, "atrasos": 0},
    {"nome": "Cliente B", "renda": 3000, "dividas": 900, "parcela": 500, "atrasos": 0},
    {"nome": "Cliente C", "renda": 8000, "dividas": 1000, "parcela": 800, "atrasos": 3},
    {"nome": "Cliente D", "renda": 0,    "dividas": 200, "parcela": 300, "atrasos": 0},
]

# Limites de exemplo, escolhidos para o exercício
LIMITE_COMPROMETIMENTO = 0.30
LIMITE_ATRASOS = 2


def analisar(cliente):
    """Devolve a lista de motivos para revisão humana."""
    motivos = []
    if cliente["renda"] <= 0:
        motivos.append("renda ausente ou inválida")
    else:
        comprometimento = (cliente["dividas"] + cliente["parcela"]) / cliente["renda"]
        if comprometimento > LIMITE_COMPROMETIMENTO:
            motivos.append(f"comprometimento de {comprometimento:.0%} da renda")
    if cliente["atrasos"] >= LIMITE_ATRASOS:
        motivos.append(f"{cliente['atrasos']} atrasos")
    return motivos


def resumir(cliente, motivos):
    """Pede ao LLM um resumo. Ele não aprova nem reprova."""
    dados = {k: v for k, v in cliente.items() if k != "nome"}
    prompt = (
        "Resuma em até 2 frases o risco deste caso fictício de crédito. "
        "Use somente os dados informados e não recomende aprovar ou reprovar. "
        f"Dados (em reais): {dados}. Exceções apontadas pelas regras: {motivos}."
    )
    try:
        resposta = client.models.generate_content(model=MODELO, contents=prompt)
        return resposta.text.strip()
    except Exception as erro:
        return f"ERRO ao gerar resumo: {erro}"


with open("resultado.csv", "w", newline="", encoding="utf-8-sig") as arquivo:
    escritor = csv.writer(arquivo, delimiter=";")
    escritor.writerow(["cliente", "situacao", "motivos", "resumo"])
    for c in clientes:
        motivos = analisar(c)
        if motivos:
            situacao, resumo = "REVISÃO HUMANA", resumir(c, motivos)
        else:
            situacao, resumo = "sem exceções", ""
        escritor.writerow([c["nome"], situacao, "; ".join(motivos), resumo])
        print(c["nome"], "-", situacao, resumo)
