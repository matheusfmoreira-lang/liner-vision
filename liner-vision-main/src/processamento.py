from pathlib import Path

import cv2
import numpy as np


def carregar_amostra(caminho: Path, descricao: str):
    """Carrega uma amostra visual com OpenCV e valida sua disponibilidade."""

    # A existencia do arquivo e verificada antes da leitura para evitar que o
    # processo de inspecao seja iniciado sem uma entrada industrial obrigatoria.
    if not caminho.exists():
        print(f"A {descricao} nao foi encontrada em '{caminho}'.")
        return None

    # O OpenCV retorna None quando o arquivo esta vazio, corrompido ou nao
    # corresponde a uma imagem valida.
    amostra = cv2.imread(str(caminho))
    if amostra is None:
        print(
            f"A {descricao} em '{caminho}' nao pode ser carregada. "
            "Verifique se o arquivo e uma imagem valida."
        )
        return None

    return amostra


def redimensionar_amostra_maquina(amostra_maquina, amostra_padrao_aprovada):
    """Redimensiona a amostra da maquina para o tamanho da amostra padrao."""

    # A comparacao pixel a pixel exige que as duas amostras tenham exatamente
    # a mesma largura e altura.
    altura_padrao, largura_padrao = amostra_padrao_aprovada.shape[:2]

    return cv2.resize(
        amostra_maquina,
        (largura_padrao, altura_padrao),
        interpolation=cv2.INTER_AREA,
    )


def converter_para_cinza(amostra):
    """Converte uma amostra colorida para escala de cinza."""

    # A escala de cinza reduz a complexidade computacional e concentra a
    # analise nas variacoes de intensidade luminosa da impressao.
    return cv2.cvtColor(amostra, cv2.COLOR_BGR2GRAY)


def aplicar_gaussian_blur(amostra_cinza, tamanho_kernel=(5, 5)):
    """Aplica GaussianBlur para reduzir ruidos de captura e compressao."""

    return cv2.GaussianBlur(amostra_cinza, tamanho_kernel, 0)


def preparar_amostras(amostra_padrao_aprovada, amostra_maquina):
    """Prepara as duas amostras para a etapa de comparacao visual."""

    amostra_maquina_redimensionada = redimensionar_amostra_maquina(
        amostra_maquina,
        amostra_padrao_aprovada,
    )

    cinza_padrao = converter_para_cinza(amostra_padrao_aprovada)
    cinza_maquina = converter_para_cinza(amostra_maquina_redimensionada)

    cinza_padrao_suavizada = aplicar_gaussian_blur(cinza_padrao)
    cinza_maquina_suavizada = aplicar_gaussian_blur(cinza_maquina)

    return (
        cinza_padrao_suavizada,
        cinza_maquina_suavizada,
        amostra_maquina_redimensionada,
    )


def aplicar_threshold(mapa_diferencas, limiar_diferenca):
    """Gera uma mascara binaria destacando inconsistencias relevantes."""

    # Pixels acima do limiar sao considerados candidatos a inconsistencia
    # visual e passam a compor a mascara binaria.
    _, mascara = cv2.threshold(
        mapa_diferencas,
        limiar_diferenca,
        255,
        cv2.THRESH_BINARY,
    )

    return mascara


def limpar_ruidos_morfologicos(mascara):
    """Remove pequenos ruidos da mascara por meio de abertura morfologica."""

    # A abertura morfologica combina erosao e dilatacao, reduzindo pontos
    # isolados que poderiam gerar falsos positivos na inspecao.
    kernel = np.ones((3, 3), np.uint8)

    return cv2.morphologyEx(
        mascara,
        cv2.MORPH_OPEN,
        kernel,
        iterations=1,
    )
