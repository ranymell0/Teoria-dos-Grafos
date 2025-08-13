# -*- coding: utf-8 -*-

"""
Arquivo principal para o Primeiro Trabalho Prático de Algoritmos e Estruturas de Dados III.

Este script é responsável por:
1. Ler os argumentos da linha de comando (arquivo do grafo, vértice de origem, vértice de destino).
2. Carregar o grafo a partir do arquivo em formato DIMACS.
3. Executar os algoritmos de Dijkstra, Bellman-Ford e Floyd-Warshall.
4. Medir e exibir o desempenho (caminho, custo, tempo, memória) de cada algoritmo.
"""

import sys
import time
import tracemalloc
import math

# Assumindo que os arquivos das classes estão na mesma pasta 'src'
from listaAdjacencias import ListaAdjacencias
from caminho_minimo import dijkstra, bellman_ford, floyd_warshall

inf = math.inf

# --- Funções Auxiliares ---

def ler_grafo_dimacs(nome_arquivo):
    """
    Lê um grafo no formato DIMACS a partir de um arquivo.
    O formato esperado é:
    - Primeira linha: <NumVertices> <NumArestas>
    - Linhas seguintes: <Origem> <Destino> <Peso>
    
    """
    try:
        with open(nome_arquivo, 'r') as f:
            # A primeira linha pode opcionalmente ser um comentário 'c'.
            # E a linha 'p' define o problema. Vamos procurar a linha 'p'.
            # Em muitos arquivos DIMACS, a primeira linha de fato é "p <tipo> <vertices> <arestas>"
            # Por simplicidade, vamos seguir o formato mais simples definido nos slides.
            
            primeira_linha = f.readline().split()
            # Tratamento para formatos DIMACS que contêm 'p sp'
            if primeira_linha[0] == 'p':
                 num_vertices, _ = int(primeira_linha[2]), int(primeira_linha[3])
            else:
                 num_vertices, _ = int(primeira_linha[0]), int(primeira_linha[~
                                                                              1])

            grafo = ListaAdjacencias(num_vertices)

            for linha in f:
                # Ignora linhas de comentário ou vazias
                if linha.startswith('c') or not linha.strip():
                    continue
                
                partes = linha.split()
                # A linha de aresta começa com 'a' em alguns formatos
                if partes[0] == 'a':
                    origem, destino, peso = int(partes[1]), int(partes[2]), int(partes[3])
                else:
                    origem, destino, peso = int(partes[0]), int(partes[1]), int(partes[2])
                
                # Formato DIMACS é 1-indexado, nosso grafo é 0-indexado
                grafo.addAresta(origem - 1, destino - 1, peso)
        
        return grafo
    except FileNotFoundError:
        print(f"Erro: Arquivo '{nome_arquivo}' não encontrado.")
        sys.exit(1)
    except (ValueError, IndexError):
        print(f"Erro: Arquivo '{nome_arquivo}' não está no formato DIMACS esperado.")
        sys.exit(1)

def reconstruir_caminho(prev_vetor, origem, destino):
    """
    Reconstrói o caminho para Dijkstra e Bellman-Ford (que usam vetor de predecessores).
    """
    caminho = []
    atual = destino
    
    # Se não há caminho, o predecessor do destino não terá sido definido.
    if prev_vetor[atual] is None and atual != origem:
        return []
        
    while atual is not None:
        caminho.append(atual + 1) # +1 para exibir no formato 1-indexado, se desejar
        if atual == origem:
            break
        atual = prev_vetor[atual]
        # Se o caminho quebrar (grafo desconexo)
        if atual is not None and atual not in range(len(prev_vetor)):
             return []

    if caminho[-1] != (origem + 1):
        return [] # Caminho não alcançou a origem

    return caminho[::-1]

def reconstruir_caminho_floyd(prev_matriz, origem, destino):
    """
    Reconstrói o caminho para Floyd-Warshall (que usa matriz de predecessores).
    """
    # Se não há caminho do 'origem' para o 'destino'.
    if prev_matriz[origem][destino] is None:
        return []

    caminho = [destino + 1]
    atual = destino
    while atual != origem:
        # O predecessor de 'atual' no caminho que começa em 'origem'
        atual = prev_matriz[origem][atual]
        if atual is None:
             return [] # Caminho quebrado
        caminho.append(atual + 1)
    
    return caminho[::-1]

# --- Bloco de Execução Principal ---

if __name__ == "__main__":
    # Validação dos argumentos de linha de comando 
    if len(sys.argv) != 4:
        print("Uso correto: python main.py <arquivo_grafo> <vertice_origem> <vertice_destino>")
        sys.exit(1)

    nome_arquivo = sys.argv[1]
    # Converte para 0-indexado para uso interno
    origem = int(sys.argv[2]) - 1
    destino = int(sys.argv[3]) - 1

    print("Processando...") # [cite: 81]
    grafo = ler_grafo_dimacs(nome_arquivo)
    
    if not (0 <= origem < grafo.numVertices and 0 <= destino < grafo.numVertices):
        print("Erro: Vértice de origem ou destino fora do intervalo válido.")
        sys.exit(1)

    # --- Execução do Algoritmo de Dijkstra ---
    print("\nAlgoritmo de Dijkstra:") # [cite: 82]
    
    tracemalloc.start()
    tempo_inicio = time.time()

    dist_d, prev_d = dijkstra(grafo, origem)

    tempo_fim = time.time()
    _, memoria_pico_d = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    if dist_d[destino] == inf:
        print("Caminho mínimo: Não existe caminho da origem ao destino.")
        print("Custo: Infinito")
    else:
        caminho_d = reconstruir_caminho(prev_d, origem, destino)
        print(f"Caminho mínimo: {caminho_d}") # [cite: 82]
        print(f"Custo: {dist_d[destino]}") # [cite: 83]
    
    print(f"Tempo execução: {tempo_fim - tempo_inicio:.4f} s") # [cite: 84]
    print(f"Memória utilizada: {memoria_pico_d / 1024 / 1024:.6f} MB") # [cite: 85, 86]

    # --- Execução do Algoritmo de Bellman-Ford ---
    print("\nAlgoritmo de Bellman-Ford:") # [cite: 87]

    tracemalloc.start()
    tempo_inicio = time.time()
    
    dist_b, prev_b = bellman_ford(grafo, origem)

    tempo_fim = time.time()
    _, memoria_pico_b = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    if dist_b is None:
        print("Caminho mínimo: Ciclo negativo detectado.")
        print("Custo: Indefinido")
    elif dist_b[destino] == inf:
        print("Caminho mínimo: Não existe caminho da origem ao destino.")
        print("Custo: Infinito")
    else:
        caminho_b = reconstruir_caminho(prev_b, origem, destino)
        print(f"Caminho mínimo: {caminho_b}") # [cite: 87]
        print(f"Custo: {dist_b[destino]}")
    
    print(f"Tempo execução: {tempo_fim - tempo_inicio:.4f} s") # [cite: 88]
    print(f"Memória utilizada: {memoria_pico_b / 1024 / 1024:.6f} MB") # [cite: 89]

    # --- Execução do Algoritmo de Floyd-Warshall ---
    print("\nAlgoritmo de Floyd-Warshall:") # [cite: 90]

    tracemalloc.start()
    tempo_inicio = time.time()

    dist_f, prev_f = floyd_warshall(grafo)
    
    tempo_fim = time.time()
    _, memoria_pico_f = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    if dist_f[origem][destino] == inf:
        print("Caminho mínimo: Não existe caminho da origem ao destino.")
        print("Custo: Infinito")
    else:
        caminho_f = reconstruir_caminho_floyd(prev_f, origem, destino)
        print(f"Caminho mínimo: {caminho_f}") # [cite: 90]
        print(f"Custo: {dist_f[origem][destino]}") # [cite: 90]

    print(f"Tempo execução: {tempo_fim - tempo_inicio:.4f} s") # [cite: 91]
    print(f"Memória utilizada: {memoria_pico_f / 1024 / 1024:.6f} MB") # [cite: 92]