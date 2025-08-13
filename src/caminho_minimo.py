import math

inf = math.inf

def dijkstra(grafo, s):
    # Linhas 1-3: Inicialização
    dist = [inf] * grafo.numVertices # [cite: 179]
    prev = [None] * grafo.numVertices # [cite: 180]

    # Linhas 4-5
    dist[s] = 0 # [cite: 181]
    prev[s] = s # [cite: 182]

    # Linhas 6-7
    O = list(range(grafo.numVertices)) # Conjunto de vértices não visitados [cite: 183]
    C = [] # Conjunto de vértices visitados [cite: 184]

    # Linha 8: Laço principal
    while len(C) != grafo.numVertices: # [cite: 185]
        # Linha 9: Encontrar o vértice u em O com a menor distância
        u = -1
        min_dist = inf
        for v in O:
            if dist[v] < min_dist:
                min_dist = dist[v]
                u = v

        if u == -1: # Grafo desconexo
            break

        # Linhas 10-11
        C.append(u) # [cite: 194]
        O.remove(u) # [cite: 195]

        # Linha 12: Relaxamento
        for (v_vizinho, peso) in grafo.vizinhos(u): # [cite: 196]
            if v_vizinho not in C:
                # Linha 13
                if dist[v_vizinho] > dist[u] + peso: # [cite: 197]
                    # Linhas 14-15
                    dist[v_vizinho] = dist[u] + peso # [cite: 198]
                    prev[v_vizinho] = u # [cite: 199]

    return dist, prev

def bellman_ford(grafo, s):
    # Linhas 1-5: Inicialização
    dist = [inf] * grafo.numVertices # [cite: 202]
    prev = [None] * grafo.numVertices # [cite: 202]
    dist[s] = 0 # [cite: 202]
    prev[s] = s # [cite: 202]

    # Linha 6: Laço principal
    for k in range(grafo.numVertices - 1): # [cite: 202]
        atualizou = False # Linha 7 [cite: 202]
        # Linhas 8-9: Laço sobre todas as arestas
        for u in range(grafo.numVertices):
            for (v, peso) in grafo.vizinhos(u):
                # Linha 10: Relaxamento
                if dist[v] > dist[u] + peso: # [cite: 202]
                    # Linhas 11-13
                    dist[v] = dist[u] + peso # [cite: 202]
                    prev[v] = u # [cite: 202]
                    atualizou = True # [cite: 202]

        # Linhas 14-15: Otimização
        if not atualizou: # [cite: 202]
            break # [cite: 202]

    # Opcional, mas recomendado: Verificação de ciclo negativo
    # for u in range(grafo.numVertices):
    #    for (v, peso) in grafo.vizinhos(u):
    #        if dist[v] > dist[u] + peso:
    #            return None, None # Indica ciclo negativo

    return dist, prev

def floyd_warshall(grafo):
    """
    Implementação do algoritmo de Floyd-Warshall seguindo rigorosamente
    o pseudocódigo fornecido no trabalho prático.
    """
    n = grafo.numVertices
    
    # Inicializa as matrizes de distância e predecessores
    # A inicialização com valores padrão será sobrescrita pelo laço a seguir,
    # que segue o pseudocódigo.
    dist = [[inf] * n for _ in range(n)]
    prev = [[None] * n for _ in range(n)]

    # Início da Inicialização (Linhas 1 a 11 do pseudocódigo)
    # [cite: 46]
    for i in range(n): # Linha 1
        for j in range(n): # Linha 2
            
            # Linha 3: se i == j então
            if i == j: # [cite: 48]
                dist[i][j] = 0 # [cite: 49]
                prev[i][j] = i # [cite: 50]
            
            # Linha 6: senão se (i,j) ∈ A então
            elif grafo.possuiAresta(i, j): # [cite: 51]
                # Detalhe de implementação: precisamos encontrar o peso da aresta (i,j)
                # A função vizinhos() retorna uma lista de tuplas (vizinho, peso)
                peso_aresta = 0
                for vizinho, peso in grafo.vizinhos(i):
                    if vizinho == j:
                        peso_aresta = peso
                        break
                dist[i][j] = peso_aresta # [cite: 65]
                prev[i][j] = i # [cite: 66]

            # Linha 9: senão
            else: # [cite: 60]
                dist[i][j] = inf # [cite: 62]
                prev[i][j] = None # [cite: 64]

    # Laço Principal (Linhas 12 a 17 do pseudocódigo)
    # Esta parte já estava correta, mas a incluo para clareza.
    # [cite: 67]
    for k in range(n): # Linha 12
        for i in range(n): # Linha 13
            for j in range(n): # Linha 14
                
                # Linha 15
                if dist[i][j] > dist[i][k] + dist[k][j]: # [cite: 75]
                    # Linha 16
                    dist[i][j] = dist[i][k] + dist[k][j] # [cite: 75]
                    # Linha 17
                    prev[i][j] = prev[k][j] # [cite: 75]

    return dist, prev