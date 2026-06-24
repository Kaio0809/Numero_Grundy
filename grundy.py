import networkx as nx
from itertools import combinations

def calcular_numero_grundy(V, E):
    # --- ETAPA 1: Construir o Grafo Complementar G_barra e Orientar ---
    G = nx.Graph()
    G.add_nodes_from(V)
    G.add_edges_from(E)
    
    G_barra = nx.complement(G)
    deg_barra = dict(G_barra.degree())
    
    # Orientação acíclica por grau decrescente
    G_dir = nx.DiGraph()
    G_dir.add_nodes_from(V)
    for u, v in G_barra.edges():
        if deg_barra[u] > deg_barra[v]:
            G_dir.add_edge(u, v)
        elif deg_barra[v] > deg_barra[u]:
            G_dir.add_edge(v, u)
        else: # Empate: menor índice aponta para o maior
            if u < v:
                G_dir.add_edge(u, v)
            else:
                G_dir.add_edge(v, u)
                
    # --- ETAPA 2: Construir o Grafo Auxiliar G_chapeu ---
    # Mapear arcos para rótulos/vértices do grafo auxiliar
    arcos = list(G_dir.edges())
    G_chapeu = nx.Graph()
    G_chapeu.add_nodes_from(range(len(arcos))) # Vértices indexados de 0 a m-1
    
    # Adicionar todas as arestas do Grafo Linha original
    for i, e1 in enumerate(arcos):
        for j, e2 in enumerate(arcos):
            if i < j:
                # Compartilham algum vértice
                if len(set(e1) & set(e2)) > 0:
                    G_chapeu.add_edge(i, j)
                    
    # Identificar e remover Pares Simpliciais
    pares_simpliciais = []
    for i, (u1, v1) in enumerate(arcos):
        for j, (u2, v2) in enumerate(arcos):
            if i < j and u1 == u2: # Mesma cauda
                # Verifica se existe arco entre as cabeças v1 e v2 (em qualquer direção)
                if G_dir.has_edge(v1, v2) or G_dir.has_edge(v2, v1):
                    pares_simpliciais.append((i, j))
                    
    for i, j in pares_simpliciais:
        if G_chapeu.has_edge(i, j):
            G_chapeu.remove_edge(i, j)
            
    # --- ETAPA 3: Enumerar Conjuntos Independentes Maximais (CIM) ---
    # Como queremos CIMs, calculamos as cliques maximais do grafo complemento de G_chapeu
    CIMs = list(nx.find_cliques(nx.complement(G_chapeu)))
    
    max_cores_grundy = 0
    
    print(f"Total de CIMs encontrados: {len(CIMs)}")
    
    # --- ETAPAS 4 e 5: Decodificar e Testar Grundy ---
    for idx, cim in enumerate(CIMs):
        # 4. Decodificação em classes de cores usando Disjoint Set / Componentes Conexas
        Classes = nx.Graph()
        Classes.add_nodes_from(V)
        for arco_idx in cim:
            u, v = arcos[arco_idx]
            Classes.add_edge(u, v)
            
        classes_cor = [list(c) for c in nx.connected_components(Classes)]
        num_cores = len(classes_cor)
        
        # 5. Construir Grafo de Precedência para testar se é coloração Gulosa (Grundy)
        H = nx.DiGraph()
        H.add_nodes_from(range(num_cores))
        
        for i in range(num_cores):
            for j in range(num_cores):
                if i != j:
                    # Verifica se existe algum vértice em C_i que NÃO possui vizinhos em C_j
                    # Se sim, C_i deve vir antes de C_j (restrição C_i -> C_j)
                    for v in classes_cor[i]:
                        vizinhos_em_G = set(G.neighbors(v))
                        vizinhos_na_classe_j = vizinhos_em_G.intersection(set(classes_cor[j]))
                        if not vizinhos_na_classe_j: # Não tem vizinhos na classe j
                            H.add_edge(i, j)
                            break
                            
        # Se o grafo de precedência for Acíclico (DAG), é uma coloração de Grundy válida
        if nx.is_directed_acyclic_graph(H):
            print(f"CIM {idx+1}: Válido para Grundy! Classes: {classes_cor} -> {num_cores} cores")
            if num_cores > max_cores_grundy:
                max_cores_grundy = num_cores
        else:
            print(f"CIM {idx+1}: Inválido (Contém Ciclo de Conflito). Classes: {classes_cor}")
            
    return max_cores_grundy

# --- TESTE COM O GRAFO DO EXEMPLO DO PDF ---
# Grafo bipartido com 6 vértices
V_exemplo = [0, 1, 2, 3, 4, 5]
E_exemplo = [(0,4), (0,5), (1,4), (1,5), (2,4), (3,5)]

grundy = calcular_numero_grundy(V_exemplo, E_exemplo)
print(f"\n🚀 O Número de Grundy do grafo é: {grundy}")