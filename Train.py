import json
import numpy as np
import os
import sys
import shutil 

# Imports do Projeto
from neural.Genetico import Genetico
from neural.NeuralNet import NeuralNet
from agent.AgenteEvolutivo import AgenteEvolutivo
from ambiente.AmbienteLab import AmbienteLab
from sensor.Sensor import Sensor 

def calcular_fitness(agente, sensor, colisoes):
    """
    Calcula o fitness com penalizações para colisões e uma curva de distância mais suave.
    
    :param agente: O agente evolutivo.
    :param sensor: O sensor para calcular distâncias.
    :param colisoes: Número de vezes que o agente tentou bater numa parede.
    """
    fitness = 0
    lab_rows, lab_cols = len(agente._labirinto), len(agente._labirinto[0])
    max_dist = lab_rows + lab_cols
    
    # 1. Recompensa por Explorar (Exploração é a prioridade #1 em labirintos com armadilhas)
    # Valor alto para garantir que ele prefere visitar uma casa nova longe do que ficar perto parado.
    fitness += len(agente.posicoes_visitadas) * 200 
    
    # 2. Recompensa por Distância (LINEAR)
    # MUDANÇA IMPORTANTE: Removemos o quadrado (**2). 
    # Agora, afastar-se 1 passo do objetivo custa menos pontos, encorajando desvios necessários.
    distancia_final = sensor.calcular_prioridade(agente._pos_atual, 0)
    fitness += (max_dist - distancia_final) * 10
    
    # 3. Penalidade por Colisões (NOVO)
    # Se o agente tenta bater na parede, penalizamos fortemente.
    # Isto ensina a rede a interpretar os inputs "100" (parede) do sensor.
    fitness -= colisoes * 50

    # 4. Penalidade por Estagnação e Eficiência
    fitness -= agente.passos_dados * 2
    
    if agente.passos_dados > 0:
        razao_visitas = len(agente.posicoes_visitadas) / agente.passos_dados
        if razao_visitas < 0.3: # Se estiver a andar muito em círculos
             fitness -= 500
        
    # 5. Recompensa Final
    if agente.chegou_ao_fim:
        fitness += 20000 
        
    return max(fitness, 1)

def encontrar_start_end(labirinto):
    start = (0,0)
    end = (0,0)
    lab_rows, lab_cols = len(labirinto), len(labirinto[0])
    for r in range(lab_rows):
        for c in range(lab_cols):
            if labirinto[r][c] == 'S': start = (r,c)
            elif labirinto[r][c] == 'E': end = (r,c)
    return start, end, (lab_rows, lab_cols)

def treinar(num_geracoes=300, tam_populacao=100, max_passos=200):
    # Carregar configurações
    with open("parametros.json", 'r') as f:
        params = json.load(f)
    labirinto = params['labirinto']
    start_pos, end_pos, lab_size = encontrar_start_end(labirinto)

    # Configuração Genética
    genetico = Genetico(tam_populacao, mutation_rate=0.08) 
    
    # Inicializar População
    populacao = [NeuralNet(AgenteEvolutivo.INPUT_SIZE, AgenteEvolutivo.HIDDEN_SIZE, AgenteEvolutivo.OUTPUT_SIZE) 
                 for _ in range(tam_populacao)]
    
    # Seeding (Lógica para carregar treino anterior)
    melhor_rede_anterior = None
    if os.path.exists("melhor_cerebro.json"):
        try:
            melhor_rede_anterior = NeuralNet.load_from_file("melhor_cerebro.json")
            # Verificar compatibilidade
            if (melhor_rede_anterior.hidden_size != AgenteEvolutivo.HIDDEN_SIZE):
                 print("⚠️ Arquitetura incompatível. Reiniciando treino.")
                 os.remove("melhor_cerebro.json") 
            else:
                 # Injeta o melhor cérebro em 20% da população para garantir propagação
                 for i in range(int(tam_populacao * 0.2)):
                    populacao[i] = melhor_rede_anterior 
                 print("🧠 Cérebro anterior carregado e injetado na população.")
        except:
            if os.path.exists("melhor_cerebro.json"): os.remove("melhor_cerebro.json")

    melhor_fitness_global = -1
    melhor_rede_global = None

    print(f"--- Treino V7: Fitness Linear & Penalização de Colisões ---")

    for geracao in range(num_geracoes):
        fitnesses = []
        
        for i, cerebro in enumerate(populacao):
            agente = AgenteEvolutivo(start_pos, lab_size=lab_size, rede_neuronal=cerebro)
            sensor = Sensor(end_pos) 
            agente.instala(sensor)
            ambiente = AmbienteLab(labirinto, agente, Sensor) 
            
            passos = 0
            colisoes = 0 # Contador de movimentos inválidos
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
                    # Capturamos se o movimento foi válido
                    movimento_valido = ambiente.agir(acao, agente)
                    if not movimento_valido:
                        colisoes += 1 # O agente tentou bater numa parede
                
                passos += 1
                
                if agente._pos_atual == end_pos:
                    agente.chegou_ao_fim = True
                    terminou = True

            # Passamos as colisões para o cálculo do fitness
            fit = calcular_fitness(agente, sensor, colisoes)
            fitnesses.append(fit)
            
            if fit > melhor_fitness_global:
                melhor_fitness_global = fit
                melhor_rede_global = cerebro
                print(f"🌟 Recorde Gen {geracao+1}: Fit={fit:.1f} | Passos={agente.passos_dados} | Colisões={colisoes} | Fim={agente.chegou_ao_fim}")

        # Estatísticas
        if (geracao + 1) % 10 == 0:
            avg_fit = np.mean(fitnesses)
            print(f"Gen {geracao+1}: Média Fitness = {avg_fit:.1f}")
        
        populacao = genetico.criar_nova_geracao(populacao, fitnesses)

    if melhor_rede_global:
        melhor_rede_global.save_to_file("melhor_cerebro.json")
        print("\n🏆 Treino Concluído.")

if __name__ == "__main__":
    project_root = os.path.dirname(os.path.abspath(__file__))
    if project_root not in sys.path: sys.path.append(project_root)
    treinar(num_geracoes=300, tam_populacao=100, max_passos=200)