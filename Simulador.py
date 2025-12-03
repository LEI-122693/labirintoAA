import json
import time 

# Imports das classes
from agent.AgenteFixo import AgenteFixo 
from ambiente.AmbienteLab import AmbienteLab
from sensor.Sensor import Sensor

Sensor = Sensor 

class MotorDeSimulacao:
    """
    Gere o ciclo de tempo. 
    NOTA: O método executa() agora avança APENAS UM PASSO por chamada
    para permitir a animação na GUI.
    """

    def __init__(self, ambiente, agente):
        self._ambiente = ambiente
        self._agente_unico = agente
        self._passo_atual = 0
        self._simulacao_terminada = False

    @staticmethod
    def _encontrar_pos_inicial(labirinto: list) -> tuple:
        dimensoes = (len(labirinto), len(labirinto[0]))
        for r in range(dimensoes[0]):
            for c in range(dimensoes[1]):
                if labirinto[r][c] == 'S':
                    return (r, c)
        return (0, 0)

    @staticmethod
    def cria(nome_do_ficheiro_parametros: str) -> "MotorDeSimulacao":
        try:
            with open(nome_do_ficheiro_parametros, 'r') as f:
                parametros = json.load(f)
        except Exception as e:
            print(f"Erro ao ler ficheiro: {e}")
            return None

        labirinto_matriz = parametros.get('labirinto', [])
        pos_inicial_agente = MotorDeSimulacao._encontrar_pos_inicial(labirinto_matriz)
        
        agente = AgenteFixo(pos_inicial=pos_inicial_agente)

        ambiente = AmbienteLab(
            labirinto=labirinto_matriz,
            agente_unico=agente,
            SensorDeProximidade=Sensor 
        )

        return MotorDeSimulacao(ambiente, agente)

    def listaAgentes(self) -> list:
        return [self._agente_unico]

    def executa(self, max_passos: int = 100) -> bool:
        """
        Executa UM ÚNICO PASSO da simulação.
        Retorna True se a simulação terminou (objetivo ou erro), False se continua.
        """
        # Se já terminou anteriormente, retorna True
        if self._simulacao_terminada:
            return True
            
        # Se atingiu o limite de passos
        if self._passo_atual >= max_passos:
            self._simulacao_terminada = True
            return True

        # --- EXECUÇÃO DE UM PASSO ---
        self._passo_atual += 1
        print(f"\n[PASSO {self._passo_atual}]")
        
        # 1. Observação
        obs = self._ambiente.observacaoPara(self._agente_unico)
        self._agente_unico.observacao(obs)
        
        # 2. Decisão
        acao = self._agente_unico.age()
        
        # 3. Verificação de Fim
        if acao == "FIM":
            print(f"✅ Objetivo alcançado em {self._passo_atual - 1} movimentos.")
            self._simulacao_terminada = True
            return True
        
        if acao is None:
            print("❌ Agente bloqueado.")
            self._simulacao_terminada = True
            return True
        
        # 4. Ação
        movimento_valido = self._ambiente.agir(acao, self._agente_unico)
        
        if not movimento_valido:
            print(f"⚠️ Ação inválida.")
        else:
            print(f"▶️ Agente moveu-se.")
        
        # Retorna False para dizer à GUI "ainda não acabei, chama-me outra vez"
        return False