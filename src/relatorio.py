import csv
from datetime import datetime
from pathlib import Path

import cv2


PASTA_RESULTADOS = Path("resultados")

CAMINHO_MAPA_DIFERENCAS = PASTA_RESULTADOS / "01_mapa_diferencas.jpg"
CAMINHO_MASCARA_INCONSISTENCIAS = PASTA_RESULTADOS / "02_mascara_inconsistencias.jpg"
CAMINHO_INSPECAO_VISUAL = PASTA_RESULTADOS / "03_inspecao_visual_liner.jpg"
CAMINHO_RELATORIO_CSV = PASTA_RESULTADOS / "relatorio_inspecao_liner.csv"


def obter_observacao_automatica(status_inspecao):
    """Define a observação operacional conforme o status da inspeção."""

    if status_inspecao == "APROVADO":
        return "Amostra dentro dos parâmetros definidos"

    if status_inspecao == "ATENÇÃO":
        return "Amostra requer avaliação do operador"

    return (
        "Possível falha de impressão detectada. Recomenda-se verificar máquina, "
        "clichê, tinta, pressão e registro"
    )


def salvar_imagens_inspecao(
    mapa_diferencas,
    mascara_inconsistencias,
    resultado_inspecao_visual,
):
    """Salva as evidências visuais produzidas pela inspeção."""

    PASTA_RESULTADOS.mkdir(exist_ok=True)

    cv2.imwrite(str(CAMINHO_MAPA_DIFERENCAS), mapa_diferencas)
    cv2.imwrite(str(CAMINHO_MASCARA_INCONSISTENCIAS), mascara_inconsistencias)
    cv2.imwrite(str(CAMINHO_INSPECAO_VISUAL), resultado_inspecao_visual)

    return [
        CAMINHO_MAPA_DIFERENCAS,
        CAMINHO_MASCARA_INCONSISTENCIAS,
        CAMINHO_INSPECAO_VISUAL,
    ]


def registrar_relatorio_csv(
    nome_amostra_padrao,
    nome_amostra_maquina,
    percentual_inconsistencia,
    quantidade_inconsistencias,
    status_inspecao,
    limiar_diferenca,
    area_minima,
):
    """Registra uma linha histórica da inspeção no relatório CSV."""

    PASTA_RESULTADOS.mkdir(exist_ok=True)

    campos = [
        "data_hora",
        "amostra_padrao",
        "amostra_maquina",
        "percentual_inconsistencia_visual",
        "quantidade_regioes_inconsistentes",
        "status_inspecao",
        "limiar_diferenca",
        "area_minima",
        "observacao_automatica",
    ]
    arquivo_existe = CAMINHO_RELATORIO_CSV.exists()
    arquivo_vazio = not arquivo_existe or CAMINHO_RELATORIO_CSV.stat().st_size == 0

    registro = {
        "data_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "amostra_padrao": nome_amostra_padrao,
        "amostra_maquina": nome_amostra_maquina,
        "percentual_inconsistencia_visual": f"{percentual_inconsistencia:.2f}",
        "quantidade_regioes_inconsistentes": quantidade_inconsistencias,
        "status_inspecao": status_inspecao,
        "limiar_diferenca": limiar_diferenca,
        "area_minima": area_minima,
        "observacao_automatica": obter_observacao_automatica(status_inspecao),
    }

    # O modo append preserva o histórico de inspeções realizadas ao longo do
    # tempo, permitindo rastreabilidade do processo produtivo.
    with CAMINHO_RELATORIO_CSV.open("a", newline="", encoding="utf-8") as arquivo_csv:
        escritor = csv.DictWriter(arquivo_csv, fieldnames=campos)

        if arquivo_vazio:
            escritor.writeheader()

        escritor.writerow(registro)

    return CAMINHO_RELATORIO_CSV, registro


def exibir_relatorio_terminal(
    percentual_inconsistencia,
    quantidade_inconsistencias,
    status_inspecao,
    arquivos_gerados,
    caminho_relatorio_csv,
):
    """Mostra no terminal um resumo técnico e operacional da inspeção."""

    print("\n=== Liner Vision - Relatório de Inspeção Visual ===")
    print(f"Percentual de inconsistência visual: {percentual_inconsistencia:.2f}%")
    print(f"Quantidade de inconsistências encontradas: {quantidade_inconsistencias}")
    print(f"Status da inspeção: {status_inspecao}")
    print("Arquivos gerados:")

    for caminho in arquivos_gerados:
        print(f"- {caminho}")

    print(f"- {caminho_relatorio_csv}")
