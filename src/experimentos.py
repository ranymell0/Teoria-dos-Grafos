# src/experimentos.py

import subprocess
import random
import re
import os
import math

# Em src/experimentos.py
GRAFOS_PARA_TESTAR = [
    "../grafos/toy.txt",
    "../grafos/facebook_combined.txt",
    "../grafos/rg300_768.txt",
    "../grafos/rg300_4730.txt",
    "../grafos/rome99c.txt",  # Garanta que este caminho também comece com ../
    "../grafos/USA-road-dt.DC.txt",
]


def obter_numero_de_vertices(caminho_arquivo):
    """Lê o arquivo do grafo para extrair o número de vértices."""
    try:
        with open(caminho_arquivo, 'r') as f:
            for linha in f:
                if linha.startswith('p sp') or (linha[0].isdigit() and ' ' in linha):
                    partes = linha.split()
                    if partes[0] == 'p':
                        return int(partes[2])
                    else:
                        return int(partes[0])
            return None  # Não encontrou a linha de definição
    except FileNotFoundError:
        return None


def analisar_saida(texto_saida):
    """Analisa o texto de saída do main.py e extrai as métricas."""
    resultados = {}
    algoritmos = ["Dijkstra", "Bellman-Ford", "Floyd-Warshall"]

    for i, alg in enumerate(algoritmos):
        # Isola a seção de texto para cada algoritmo
        inicio = texto_saida.find(f"Algoritmo de {alg}:")
        fim = texto_saida.find(
            "Algoritmo de", inicio + 1) if i < len(algoritmos) - 1 else len(texto_saida)
        secao = texto_saida[inicio:fim]

        # Expressões regulares para encontrar os valores
        custo_match = re.search(r"Custo: (\d+\.?\d*)", secao)
        tempo_match = re.search(r"Tempo execução: (\d+\.?\d*) s", secao)
        memoria_match = re.search(r"Memória utilizada: (\d+\.?\d*) MB", secao)

        # Extrai os valores ou define como 'inf' se não encontrar
        custo = float(custo_match.group(1)) if custo_match else math.inf
        tempo = float(tempo_match.group(1)) if tempo_match else math.inf
        memoria = float(memoria_match.group(1)) if memoria_match else math.inf

        resultados[alg] = {'custo': custo, 'tempo': tempo, 'memoria': memoria}

    return resultados


def main():
    """Função principal que executa os experimentos."""

    # Cabeçalho da tabela de resultados
    print(f"{'Grafo':<25} | {'Algoritmo':<15} | {'T.médio (s)':<12} | {'M.média (MB)':<12} | {'Custo médio':<12}")
    print("-" * 85)

    for caminho_grafo in GRAFOS_PARA_TESTAR:
        nome_base_grafo = os.path.basename(caminho_grafo)

        num_vertices = obter_numero_de_vertices(caminho_grafo)
        if num_vertices is None:
            print(
                f"Não foi possível obter o número de vértices para {nome_base_grafo}. Pulando.")
            continue

        # Dicionário para armazenar os resultados das 10 execuções
        resultados_corridas = {
            "Dijkstra": {'custos': [], 'tempos': [], 'memorias': []},
            "Bellman-Ford": {'custos': [], 'tempos': [], 'memorias': []},
            "Floyd-Warshall": {'custos': [], 'tempos': [], 'memorias': []},
        }

        print(f"Processando grafo: {nome_base_grafo}...")

        for i in range(10):  # Executa 10 vezes para cada grafo [cite: 257]
            # Sorteia origem e destino válidos (formato 1-indexado)
            origem = random.randint(1, num_vertices)
            destino = random.randint(1, num_vertices)

            # Garante que origem e destino sejam diferentes
            while origem == destino:
                destino = random.randint(1, num_vertices)

            comando = ["python", "main.py",
                       caminho_grafo, str(origem), str(destino)]

            try:
                # Executa o main.py como um subprocesso com timeout de 600 segundos
                resultado_processo = subprocess.run(
                    comando,
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=600
                )

                # Analisa a saída se o processo concluiu com sucesso
                metricas = analisar_saida(resultado_processo.stdout)

                for alg in resultados_corridas:
                    resultados_corridas[alg]['custos'].append(
                        metricas[alg]['custo'])
                    resultados_corridas[alg]['tempos'].append(
                        metricas[alg]['tempo'])
                    resultados_corridas[alg]['memorias'].append(
                        metricas[alg]['memoria'])

            except subprocess.TimeoutExpired:
                print(
                    f"  Corrida {i+1}: TEMPO LIMITE EXCEDIDO para {nome_base_grafo} com origem {origem} e destino {destino}.")
                # Marca tempo limite para todos os algoritmos nesta corrida
                for alg in resultados_corridas:
                    resultados_corridas[alg]['tempos'].append("TEMPO LIMITE")
                continue  # Pula para a próxima corrida
            except subprocess.CalledProcessError as e:
                print(
                    f"  Corrida {i+1}: Erro ao executar main.py para {nome_base_grafo}.")
                print(e.stderr)
                continue

        # Calcula e exibe as médias após as 10 corridas
        for alg, dados in resultados_corridas.items():
            # Filtra "TEMPO LIMITE" e 'inf' antes de calcular a média
            tempos_validos = [t for t in dados['tempos']
                              if isinstance(t, float) and t != math.inf]
            memorias_validas = [m for m in dados['memorias']
                                if isinstance(m, float) and m != math.inf]
            custos_validos = [c for c in dados['custos']
                              if isinstance(c, float) and c != math.inf]

            tempo_medio = f"{sum(tempos_validos) / len(tempos_validos):.4f}" if tempos_validos else "N/A"
            memoria_media = f"{sum(memorias_validas) / len(memorias_validas):.6f}" if memorias_validas else "N/A"
            custo_medio = f"{sum(custos_validos) / len(custos_validos):.2f}" if custos_validos else "N/A"

            # Conta ocorrências de TEMPO LIMITE
            if "TEMPO LIMITE" in dados['tempos']:
                tempo_medio = "TEMPO LIMITE"

            print(
                f"{nome_base_grafo:<25} | {alg:<15} | {tempo_medio:<12} | {memoria_media:<12} | {custo_medio:<12}")

        print("-" * 85)


# Ponto de entrada do script
if __name__ == "__main__":
    main()
