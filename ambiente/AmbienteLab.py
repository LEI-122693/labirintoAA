from abc import ABC, abstractmethod


class AmbienteLab:
    """
    Ambiente Labirinto otimizado para gerir um único AgenteFixo.
    """

    def __init__(self, labirinto: list, agente_unico, SensorDeProximidade):
        """
        Inicializa o ambiente com um único agente.
        """
        self._labirinto = labirinto
        self._dimensoes = (len(labirinto), len(labirinto[0]))
        self._pos_final = self._encontrar_pos_final(labirinto)
        
        # Mapeamento Único: Não precisamos mais de um dicionário.
        self._pos_agente = self._encontrar_pos_inicial(labirinto)
        self._agente_unico = agente_unico
        
        # Instalação do Sensor:
        if self._pos_final:
            sensor_instance = SensorDeProximidade(self._pos_final)
            self._agente_unico.instala(sensor_instance)

    # --- Métodos Auxiliares (_encontrar_pos_inicial e _encontrar_pos_final) ---
    # Estes métodos permanecem inalterados.
    def _encontrar_pos_inicial(self, labirinto: list) -> tuple:
        # ... (código inalterado) ...
        for r in range(self._dimensoes[0]):
            for c in range(self._dimensoes[1]):
                if labirinto[r][c] == 'S':
                    return (r, c)
        return (0, 0)
    
    def _encontrar_pos_final(self, labirinto: list) -> tuple | None:
        # ... (código inalterado) ...
        for r in range(self._dimensoes[0]):
            for c in range(self._dimensoes[1]):
                if labirinto[r][c] == 'E':
                    return (r, c)
        return None

    # ----------------------------------------------------------------------
    ## Métodos Abstratos Implementados (Simplificados)
    # ----------------------------------------------------------------------

    def observacaoPara(self, agente) -> dict:
        """
        Devolve a observação (labirinto e posição atual) ao agente único.
        O parâmetro 'agente' pode ser ignorado, pois há apenas um.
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
            print(f"Agente {agente} terminou no objetivo.")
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
        Verifica se o agente único atingiu o objetivo.
        """
        if self._pos_agente == self._pos_final:
            print(f"🎉 Agente atingiu o objetivo. Simulação concluída.")
            return True 
        return False