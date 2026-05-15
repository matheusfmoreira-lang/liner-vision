import cv2

from src.processamento import (
    aplicar_threshold,
    limpar_ruidos_morfologicos,
    preparar_amostras,
)


# Parâmetros industriais padrão do Liner Vision. A interface permite ajustar
# esses valores conforme o produto, a criticidade e a condição de produção.
LIMIAR_DIFERENCA_PADRAO = 30
AREA_MINIMA_INCONSISTENCIA_PADRAO = 100
LIMITE_APROVACAO_PADRAO = 1.0
LIMITE_ATENCAO_PADRAO = 2.0


def comparar_amostras(
    cinza_padrao_suavizada,
    cinza_maquina_suavizada,
    limiar_diferenca=LIMIAR_DIFERENCA_PADRAO,
):
    """Compara as amostras e gera o mapa e a máscara de inconsistências."""

    # A diferença absoluta evidencia divergências visuais entre a amostra
    # padrão aprovada e a amostra coletada na máquina.
    mapa_diferencas = cv2.absdiff(cinza_padrao_suavizada, cinza_maquina_suavizada)

    mascara_inconsistencias = aplicar_threshold(mapa_diferencas, limiar_diferenca)
    mascara_inconsistencias = limpar_ruidos_morfologicos(mascara_inconsistencias)

    return mapa_diferencas, mascara_inconsistencias


def calcular_percentual_inconsistencia(mascara_inconsistencias):
    """Calcula o percentual de área visual inconsistente na amostra inspecionada."""

    pixels_inconsistentes = cv2.countNonZero(mascara_inconsistencias)
    total_pixels = mascara_inconsistencias.shape[0] * mascara_inconsistencias.shape[1]

    return (pixels_inconsistentes / total_pixels) * 100


def classificar_status(
    percentual_inconsistencia,
    limite_aprovacao=LIMITE_APROVACAO_PADRAO,
    limite_atencao=LIMITE_ATENCAO_PADRAO,
):
    """Classifica a inspeção conforme limites industriais de aceitação."""

    if percentual_inconsistencia <= limite_aprovacao:
        return "APROVADO"

    if percentual_inconsistencia <= limite_atencao:
        return "ATENÇÃO"

    return "POSSÍVEL FALHA DE IMPRESSÃO"


def detectar_contornos(mascara_inconsistencias):
    """Detecta os contornos das regiões inconsistentes presentes na máscara."""

    contornos, _ = cv2.findContours(
        mascara_inconsistencias,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    return contornos


def marcar_inconsistencias_com_circulos(
    amostra_maquina_redimensionada,
    mascara_inconsistencias,
    area_minima=AREA_MINIMA_INCONSISTENCIA_PADRAO,
):
    """Circula e numera inconsistências visuais detectadas na amostra da máquina."""

    contornos = detectar_contornos(mascara_inconsistencias)
    resultado_inspecao_visual = amostra_maquina_redimensionada.copy()
    quantidade_inconsistencias = 0

    for contorno in contornos:
        area = cv2.contourArea(contorno)

        # Regiões muito pequenas são ignoradas para reduzir falsos positivos
        # relacionados a ruído, textura do substrato ou variações de captura.
        if area <= area_minima:
            continue

        quantidade_inconsistencias += 1

        # O círculo mínimo envolvente delimita a região suspeita sem cobrir
        # toda a informação visual ao redor da impressão.
        (x, y), raio = cv2.minEnclosingCircle(contorno)
        centro = (int(x), int(y))
        raio = max(int(raio), 6)

        cv2.circle(
            resultado_inspecao_visual,
            centro,
            raio,
            (0, 0, 255),
            3,
        )

        # A numeração facilita a comunicação entre operador, qualidade e
        # manutenção durante a decisão de liberar ou ajustar a máquina.
        cv2.putText(
            resultado_inspecao_visual,
            str(quantidade_inconsistencias),
            (centro[0] + raio + 5, centro[1]),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2,
        )

    return resultado_inspecao_visual, quantidade_inconsistencias


def executar_inspecao(
    amostra_padrao_aprovada,
    amostra_maquina,
    limiar_diferenca=LIMIAR_DIFERENCA_PADRAO,
    area_minima=AREA_MINIMA_INCONSISTENCIA_PADRAO,
    limite_aprovacao=LIMITE_APROVACAO_PADRAO,
    limite_atencao=LIMITE_ATENCAO_PADRAO,
):
    """Executa o fluxo completo de inspeção visual flexográfica."""

    (
        cinza_padrao_suavizada,
        cinza_maquina_suavizada,
        amostra_maquina_redimensionada,
    ) = preparar_amostras(amostra_padrao_aprovada, amostra_maquina)

    mapa_diferencas, mascara_inconsistencias = comparar_amostras(
        cinza_padrao_suavizada,
        cinza_maquina_suavizada,
        limiar_diferenca,
    )

    percentual_inconsistencia = calcular_percentual_inconsistencia(
        mascara_inconsistencias
    )
    status_inspecao = classificar_status(
        percentual_inconsistencia,
        limite_aprovacao,
        limite_atencao,
    )

    resultado_inspecao_visual, quantidade_inconsistencias = (
        marcar_inconsistencias_com_circulos(
            amostra_maquina_redimensionada,
            mascara_inconsistencias,
            area_minima,
        )
    )

    return {
        "amostra_maquina_redimensionada": amostra_maquina_redimensionada,
        "mapa_diferencas": mapa_diferencas,
        "mascara_inconsistencias": mascara_inconsistencias,
        "resultado_inspecao_visual": resultado_inspecao_visual,
        "percentual_inconsistencia": percentual_inconsistencia,
        "quantidade_inconsistencias": quantidade_inconsistencias,
        "status_inspecao": status_inspecao,
    }
