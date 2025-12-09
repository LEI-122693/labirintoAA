import json

from agent.AgenteFixo import AgenteFixo
from sensor.Sensor import Sensor

from ambiente.AmbienteFarol import AmbienteFarol
from ambiente.AmbienteLab import AmbienteLab


class MotorDeSimulacao:
    """
    Motor genérico que funciona para:
    - Labirinto normal
    - Farol
    """

    def __init__(self, ambiente, agente):
        self._ambiente = ambiente
        self._agente_unico = agente
        self._passo_atual = 0
        self._simulacao_terminada = False

    # -------------------------------------------------

    @staticmethod
    def _encontrar_pos_inicial(labirinto: list) -> tuple:
        for r in range(len(labirinto)):
            for c in range(len(labirinto[0])):
                if labirinto[r][c] == 'S':
                    return (r, c)
        return (0, 0)

    # -------------------------------------------------

    @staticmethod
    def cria(ficheiro_parametros: str) -> "MotorDeSimulacao":
        try:
            with open(ficheiro_parametros, "r") as f:
                parametros = json.load(f)
        except Exception as e:
            print(f"Erro ao ler ficheiro: {e}")
            return None

        labirinto = parametros.get("labirinto", [])
        tipo = parametros.get("tipo", "labirinto")  # default seguro

        pos_inicial = MotorDeSimulacao._encontrar_pos_inicial(labirinto)
        agente = AgenteFixo(pos_inicial=pos_inicial)

        # 🔁 ESCOLHA DO AMBIENTE
        if tipo == "farol":
            ambiente = AmbienteFarol(
                labirinto=labirinto,
                agente_unico=agente,
                SensorDeFarol=Sensor
            )
        elif tipo == "labirinto":
            ambiente = AmbienteLab(
                labirinto=labirinto,
                agente_unico=agente,
                SensorDeProximidade=Sensor
            )
        else:
            print(f"Tipo de ambiente desconhecido: {tipo}")
            return None

        return MotorDeSimulacao(ambiente, agente)

    # -------------------------------------------------

    def listaAgentes(self) -> list:
        return [self._agente_unico]

    # -------------------------------------------------

    def executa(self, max_passos: int = 100) -> bool:
        """
        Executa UM passo.
        Retorna True se terminou, False se continua.
        """

        if self._simulacao_terminada:
            return True

        if self._passo_atual >= max_passos:
            self._simulacao_terminada = True
            return True

        self._passo_atual += 1
        print(f"\n[PASSO {self._passo_atual}]")

        # 1. Observação
        obs = self._ambiente.observacaoPara(self._agente_unico)
        self._agente_unico.observacao(obs)

        # 2. Decisão
        acao = self._agente_unico.age()

        # 3. Fim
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
            print("⚠️ Ação inválida.")
        else:
            print("▶️ Agente moveu-se.")

        return False
