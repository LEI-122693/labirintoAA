import json
import numpy as np
import os
import sys

# Imports do Projeto
from neural.Genetico import Genetico
from neural.NeuralNet import NeuralNet
from agent.AgenteEvolutivo import AgenteEvolutivo
from ambiente.AmbienteLab import AmbienteLab
from sensor.Sensor import Sensor

def calcular_fitness(agente, sensor):
    """
    Calcula quão bem o agente se saiu, com ênfase na exploração e eficiência.
    Esta função foi refinada para lidar com labirintos complexos e armadilhas.
    """
    fitness = 0
    max_dist = len(agente._labirinto) + len(agente._labirinto[0]) # Distância máxima possível
    
    # 1. Recompensa por Explorar (Incentiva a sair do ponto de partida)
    # 100 pontos por cada posição única visitada. Mais agressivo.
    fitness += len(agente.posicoes_visitadas) * 100 
    
    # 2. Recompensa base: Distância ao objetivo
    distancia_final = sensor.calcular_prioridade(agente._pos_atual, 0)
    
    # Recompensa inversamente proporcional à distância (mais perto = mais fitness)
    # Usamos o quadrado da diferença para dar mais peso às pequenas melhorias
    fitness += (max_dist - distancia_final)**2 * 5
    
    # 3. Penalidade por Andar em Círculos (Estagnação)
    # A razão passos/visitas deve ser próxima de 1 (ideal)
    if agente.passos_dados > 0:
        razao_visitas = len(agente.posicoes_visitadas) / agente.passos_dados
        
        # Se a razão for muito baixa (muitos passos, poucas visitas), penaliza fortemente.
        if razao_visitas < 0.37:
             # Penalidade muito alta por estagnação (pode estar preso)
             fitness -= 1000 
        
        # Penalidade por passo: muito menos severa que antes, mas ainda incentiva eficiência
        fitness -= agente.passos_dados * 1.5
        
    # 4. Recompensa Enorme por Completar (Objetivo principal)
    if agente.chegou_ao_fim:
        # Recompensa massiva para selar o sucesso
        fitness += 50000 
        
    return max(fitness, 1) # Fitness nunca deve ser 0 ou negativo, para permitir seleção

def encontrar_start_end(labirinto):
    start = (0,0)
    end = (0,0)
    lab_rows, lab_cols = len(labirinto), len(labirinto[0])
    for r in range(lab_rows):
        for c in range(lab_cols):
            if labirinto[r][c] == 'S': start = (r,c)
            elif labirinto[r][c] == 'E': end = (r,c)
    return start, end, (lab_rows, lab_cols)

def treinar(num_geracoes=200, tam_populacao=50, max_passos=150):
    # 1. Carregar configurações
    with open("parametros.json", 'r') as f:
        params = json.load(f)
    labirinto = params['labirinto']
    start_pos, end_pos, lab_size = encontrar_start_end(labirinto)

    # 2. Inicializar População e Algoritmo Genético
    # Aumentar ligeiramente a taxa de mutação para evitar ótimo local
    genetico = Genetico(tam_populacao, mutation_rate=0.1) 
    
    # Cria novas redes com a nova arquitetura (6 inputs, 8 ocultos, 4 outputs)
    populacao = [NeuralNet(AgenteEvolutivo.INPUT_SIZE, AgenteEvolutivo.HIDDEN_SIZE, AgenteEvolutivo.OUTPUT_SIZE) 
                 for _ in range(tam_populacao)]
    
    melhor_fitness_global = -1
    melhor_rede_global = None

    print(f"--- Iniciando Treino de {num_geracoes} gerações (Pop: {tam_populacao}) ---")
    print(f"Arquitetura da Rede: {AgenteEvolutivo.INPUT_SIZE} -> {AgenteEvolutivo.HIDDEN_SIZE} -> {AgenteEvolutivo.OUTPUT_SIZE}")

    for geracao in range(num_geracoes):
        fitnesses = []
        
        # Avaliar cada indivíduo da população
        for i, cerebro in enumerate(populacao):
            # Cria agente com este cérebro e passa o tamanho do labirinto
            agente = AgenteEvolutivo(start_pos, lab_size=lab_size, rede_neuronal=cerebro)
            sensor = Sensor(end_pos)
            agente.instala(sensor)
            
            ambiente = AmbienteLab(labirinto, agente, Sensor)
            
            # Loop de Simulação
            passos = 0
            terminou = False
            while passos < max_passos and not terminou:
                obs = ambiente.observacaoPara(agente)
                agente.observacao(obs)
                
                acao = agente.age()
                
                if acao == "FIM":
                    terminou = True
                elif acao is None:
                    terminou = True 
                else:
                    ambiente.agir(acao, agente)
                
                passos += 1
                
                if agente._pos_atual == end_pos:
                    agente.chegou_ao_fim = True
                    terminou = True

            # Calcular Fitness deste agente
            fit = calcular_fitness(agente, sensor)
            fitnesses.append(fit)
            
            if fit > melhor_fitness_global:
                melhor_fitness_global = fit
                melhor_rede_global = cerebro
                print(f"🌟 Novo Recorde! Gen {geracao+1} | Fitness: {fit:.2f} | Passos: {agente.passos_dados} | Chegou: {agente.chegou_ao_fim}")

        # Estatísticas da Geração
        avg_fit = np.mean(fitnesses)
        max_fit = np.max(fitnesses)
        print(f"Gen {geracao+1}: Melhor Fit = {max_fit:.2f} | Média = {avg_fit:.2f}")
        
        # Evolução
        populacao = genetico.criar_nova_geracao(populacao, fitnesses)

    # Guardar a melhor rede
    if melhor_rede_global:
        melhor_rede_global.save_to_file("melhor_cerebro.json")
        print("\n🏆 Treino Concluído. Melhor cérebro guardado em 'melhor_cerebro.json'.")

if __name__ == "__main__":
    # Garante imports
    project_root = os.path.dirname(os.path.abspath(__file__))
    if project_root not in sys.path: sys.path.append(project_root)
    
    # Usar 200 gerações, 50 populações e 150 passos para o labirinto 9x9
    treinar(num_geracoes=200, tam_populacao=50, max_passos=150)