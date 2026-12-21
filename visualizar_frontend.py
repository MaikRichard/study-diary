"""Abra a interface com exemplos; nenhuma ação grava dados."""
import sys
from PySide6.QtWidgets import QApplication
from frontend import JanelaPrincipal
from dados_exemplo import DADOS_EXEMPLO

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    janela = JanelaPrincipal(DADOS_EXEMPLO)
    janela.definir_backend_conectado(False)
    # Apenas feedback visual. Ainda não há um backend.
    janela.acao_solicitada.connect(lambda acao, dados: janela.mostrar_status(
        f'Ação solicitada: {acao} · aguardando implementação do backend'))
    janela.show()
    return app.exec()

if __name__ == '__main__':
    sys.exit(main())
