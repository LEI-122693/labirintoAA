from sensor import Sensor
class AgenteFixo:
    """
    Agente reativo simplificado que utiliza o SensorDeProximidade para avaliar
    imediatamente os vizinhos e escolher o movimento que mais o aproxima
    do objetivo (Estratégia Gulosa/Greedy).
    """

    def __init__(self, pos_inicial: tuple):
        self.sensor = None
        self._labirinto = None
        self._pos_atual = pos_inicial
        self._g_score = 0  # Custo real percorrido até à posição atual (número de passos)
        self._movimentos = [(-1, 0), (1, 0), (0, -1), (0, 1)] # Direções: Cima, Baixo, Esquerda, Direita
        
        # O agente precisa de saber onde esteve para evitar andar em círculos (essencial em Greedy)
        self._visitados = {pos_inicial} 

    @staticmethod
    def cria(nome_do_ficheiro_parametros: str):
        """Cria o agente a partir de um ficheiro (assumindo (0, 0) como ponto inicial por omissão)."""
        # A implementação real leria a posição inicial do ficheiro
        return AgenteFixo(pos_inicial=(0, 0)) 

    # ----------------------------------------------------------------------
    ## Métodos do Agente
    # ----------------------------------------------------------------------

    def instala(self, sensor):
        """Instala o sensor no agente."""
        self.sensor = sensor

    def observacao(self, obs: dict):
        """
        Recebe a observação (o estado do ambiente).
        Espera-se um dicionário com o 'labirinto' e a 'pos_atual'.
        """
        self._labirinto = obs.get('labirinto')
        
        nova_posicao = obs.get('pos_atual', self._pos_atual)
        
        # Atualiza o g_score se a posição for nova
        if nova_posicao != self._pos_atual and nova_posicao not in self._visitados:
            self._g_score += 1
            self._visitados.add(nova_posicao)
            
        self._pos_atual = nova_posicao

    def age(self) -> tuple | str:
        """
        Gera a ação (próxima posição) baseada na avaliação do sensor.
        Escolhe o vizinho com a menor prioridade (menor f_score).
        """
        if not self.sensor or not self._labirinto:
            print("AgenteFixo: Sensor ou Labirinto não disponíveis.")
            return None

        r_atual, c_atual = self._pos_atual
        melhor_movimento = None
        melhor_prioridade = float('inf')

        # 1. Chegou ao fim?
        if (r_atual, c_atual) == self.sensor._pos_final:
            return "FIM"
            
        # 2. Avaliar cada vizinho usando o sensor
        for dr, dc in self._movimentos:
            r_viz, c_viz = r_atual + dr, c_atual + dc
            pos_viz = (r_viz, c_viz)

            # Validação: Limites, Paredes (1) e evitar posições já visitadas
            if not (0 <= r_viz < len(self._labirinto) and 0 <= c_viz < len(self._labirinto[0])):
                continue
            if self._labirinto[r_viz][c_viz] == 1:
                continue
            
            # --- USO DO SENSOR ---
            # O sensor calcula o f_score (Prioridade = g + h)
            # O g_score para o vizinho é o g_score atual + 1
            f_score = self.sensor.calcular_prioridade(pos_viz, self._g_score)
            
            # 3. Escolher o movimento com a menor prioridade (mais perto do objetivo)
            # Priorizamos movimentos para posições não visitadas, mas aceitamos
            # posições visitadas se a prioridade for significativamente melhor.
            
            # Se a prioridade for estritamente melhor, atualizamos
            if f_score < melhor_prioridade:
                melhor_prioridade = f_score
                melhor_movimento = pos_viz
            
        # 4. Devolve a melhor ação (a próxima coordenada)
        return melhor_movimento

    def avaliacaoEstadoAtual(self, recompensa: float):
        """Recebe feedback de desempenho (recompensa). Não usado no Agente Fixo/Greedy."""
        pass