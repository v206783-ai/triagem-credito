# Triagem de crédito

Exercício em Python que separa casos de crédito para revisão humana e resume cada exceção com o Gemini. **Todos os dados são fictícios.**

## Como funciona

Um caso vai para revisão humana quando:

- a renda é zero ou negativa;
- dívidas e parcela, somadas, passam de 30% da renda;
- há 2 ou mais atrasos.

Os limites são exemplos escolhidos para o exercício.

As regras definem a situação. O Gemini só resume os casos com exceção, e o prompt pede que ele não recomende aprovar nem reprovar.

## Como rodar no Google Colab

É preciso ter uma chave da API do Gemini, criada no Google AI Studio.

    import os
    from getpass import getpass
    os.environ["GEMINI_API_KEY"] = getpass("Cole sua chave: ")

    !pip install -q -U google-genai
    !git clone https://github.com/v206783-ai/triagem-credito
    !python triagem-credito/triagem_credito_ia.py

## Saída

O arquivo `resultado.csv`, separado por ponto e vírgula, com cliente, situação, motivos e resumo.
