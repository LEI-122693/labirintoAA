import math
class Sensor:
    """
    Sensor que avalia a proximidade de uma determinada posição em relação ao objetivo
    do labirinto, utilizando a heurística da Distância de Manhattan.

    O valor de saída (f_score) indica a prioridade: um valor MAIS BAIXO
    significa que a posição é MAIS PROMISSORA para alcançar o objetivo.
    """

    def __init__(self, pos_final: tuple):
        """
        Inicializa o sensor com a posição do objetivo (End).

        :param pos_final: Tuplo (linha, coluna) da posição 'E'.
        """
        self._pos_final = pos_final

    def _distancia_manhattan(self, pos_atual: tuple) -> int:
        """
        Calcula a Distância de Manhattan (heurística h(n)).
        É o número mínimo de passos a mover (horizontal ou verticalmente)
        para chegar ao objetivo se não houver obstáculos.

        :param pos_atual: Tuplo (linha, coluna) da posição a avaliar.
        :return: A distância de Manhattan.
        """
        r1, c1 = pos_atual
        r2, c2 = self._pos_final
        # h(n) = |r1 - r2| + |c1 - c2|
        return abs(r1 - r2) + abs(c1 - c2)

    def calcular_prioridade(self, pos_vizinha: tuple, g_score_atual: int) -> float:
        """
        Calcula a prioridade total (f_score) para uma posição vizinha.
        Estratégia Gulosa Pura: f(n) = h(n).
        """
        h_score_vizinho = self._distancia_manhattan(pos_vizinha)
        
        # A prioridade é apenas a heurística (ignora-se g_score_atual)
        f_score = h_score_vizinho
        
        return f_score

    def __call__(self, pos_vizinha: tuple, g_score_atual: int) -> float:
        """Permite chamar o sensor diretamente como uma função."""
        return self.calcular_prioridade(pos_vizinha, g_score_atual)