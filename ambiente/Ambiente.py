from abc import ABC, abstractmethod


class Ambiente(ABC):

    @abstractmethod
    def observacaoPara(self, agente):
        """Devolve a observação acessível a um agente."""
        pass

    @abstractmethod
    def atualizacao(self):
        """Atualiza o estado interno do ambiente (passo de simulação)."""
        pass

    @abstractmethod
    def agir(self, accao, agente):
        """Aplica a ação de um agente no ambiente."""
        pass
