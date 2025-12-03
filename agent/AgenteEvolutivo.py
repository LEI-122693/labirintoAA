import numpy as np
from agent.Agent import Agent
from neural.NeuralNet import NeuralNet

class AgenteEvolutivo(Agent):
    """
    Agente que usa uma Rede Neuronal para decidir movimentos.
    A rede recebe inputs do SensorDeProximidade nas 4 direções, mais 
    as coordenadas normalizadas (X, Y) do agente.
    """

    # Aumentamos o input_size de 4 para 6 (4 sensores + 2 coordenadas)
    INPUT_SIZE = 6 
    HIDDEN_SIZE = 12 
    OUTPUT_SIZE = 4
    
    def __init__(self, pos_inicial, lab_size=(9, 9), rede_neuronal=None):
        self.sensor = None
        self._labirinto = None
        self._pos_atual = pos_inicial
        # lab_size é o tamanho inicial (usado para normalização)
        self.lab_rows, self.lab_cols = lab_size 
        
        # Configuração da Rede
        if rede_neuronal:
            self.brain = rede_neuronal
        else:
            self.brain = NeuralNet(
                input_size=self.INPUT_SIZE, 
                hidden_size=self.HIDDEN_SIZE, 
                output_size=self.OUTPUT_SIZE
            )
            
        self._movimentos_mapa = [(-1, 0), (1, 0), (0, -1), (0, 1)] # Cima, Baixo, Esq, Dir
        
        # Métricas para avaliação de fitness
        self.passos_dados = 0
        self.posicoes_visitadas = set()
        self.posicoes_visitadas.add(pos_inicial)
        self.chegou_ao_fim = False
        self.bateu_na_parede = False

    @staticmethod
    def cria(nome_do_ficheiro_parametros: str):
        # A criação via ficheiro agora é mais complexa e depende do contexto
        return AgenteEvolutivo((0,0))

    def instala(self, sensor):
        self.sensor = sensor

    def observacao(self, obs):
        self._labirinto = obs.get('labirinto')
        nova_pos = obs.get('pos_atual', self._pos_atual)
        
        # Obter o tamanho do labirinto se ainda não tiver sido definido
        if self._labirinto:
             self.lab_rows = len(self._labirinto)
             self.lab_cols = len(self._labirinto[0])

        if nova_pos != self._pos_atual:
            self._pos_atual = nova_pos
            if nova_pos not in self.posicoes_visitadas:
                self.posicoes_visitadas.add(nova_pos)
            self.passos_dados += 1

    def age(self):
        if not self.sensor or not self._labirinto:
            return None
            
        # 1. Verifica se chegou ao fim
        if self._pos_atual == self.sensor._pos_final:
            self.chegou_ao_fim = True
            return "FIM"

        # 2. Prepara os Inputs para a Rede
        inputs = []
        r, c = self._pos_atual
        
        # A. Inputs do Sensor (4)
        for dr, dc in self._movimentos_mapa:
            r_viz, c_viz = r + dr, c + dc
            pos_viz = (r_viz, c_viz)
            
            val_input = 0
            # Se for parede ou fora do limite, damos um valor alto (mau)
            if not (0 <= r_viz < len(self._labirinto) and 0 <= c_viz < len(self._labirinto[0])):
                val_input = 100 # Penalidade alta (Limite)
            elif self._labirinto[r_viz][c_viz] == 1:
                val_input = 100 # Penalidade alta (Parede)
            else:
                # Normalizamos o valor do sensor (distância ao fim / tamanho do labirinto)
                dist = self.sensor.calcular_prioridade(pos_viz, 0)
                # Normalizamos dividindo pela maior distância possível (aproximadamente)
                val_input = dist / (self.lab_rows + self.lab_cols)
            
            inputs.append(val_input)
            
        # B. Inputs de Posição (2)
        # Normalização das coordenadas (para que os valores de input sejam pequenos e consistentes)
        norm_r = r / (self.lab_rows - 1)
        norm_c = c / (self.lab_cols - 1)
        inputs.append(norm_r)
        inputs.append(norm_c)

        # 3. Rede Neuronal Decide
        output = self.brain.forward(inputs)
        
        # 4. Escolhe a ação com maior ativação
        indice_escolhido = np.argmax(output)
        movimento_escolhido = self._movimentos_mapa[indice_escolhido]
        
        # Calculamos a próxima posição potencial
        proxima_pos = (r + movimento_escolhido[0], c + movimento_escolhido[1])
        
        return proxima_pos

    def avaliacaoEstadoAtual(self, recompensa: float):
        pass
        
    def comunica(self, mensagem: str, de_agente):
        pass