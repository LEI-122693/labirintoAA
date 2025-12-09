# Ficheiro: AmbienteFarol.py

class AmbienteFarol:
    """
    Ambiente Labirinto otimizado para gerir um único AgenteFixo (que usa prioridade).
    O objetivo é encontrar o 'F' (Farol).
    """

    def __init__(self, labirinto: list, agente_unico, SensorDeFarol):
        """
        Inicializa o ambiente com um único agente.
        """
        self._labirinto = labirinto
        self._dimensoes = (len(labirinto), len(labirinto[0]))
        self._pos_farol = self._encontrar_farol(labirinto) # 'F' é o novo objetivo
        
        self._pos_agente = self._encontrar_pos_inicial(labirinto)
        self._agente_unico = agente_unico
        
        # Instalação do Sensor:
        if self._pos_farol:
            # O AgenteFixo necessita do sensor instalado
            sensor_instance = SensorDeFarol(self._pos_farol)
            self._agente_unico.instala(sensor_instance)

    # --- Métodos Auxiliares ---

    def _encontrar_pos_inicial(self, labirinto: list) -> tuple:
        # Procura 'S'
        for r in range(self._dimensoes[0]):
            for c in range(self._dimensoes[1]):
                if labirinto[r][c] == 'S':
                    return (r, c)
        return (0, 0)
    
    def _encontrar_farol(self, labirinto: list) -> tuple | None:
        # Procura 'F' (Farol)
        for r in range(self._dimensoes[0]):
            for c in range(self._dimensoes[1]):
                if labirinto[r][c] == 'F':
                    return (r, c)
        return None

    # ----------------------------------------------------------------------
    ## Métodos do Ambiente
    # ----------------------------------------------------------------------

    def observacaoPara(self, agente) -> dict:
        """
        Devolve a observação (labirinto e posição atual) ao agente único.
        """
        return {
            'labirinto': self._labirinto,
            'pos_atual': self._pos_agente
        }

    def agir(self, accao: tuple | str, agente) -> bool:
        """
        Aplica a ação do único agente.
        """
        if accao == "FIM":
            print(f"Agente {agente} terminou no farol.")
            return True
        
        if not isinstance(accao, tuple) or len(accao) != 2:
            return False

        r_nova, c_nova = accao
        linhas, colunas = self._dimensoes

        # Validações de Limites e Parede
        if not (0 <= r_nova < linhas and 0 <= c_nova < colunas):
            return False
        if self._labirinto[r_nova][c_nova] == 1:
            return False

        # Execução do Movimento
        self._pos_agente = (r_nova, c_nova)
        return True

    def atualizacao(self):
        """
        Verifica se o agente único atingiu o Farol.
        """
        if self._pos_agente == self._pos_farol:
            print(f"🎉 Agente atingiu o Farol. Simulação concluída.")
            return True 
        return False