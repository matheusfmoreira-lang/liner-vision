from pathlib import Path

from src.inspecao import (
    AREA_MINIMA_INCONSISTENCIA_PADRAO,
    LIMIAR_DIFERENCA_PADRAO,
    executar_inspecao,
)
from src.processamento import carregar_amostra
from src.relatorio import (
    exibir_relatorio_terminal,
    registrar_relatorio_csv,
    salvar_imagens_inspecao,
)


# Caminhos operacionais usados na execucao via terminal.
CAMINHO_AMOSTRA_PADRAO = Path("imagens") / "amostra_padrao.jpg"
CAMINHO_AMOSTRA_MAQUINA = Path("imagens") / "amostra_maquina.jpg"


def main():
    """Executa a inspecao visual Liner Vision pelo terminal."""

    # Fluxo operacional:
    # 1. Operador seleciona a amostra padrao aprovada.
    # 2. Operador seleciona a amostra retirada da maquina.
    # 3. Sistema executa a comparacao.
    # 4. Sistema circula as inconsistencias.
    # 5. Sistema informa o percentual de inconsistencia.
    # 6. Sistema classifica a inspecao.
    # 7. Sistema salva o relatorio.
    # 8. Operador decide se ajusta a maquina ou libera a producao.
    amostra_padrao_aprovada = carregar_amostra(
        CAMINHO_AMOSTRA_PADRAO,
        "amostra padrao aprovada",
    )
    amostra_maquina = carregar_amostra(
        CAMINHO_AMOSTRA_MAQUINA,
        "amostra da maquina",
    )

    if amostra_padrao_aprovada is None or amostra_maquina is None:
        print("Inspecao interrompida por falha no carregamento das amostras.")
        return

    resultado = executar_inspecao(
        amostra_padrao_aprovada,
        amostra_maquina,
    )

    arquivos_gerados = salvar_imagens_inspecao(
        resultado["mapa_diferencas"],
        resultado["mascara_inconsistencias"],
        resultado["resultado_inspecao_visual"],
    )
    caminho_relatorio_csv, _ = registrar_relatorio_csv(
        nome_amostra_padrao=CAMINHO_AMOSTRA_PADRAO.name,
        nome_amostra_maquina=CAMINHO_AMOSTRA_MAQUINA.name,
        percentual_inconsistencia=resultado["percentual_inconsistencia"],
        quantidade_inconsistencias=resultado["quantidade_inconsistencias"],
        status_inspecao=resultado["status_inspecao"],
        limiar_diferenca=LIMIAR_DIFERENCA_PADRAO,
        area_minima=AREA_MINIMA_INCONSISTENCIA_PADRAO,
    )

    exibir_relatorio_terminal(
        percentual_inconsistencia=resultado["percentual_inconsistencia"],
        quantidade_inconsistencias=resultado["quantidade_inconsistencias"],
        status_inspecao=resultado["status_inspecao"],
        arquivos_gerados=arquivos_gerados,
        caminho_relatorio_csv=caminho_relatorio_csv,
    )


if __name__ == "__main__":
    main()
