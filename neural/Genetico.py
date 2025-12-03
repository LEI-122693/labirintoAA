import numpy as np
import random
import copy

class Genetico:
    def __init__(self, population_size, mutation_rate=0.05, elitism_count=2):
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.elitism_count = elitism_count

    def criar_nova_geracao(self, populacao_atual, fitness_scores):
        """
        Gera a próxima geração de redes neuronais com base no fitness.
        
        :param populacao_atual: Lista de instâncias de NeuralNet.
        :param fitness_scores: Lista de scores correspondentes (float).
        :return: Nova lista de NeuralNet.
        """
        # 1. Ordenar população pelo fitness (do maior para o menor)
        sorted_indices = np.argsort(fitness_scores)[::-1]
        populacao_ordenada = [populacao_atual[i] for i in sorted_indices]
        
        nova_populacao = []
        
        # 2. Elitismo: Manter os melhores inalterados
        for i in range(self.elitism_count):
            # Copia profunda para não alterar a referência original
            nova_populacao.append(copy.deepcopy(populacao_ordenada[i]))
            
        # 3. Reprodução (Crossover e Mutação)
        while len(nova_populacao) < self.population_size:
            pai1 = self._selecao_torneio(populacao_atual, fitness_scores)
            pai2 = self._selecao_torneio(populacao_atual, fitness_scores)
            
            filho = self._crossover(pai1, pai2)
            self._mutacao(filho)
            
            nova_populacao.append(filho)
            
        return nova_populacao

    def _selecao_torneio(self, populacao, fitness_scores, k=3):
        """Seleciona o melhor indivíduo de um grupo aleatório de k indivíduos."""
        indices = np.random.choice(len(populacao), k)
        best_idx = indices[np.argmax([fitness_scores[i] for i in indices])]
        return populacao[best_idx]

    def _crossover(self, pai1, pai2):
        """Cria um filho misturando os pesos dos pais."""
        w1 = pai1.get_weights()
        w2 = pai2.get_weights()
        
        # Ponto de corte aleatório
        ponto_corte = random.randint(0, len(w1) - 1)
        
        # Mistura o DNA
        novo_dna = np.concatenate((w1[:ponto_corte], w2[ponto_corte:]))
        
        # Cria a nova rede com estrutura idêntica ao pai
        filho = copy.deepcopy(pai1)
        filho.set_weights(novo_dna)
        return filho

    def _mutacao(self, rede):
        """Aplica pequenas alterações aleatórias aos pesos."""
        weights = rede.get_weights()
        for i in range(len(weights)):
            if random.random() < self.mutation_rate:
                # Adiciona ruído aleatório
                weights[i] += np.random.randn() * 0.5
        rede.set_weights(weights)