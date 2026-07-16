from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np


PERFIS_SENSIBILIDADE: dict[str, dict[str, Any]] = {
    "Rotina": {
        "limiar_intensidade": 30,
        "limiar_cor": 24,
        "limiar_borda": 38,
        "limiar_estrutura": 18,
        "limiar_score": 28,
        "area_minima": 90,
        "area_minima_traco": 8,
        "peso_intensidade": 0.34,
        "peso_cor": 0.24,
        "peso_borda": 0.23,
        "peso_estrutura": 0.19,
        "kernel_morfologico": 3,
        "iteracoes_abertura": 0,
        "iteracoes_fechamento": 1,
        "limite_aprovacao": 0.12,
        "limite_falha": 0.55,
    },
    "Rigorosa": {
        "limiar_intensidade": 24,
        "limiar_cor": 20,
        "limiar_borda": 30,
        "limiar_estrutura": 14,
        "limiar_score": 22,
        "area_minima": 45,
        "area_minima_traco": 6,
        "peso_intensidade": 0.32,
        "peso_cor": 0.24,
        "peso_borda": 0.26,
        "peso_estrutura": 0.18,
        "kernel_morfologico": 3,
        "iteracoes_abertura": 0,
        "iteracoes_fechamento": 1,
        "limite_aprovacao": 0.08,
        "limite_falha": 0.35,
    },
    "Muito sensível": {
        "limiar_intensidade": 18,
        "limiar_cor": 16,
        "limiar_borda": 24,
        "limiar_estrutura": 10,
        "limiar_score": 17,
        "area_minima": 24,
        "area_minima_traco": 4,
        "peso_intensidade": 0.30,
        "peso_cor": 0.22,
        "peso_borda": 0.30,
        "peso_estrutura": 0.18,
        "kernel_morfologico": 2,
        "iteracoes_abertura": 0,
        "iteracoes_fechamento": 1,
        "limite_aprovacao": 0.05,
        "limite_falha": 0.22,
    },
    "Engenharia/Teste": {
        "limiar_intensidade": 14,
        "limiar_cor": 12,
        "limiar_borda": 18,
        "limiar_estrutura": 8,
        "limiar_score": 13,
        "area_minima": 12,
        "area_minima_traco": 3,
        "peso_intensidade": 0.28,
        "peso_cor": 0.22,
        "peso_borda": 0.32,
        "peso_estrutura": 0.18,
        "kernel_morfologico": 2,
        "iteracoes_abertura": 0,
        "iteracoes_fechamento": 1,
        "limite_aprovacao": 0.03,
        "limite_falha": 0.14,
    },
}

_ALIAS_PERFIS = {
    "baixa sensibilidade": "Rotina",
    "normal": "Rigorosa",
    "alta sensibilidade": "Muito sensível",
    "maxima sensibilidade": "Engenharia/Teste",
    "máxima sensibilidade": "Engenharia/Teste",
    "muito sensivel": "Muito sensível",
    "muito sensível": "Muito sensível",
    "engenharia": "Engenharia/Teste",
    "engenharia/teste": "Engenharia/Teste",
}

TIPOS_CRITICOS = {
    "Traço fino / escrita / código",
    "Objeto adicionado/removido",
    "Deslocamento / registro",
}


@dataclass
class Alinhamento:
    imagem: np.ndarray
    status: str
    score: float
    metodo: str
    mensagem: str


def _perfil_configuracao(
    perfil_sensibilidade: str | None,
    configuracoes_avancadas: dict[str, Any] | None = None,
) -> tuple[str, dict[str, Any]]:
    nome = perfil_sensibilidade or "Rigorosa"
    nome = _ALIAS_PERFIS.get(nome.strip().lower(), nome)
    if nome not in PERFIS_SENSIBILIDADE:
        nome = "Rigorosa"

    config = dict(PERFIS_SENSIBILIDADE[nome])
    if configuracoes_avancadas:
        for chave, valor in configuracoes_avancadas.items():
            if valor is not None and chave in config:
                config[chave] = valor

    return nome, config


def _resultado_erro(mensagem: str) -> dict[str, Any]:
    imagem = np.zeros((32, 32, 3), dtype=np.uint8)
    mascara = np.zeros((32, 32), dtype=np.uint8)
    qualidade = {
        "status": "REFAZER FOTO",
        "nitidez": "RUIM",
        "nitidez_score": 0.0,
        "iluminacao": "RUIM",
        "brilho_medio": 0.0,
        "contraste": 0.0,
        "reflexo": "NAO AVALIADO",
        "reflexo_percentual": 0.0,
        "resolucao": "BAIXA",
        "largura": 0,
        "altura": 0,
    }

    return {
        "status": "REAVALIAR",
        "status_inspecao": "REAVALIAR",
        "orientacao_operacional": "Repetir foto. A imagem enviada nao pode ser processada com confiabilidade.",
        "percentual": 0.0,
        "percentual_inconsistencia": 0.0,
        "quantidade_regioes": 0,
        "quantidade_inconsistencias": 0,
        "tracos_finos_detectados": 0,
        "qualidade_iluminacao": "RUIM",
        "qualidade_captura": qualidade,
        "alinhamento_status": "FALHOU",
        "score_alinhamento": 0.0,
        "metodo_alinhamento": "NAO EXECUTADO",
        "imagem_alinhada": imagem,
        "mapa_calor_diferencas": imagem.copy(),
        "mascara_final": mascara,
        "resultado_marcado": imagem.copy(),
        "legenda_visual": _criar_legenda_visual(),
        "amostra_padrao": imagem.copy(),
        "amostra_maquina": imagem.copy(),
        "mascara": mascara,
        "resultado_circulado": imagem.copy(),
        "regioes": [],
        "avisos": [mensagem],
        "erro": mensagem,
        "perfil_sensibilidade": "Indefinido",
        "mapas": {},
    }


def _validar_imagem(imagem: np.ndarray, nome: str) -> np.ndarray:
    if imagem is None:
        raise ValueError(f"{nome} nao foi informada.")

    amostra = np.asarray(imagem)
    if amostra.size == 0 or amostra.ndim < 2:
        raise ValueError(f"{nome} esta vazia ou corrompida.")

    if amostra.ndim == 2:
        amostra = cv2.cvtColor(amostra, cv2.COLOR_GRAY2BGR)
    elif amostra.ndim == 3 and amostra.shape[2] == 4:
        amostra = cv2.cvtColor(amostra, cv2.COLOR_BGRA2BGR)
    elif amostra.ndim == 3 and amostra.shape[2] >= 3:
        amostra = amostra[:, :, :3]
    else:
        raise ValueError(f"{nome} nao possui formato de imagem suportado.")

    if min(amostra.shape[:2]) < 8:
        raise ValueError(f"{nome} tem resolucao muito baixa para inspecao.")

    if amostra.dtype != np.uint8:
        amostra = cv2.normalize(amostra, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

    return np.ascontiguousarray(amostra)


def _redimensionar_controlado(
    imagem: np.ndarray,
    largura_alvo: int | None = None,
    max_largura: int = 1100,
) -> np.ndarray:
    altura, largura = imagem.shape[:2]
    if largura_alvo is None:
        largura_alvo = min(largura, max_largura)

    largura_alvo = max(64, int(largura_alvo))
    escala = largura_alvo / float(largura)
    altura_alvo = max(64, int(round(altura * escala)))

    interpolacao = cv2.INTER_AREA if escala < 1 else cv2.INTER_CUBIC
    return cv2.resize(imagem, (largura_alvo, altura_alvo), interpolation=interpolacao)


def _gray_world(imagem: np.ndarray) -> np.ndarray:
    imagem_float = imagem.astype(np.float32)
    medias = imagem_float.reshape(-1, 3).mean(axis=0)
    media_geral = float(np.mean(medias))
    ganhos = media_geral / np.maximum(medias, 1.0)
    corrigida = np.clip(imagem_float * ganhos, 0, 255)
    return corrigida.astype(np.uint8)


def corrigir_iluminacao(imagem: np.ndarray) -> np.ndarray:
    """Reduz variacoes suaves de luz sem apagar defeitos finos."""

    balanceada = _gray_world(imagem)
    lab = cv2.cvtColor(balanceada, cv2.COLOR_BGR2LAB)
    canal_l, canal_a, canal_b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))
    canal_l_clahe = clahe.apply(canal_l)
    canal_l_final = cv2.addWeighted(canal_l, 0.45, canal_l_clahe, 0.55, 0)
    lab_corrigido = cv2.merge([canal_l_final, canal_a, canal_b])
    return cv2.cvtColor(lab_corrigido, cv2.COLOR_LAB2BGR)


def avaliar_qualidade_captura(imagem: np.ndarray) -> dict[str, Any]:
    gray = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
    altura, largura = gray.shape[:2]
    brilho = float(np.mean(gray))
    contraste = float(np.std(gray))
    nitidez_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    reflexo_pct = float(np.mean(gray >= 248) * 100.0)
    escuro_pct = float(np.mean(gray <= 18) * 100.0)

    if nitidez_score >= 120:
        nitidez = "BOA"
    elif nitidez_score >= 45:
        nitidez = "ACEITÁVEL"
    else:
        nitidez = "RUIM"

    if (
        brilho < 45
        or brilho > 220
        or contraste < 8
        or reflexo_pct > 8
        or escuro_pct > 18
    ):
        iluminacao = "RUIM"
    elif (
        brilho < 60
        or brilho > 210
        or contraste < 15
        or reflexo_pct > 3
        or escuro_pct > 10
    ):
        iluminacao = "ACEITÁVEL"
    else:
        iluminacao = "BOA"

    menor_lado = min(altura, largura)
    if menor_lado >= 480:
        resolucao = "BOA"
    elif menor_lado >= 240:
        resolucao = "ACEITÁVEL"
    else:
        resolucao = "BAIXA"

    reflexo = "DETECTADO" if reflexo_pct > 1.2 else "NAO DETECTADO"

    if nitidez == "RUIM" or iluminacao == "RUIM" or resolucao == "BAIXA":
        status = "REFAZER FOTO"
    elif nitidez == "ACEITÁVEL" or iluminacao == "ACEITÁVEL" or resolucao == "ACEITÁVEL":
        status = "ACEITÁVEL"
    else:
        status = "BOA"

    return {
        "status": status,
        "nitidez": nitidez,
        "nitidez_score": round(nitidez_score, 2),
        "iluminacao": iluminacao,
        "brilho_medio": round(brilho, 2),
        "contraste": round(contraste, 2),
        "reflexo": reflexo,
        "reflexo_percentual": round(reflexo_pct, 3),
        "resolucao": resolucao,
        "largura": int(largura),
        "altura": int(altura),
    }


def _alinhar_por_features(referencia: np.ndarray, amostra: np.ndarray) -> Alinhamento | None:
    gray_ref = cv2.cvtColor(referencia, cv2.COLOR_BGR2GRAY)
    gray_amostra = cv2.cvtColor(amostra, cv2.COLOR_BGR2GRAY)

    detectores: list[tuple[str, Any]] = []
    try:
        detectores.append(("AKAZE", cv2.AKAZE_create()))
    except Exception:
        pass
    detectores.append(("ORB", cv2.ORB_create(nfeatures=1800, fastThreshold=8)))

    altura, largura = referencia.shape[:2]

    for nome, detector in detectores:
        kp_ref, desc_ref = detector.detectAndCompute(gray_ref, None)
        kp_amostra, desc_amostra = detector.detectAndCompute(gray_amostra, None)
        if desc_ref is None or desc_amostra is None or len(kp_ref) < 8 or len(kp_amostra) < 8:
            continue

        matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
        pares = matcher.knnMatch(desc_amostra, desc_ref, k=2)
        bons = []
        for par in pares:
            if len(par) != 2:
                continue
            primeiro, segundo = par
            if primeiro.distance < 0.76 * segundo.distance:
                bons.append(primeiro)

        if len(bons) < 8:
            continue

        pontos_amostra = np.float32([kp_amostra[m.queryIdx].pt for m in bons]).reshape(-1, 1, 2)
        pontos_ref = np.float32([kp_ref[m.trainIdx].pt for m in bons]).reshape(-1, 1, 2)
        homografia, mascara_inliers = cv2.findHomography(
            pontos_amostra,
            pontos_ref,
            cv2.RANSAC,
            4.0,
        )

        if homografia is None or mascara_inliers is None:
            continue

        inliers = int(mascara_inliers.ravel().sum())
        razao_inliers = inliers / max(len(bons), 1)
        score = round(min(100.0, razao_inliers * 100.0), 2)

        if inliers < 6:
            continue

        alinhada = cv2.warpPerspective(
            amostra,
            homografia,
            (largura, altura),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )
        status = "BOM" if inliers >= 12 and razao_inliers >= 0.35 else "PARCIAL"
        return Alinhamento(
            imagem=alinhada,
            status=status,
            score=score,
            metodo=nome,
            mensagem=f"{nome}: {inliers} pontos consistentes de {len(bons)}.",
        )

    return None


def _alinhar_por_ecc(referencia: np.ndarray, amostra: np.ndarray) -> Alinhamento | None:
    gray_ref = cv2.cvtColor(referencia, cv2.COLOR_BGR2GRAY)
    gray_amostra = cv2.cvtColor(amostra, cv2.COLOR_BGR2GRAY)
    gray_ref = cv2.equalizeHist(gray_ref)
    gray_amostra = cv2.equalizeHist(gray_amostra)

    warp_matrix = np.eye(2, 3, dtype=np.float32)
    criterio = (
        cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT,
        80,
        1e-5,
    )

    try:
        coeficiente, warp_matrix = cv2.findTransformECC(
            gray_ref,
            gray_amostra,
            warp_matrix,
            cv2.MOTION_AFFINE,
            criterio,
            None,
            5,
        )
    except cv2.error:
        return None

    altura, largura = referencia.shape[:2]
    alinhada = cv2.warpAffine(
        amostra,
        warp_matrix,
        (largura, altura),
        flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
        borderMode=cv2.BORDER_REPLICATE,
    )
    score = round(max(0.0, min(100.0, float(coeficiente) * 100.0)), 2)
    status = "BOM" if score >= 92 else "PARCIAL" if score >= 72 else "FALHOU"
    return Alinhamento(
        imagem=alinhada,
        status=status,
        score=score,
        metodo="ECC",
        mensagem=f"ECC: correlacao {score:.2f}.",
    )


def alinhar_amostra(
    referencia: np.ndarray,
    amostra: np.ndarray,
    metodo: str = "AUTO",
) -> Alinhamento:
    amostra_ajustada = cv2.resize(
        amostra,
        (referencia.shape[1], referencia.shape[0]),
        interpolation=cv2.INTER_AREA,
    )

    metodo = (metodo or "AUTO").upper()
    if metodo in {"AUTO", "AKAZE/ORB", "FEATURES"}:
        alinhamento = _alinhar_por_features(referencia, amostra_ajustada)
        if alinhamento is not None:
            return alinhamento

    if metodo in {"AUTO", "ECC"}:
        alinhamento = _alinhar_por_ecc(referencia, amostra_ajustada)
        if alinhamento is not None and alinhamento.status != "FALHOU":
            return alinhamento

    return Alinhamento(
        imagem=amostra_ajustada,
        status="FALHOU",
        score=0.0,
        metodo="REDIMENSIONAMENTO",
        mensagem="Nao foi possivel estimar alinhamento geometrico confiavel.",
    )


def _normalizar_mapa(mapa: np.ndarray) -> np.ndarray:
    mapa_float = mapa.astype(np.float32)
    minimo = float(np.min(mapa_float))
    maximo = float(np.max(mapa_float))
    if maximo - minimo < 1e-6:
        return np.zeros_like(mapa, dtype=np.uint8)
    return np.clip((mapa_float - minimo) * (255.0 / (maximo - minimo)), 0, 255).astype(np.uint8)


def _mapas_multicanal(referencia: np.ndarray, amostra: np.ndarray) -> dict[str, np.ndarray]:
    gray_ref = cv2.cvtColor(referencia, cv2.COLOR_BGR2GRAY)
    gray_amostra = cv2.cvtColor(amostra, cv2.COLOR_BGR2GRAY)

    diff_gray = cv2.absdiff(gray_ref, gray_amostra)

    lab_ref = cv2.cvtColor(referencia, cv2.COLOR_BGR2LAB)
    lab_amostra = cv2.cvtColor(amostra, cv2.COLOR_BGR2LAB)
    lab_delta = cv2.absdiff(lab_ref, lab_amostra).astype(np.float32)
    diff_lab = np.sqrt(
        0.50 * lab_delta[:, :, 0] ** 2
        + 0.25 * lab_delta[:, :, 1] ** 2
        + 0.25 * lab_delta[:, :, 2] ** 2
    )
    diff_lab = np.clip(diff_lab, 0, 255).astype(np.uint8)

    hsv_ref = cv2.cvtColor(referencia, cv2.COLOR_BGR2HSV)
    hsv_amostra = cv2.cvtColor(amostra, cv2.COLOR_BGR2HSV)
    hue_ref = hsv_ref[:, :, 0].astype(np.int16)
    hue_amostra = hsv_amostra[:, :, 0].astype(np.int16)
    diff_hue = np.minimum(np.abs(hue_ref - hue_amostra), 180 - np.abs(hue_ref - hue_amostra))
    diff_sat = cv2.absdiff(hsv_ref[:, :, 1], hsv_amostra[:, :, 1]).astype(np.float32)
    diff_val = cv2.absdiff(hsv_ref[:, :, 2], hsv_amostra[:, :, 2]).astype(np.float32)
    diff_hsv = np.clip(0.40 * diff_sat + 0.35 * diff_val + 0.25 * diff_hue * 2.0, 0, 255).astype(np.uint8)

    blur_ref = cv2.GaussianBlur(gray_ref, (3, 3), 0)
    blur_amostra = cv2.GaussianBlur(gray_amostra, (3, 3), 0)
    edges_ref = cv2.Canny(blur_ref, 45, 135)
    edges_amostra = cv2.Canny(blur_amostra, 45, 135)
    edges_ref = cv2.dilate(edges_ref, np.ones((2, 2), dtype=np.uint8), iterations=1)
    edges_amostra = cv2.dilate(edges_amostra, np.ones((2, 2), dtype=np.uint8), iterations=1)
    diff_edges = cv2.absdiff(edges_ref, edges_amostra)

    sobel_ref_x = cv2.Sobel(gray_ref, cv2.CV_32F, 1, 0, ksize=3)
    sobel_ref_y = cv2.Sobel(gray_ref, cv2.CV_32F, 0, 1, ksize=3)
    sobel_amostra_x = cv2.Sobel(gray_amostra, cv2.CV_32F, 1, 0, ksize=3)
    sobel_amostra_y = cv2.Sobel(gray_amostra, cv2.CV_32F, 0, 1, ksize=3)
    sobel_ref = cv2.magnitude(sobel_ref_x, sobel_ref_y)
    sobel_amostra = cv2.magnitude(sobel_amostra_x, sobel_amostra_y)
    diff_sobel = _normalizar_mapa(np.abs(sobel_ref - sobel_amostra))
    diff_edges = cv2.max(diff_edges, diff_sobel)

    local_ref = cv2.GaussianBlur(gray_ref, (9, 9), 0)
    local_amostra = cv2.GaussianBlur(gray_amostra, (9, 9), 0)
    diff_estrutura = cv2.absdiff(local_ref, local_amostra)

    return {
        "diff_gray": diff_gray,
        "diff_lab": diff_lab,
        "diff_hsv": diff_hsv,
        "diff_edges": diff_edges,
        "diff_estrutura": diff_estrutura,
        "gray_ref": gray_ref,
        "gray_amostra": gray_amostra,
    }


def detectar_tracos_finos(
    referencia: np.ndarray,
    amostra: np.ndarray,
    mapas: dict[str, np.ndarray],
    config: dict[str, Any],
) -> np.ndarray:
    gray_ref = mapas["gray_ref"]
    gray_amostra = mapas["gray_amostra"]
    limiar = max(16, int(config["limiar_intensidade"]) + 3)

    escureceu = cv2.subtract(gray_ref, gray_amostra)
    clareou = cv2.subtract(gray_amostra, gray_ref)
    _, mascara_escura = cv2.threshold(escureceu, limiar, 255, cv2.THRESH_BINARY)
    _, mascara_clara = cv2.threshold(clareou, limiar + 4, 255, cv2.THRESH_BINARY)

    kernel_blackhat = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9))
    blackhat_ref = cv2.morphologyEx(gray_ref, cv2.MORPH_BLACKHAT, kernel_blackhat)
    blackhat_amostra = cv2.morphologyEx(gray_amostra, cv2.MORPH_BLACKHAT, kernel_blackhat)
    diff_blackhat = cv2.subtract(blackhat_amostra, blackhat_ref)
    _, mascara_blackhat = cv2.threshold(diff_blackhat, max(8, limiar - 4), 255, cv2.THRESH_BINARY)

    adapt_ref = cv2.adaptiveThreshold(
        gray_ref,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        31,
        9,
    )
    adapt_amostra = cv2.adaptiveThreshold(
        gray_amostra,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        31,
        9,
    )
    mascara_adaptativa = cv2.subtract(adapt_amostra, adapt_ref)

    mascara_diferenca_local = cv2.threshold(
        mapas["diff_gray"],
        max(12, int(config["limiar_intensidade"])),
        255,
        cv2.THRESH_BINARY,
    )[1]

    mascara = cv2.bitwise_or(mascara_escura, mascara_clara)
    mascara = cv2.bitwise_or(mascara, mascara_blackhat)
    mascara = cv2.bitwise_or(mascara, cv2.bitwise_and(mascara_adaptativa, mascara_diferenca_local))

    blur_ref = cv2.GaussianBlur(gray_ref, (3, 3), 0)
    blur_amostra = cv2.GaussianBlur(gray_amostra, (3, 3), 0)
    edges_ref = cv2.Canny(blur_ref, 45, 135)
    edges_amostra = cv2.Canny(blur_amostra, 45, 135)
    kernel_guarda = np.ones((5, 5), dtype=np.uint8)
    bordas_ref_guardadas = cv2.dilate(edges_ref, kernel_guarda, iterations=1)
    bordas_amostra_guardadas = cv2.dilate(edges_amostra, kernel_guarda, iterations=1)
    bordas_novas = cv2.bitwise_and(edges_amostra, cv2.bitwise_not(bordas_ref_guardadas))
    bordas_ausentes = cv2.bitwise_and(edges_ref, cv2.bitwise_not(bordas_amostra_guardadas))
    bordas_reais = cv2.bitwise_or(bordas_novas, bordas_ausentes)
    bordas_reais = cv2.dilate(bordas_reais, np.ones((2, 2), dtype=np.uint8), iterations=1)
    mascara = cv2.bitwise_and(mascara, bordas_reais)

    kernel_h = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 1))
    kernel_v = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 5))
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_CLOSE, kernel_h, iterations=1)
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_CLOSE, kernel_v, iterations=1)

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mascara, 8)
    filtrada = np.zeros_like(mascara)
    total = mascara.shape[0] * mascara.shape[1]
    area_minima = int(config["area_minima_traco"])

    for rotulo in range(1, num_labels):
        x, y, largura, altura, area = stats[rotulo]
        if area < area_minima:
            continue
        area_pct = area / total
        aspecto = max(largura / max(altura, 1), altura / max(largura, 1))
        recorte = mapas["diff_edges"][y : y + altura, x : x + largura]
        densidade_borda = float(np.count_nonzero(recorte) / max(largura * altura, 1))

        if area_pct > 0.04 and aspecto < 4.0 and densidade_borda < 0.08:
            continue

        maior_dimensao = max(largura, altura)
        if (aspecto >= 1.8 and maior_dimensao >= 6) or (
            densidade_borda >= 0.12 and maior_dimensao >= 10
        ):
            filtrada[labels == rotulo] = 255

    barcode_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (13, 3))
    barras = cv2.morphologyEx(mascara_escura, cv2.MORPH_CLOSE, barcode_kernel, iterations=1)
    barras = cv2.bitwise_and(barras, cv2.threshold(mapas["diff_edges"], 10, 255, cv2.THRESH_BINARY)[1])
    combinada = cv2.bitwise_or(filtrada, barras)

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(combinada, 8)
    final = np.zeros_like(combinada)
    for rotulo in range(1, num_labels):
        x, y, largura, altura, area = stats[rotulo]
        if area < area_minima:
            continue
        maior_dimensao = max(largura, altura)
        aspecto = max(largura / max(altura, 1), altura / max(largura, 1))
        if maior_dimensao >= 10 or aspecto >= 2.0:
            final[labels == rotulo] = 255

    return final


def _fundir_mascaras(
    mapas: dict[str, np.ndarray],
    mascara_tracos: np.ndarray,
    config: dict[str, Any],
) -> tuple[np.ndarray, np.ndarray]:
    intensidade = mapas["diff_gray"].astype(np.float32)
    cor = cv2.max(mapas["diff_lab"], mapas["diff_hsv"]).astype(np.float32)
    borda = mapas["diff_edges"].astype(np.float32)
    estrutura = mapas["diff_estrutura"].astype(np.float32)

    score = (
        float(config["peso_intensidade"]) * intensidade
        + float(config["peso_cor"]) * cor
        + float(config["peso_borda"]) * borda
        + float(config["peso_estrutura"]) * estrutura
    )
    score = np.clip(score, 0, 255).astype(np.uint8)

    mascara_score = cv2.threshold(score, int(config["limiar_score"]), 255, cv2.THRESH_BINARY)[1]
    mascara_intensidade = cv2.threshold(
        mapas["diff_gray"],
        int(config["limiar_intensidade"]),
        255,
        cv2.THRESH_BINARY,
    )[1]
    mascara_cor = cv2.threshold(
        cv2.max(mapas["diff_lab"], mapas["diff_hsv"]),
        int(config["limiar_cor"]),
        255,
        cv2.THRESH_BINARY,
    )[1]
    mascara_borda = cv2.threshold(
        mapas["diff_edges"],
        int(config["limiar_borda"]),
        255,
        cv2.THRESH_BINARY,
    )[1]
    mascara_estrutura = cv2.threshold(
        mapas["diff_estrutura"],
        int(config["limiar_estrutura"]),
        255,
        cv2.THRESH_BINARY,
    )[1]

    evidencia_visual = cv2.bitwise_or(mascara_intensidade, mascara_cor)
    evidencia_visual = cv2.bitwise_or(evidencia_visual, mascara_estrutura)
    mascara_score = cv2.bitwise_and(
        mascara_score,
        cv2.bitwise_or(evidencia_visual, mascara_tracos),
    )
    mascara_borda = cv2.bitwise_and(mascara_borda, evidencia_visual)

    mascara = cv2.bitwise_or(mascara_score, cv2.bitwise_and(mascara_intensidade, mascara_estrutura))
    mascara = cv2.bitwise_or(mascara, cv2.bitwise_and(mascara_cor, mascara_intensidade))
    mascara = cv2.bitwise_or(mascara, mascara_borda)
    mascara = cv2.bitwise_or(mascara, mascara_tracos)

    kernel_tamanho = max(1, int(config["kernel_morfologico"]))
    kernel = np.ones((kernel_tamanho, kernel_tamanho), dtype=np.uint8)
    if int(config["iteracoes_fechamento"]) > 0:
        mascara = cv2.morphologyEx(
            mascara,
            cv2.MORPH_CLOSE,
            kernel,
            iterations=int(config["iteracoes_fechamento"]),
        )
    if int(config["iteracoes_abertura"]) > 0:
        mascara = cv2.morphologyEx(
            mascara,
            cv2.MORPH_OPEN,
            kernel,
            iterations=int(config["iteracoes_abertura"]),
        )

    mascara_filtrada = _filtrar_componentes(mascara, mascara_tracos, config)
    return mascara_filtrada, score


def _filtrar_componentes(
    mascara: np.ndarray,
    mascara_tracos: np.ndarray,
    config: dict[str, Any],
) -> np.ndarray:
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mascara, 8)
    filtrada = np.zeros_like(mascara)
    area_minima = int(config["area_minima"])
    area_minima_traco = int(config["area_minima_traco"])

    for rotulo in range(1, num_labels):
        area = int(stats[rotulo, cv2.CC_STAT_AREA])
        componente = labels == rotulo
        sobrepoe_traco = np.count_nonzero(mascara_tracos[componente]) > 0
        if area >= area_minima or (sobrepoe_traco and area >= area_minima_traco):
            filtrada[componente] = 255

    return filtrada


def _tipo_regiao(
    area: int,
    area_pct: float,
    largura: int,
    altura: int,
    fill_ratio: float,
    diff_intensidade: float,
    diff_cor: float,
    densidade_borda: float,
    razao_aspecto: float,
    sobreposicao_traco: float,
    delta_medio: float,
    delta_pos_ratio: float,
    delta_neg_ratio: float,
    config: dict[str, Any],
) -> tuple[str, str]:
    mudanca_dupla = delta_pos_ratio >= 0.16 and delta_neg_ratio >= 0.16
    mudanca_unidirecional = delta_pos_ratio >= 0.82 or delta_neg_ratio >= 0.82
    diferenca_forte = (
        diff_intensidade >= int(config["limiar_intensidade"]) + 24
        or diff_cor >= int(config["limiar_cor"]) + 24
    )
    diferenca_de_traco = diff_intensidade >= int(config["limiar_intensidade"]) + 8
    diferenca_baixa = (
        diff_intensidade <= int(config["limiar_intensidade"]) + 20
        and diff_cor <= int(config["limiar_cor"]) + 18
    )

    if (
        mudanca_dupla
        and diferenca_forte
        and area_pct >= 0.05
        and densidade_borda >= 0.15
        and fill_ratio <= 0.78
    ):
        return "Deslocamento / registro", "ALTA" if area_pct >= 0.08 else "MEDIA"

    if (
        mudanca_unidirecional
        and area_pct >= 0.01
        and diff_intensidade <= int(config["limiar_intensidade"]) + 12
        and diff_cor <= int(config["limiar_cor"]) + 12
    ):
        return "Variação de iluminação", "BAIXA"

    evidencia_de_traco = (
        fill_ratio <= 0.52
        or razao_aspecto >= 1.8
        or area <= int(config["area_minima"]) * 3
    )
    if (sobreposicao_traco >= 0.18 and evidencia_de_traco and diferenca_de_traco) or (
        area <= int(config["area_minima"]) * 3
        and diferenca_de_traco
        and (densidade_borda >= 0.11 or razao_aspecto >= 2.2)
    ):
        return "Traço fino / escrita / código", "ALTA"

    if diferenca_baixa and area_pct >= 0.01:
        return "Variação de iluminação", "BAIXA"

    if area_pct >= 8.0 and diff_intensidade < 22 and densidade_borda < 0.07:
        return "Variação de iluminação", "BAIXA"

    if area <= int(config["area_minima"]) * 4 and diff_intensidade <= int(config["limiar_intensidade"]) + 16:
        return "Ruído pequeno", "BAIXA"

    if (
        mudanca_dupla
        and diferenca_forte
        and densidade_borda >= 0.18
        and fill_ratio <= 0.65
        and area >= int(config["area_minima"])
    ):
        return "Deslocamento / registro", "ALTA" if area_pct >= 0.08 else "MEDIA"

    if (
        area >= int(config["area_minima"])
        and fill_ratio >= 0.22
        and (
            diff_intensidade >= int(config["limiar_intensidade"]) + 10
            or diff_cor >= int(config["limiar_cor"]) + 10
        )
        and abs(delta_medio) >= 6
    ):
        return "Objeto adicionado/removido", "ALTA" if area_pct >= 0.02 else "MEDIA"

    if diff_cor >= int(config["limiar_cor"]) or diff_intensidade >= int(config["limiar_intensidade"]):
        return "Mancha / variação de impressão", "MEDIA"

    return "Ruído pequeno", "BAIXA"


def classificar_regioes(
    mascara_final: np.ndarray,
    mascara_tracos: np.ndarray,
    mapas: dict[str, np.ndarray],
    config: dict[str, Any],
) -> list[dict[str, Any]]:
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mascara_final, 8)
    regioes: list[dict[str, Any]] = []
    total = mascara_final.shape[0] * mascara_final.shape[1]
    delta_gray = mapas["gray_amostra"].astype(np.int16) - mapas["gray_ref"].astype(np.int16)
    diff_cor_total = cv2.max(mapas["diff_lab"], mapas["diff_hsv"])

    for rotulo in range(1, num_labels):
        x, y, largura, altura, area = [int(v) for v in stats[rotulo]]
        if area <= 0:
            continue

        mascara_regiao = (labels == rotulo).astype(np.uint8) * 255
        recorte = np.s_[y : y + altura, x : x + largura]
        fill_ratio = area / max(largura * altura, 1)
        area_pct = area * 100.0 / total
        diff_intensidade = float(cv2.mean(mapas["diff_gray"], mask=mascara_regiao)[0])
        diff_cor = float(cv2.mean(diff_cor_total, mask=mascara_regiao)[0])
        delta_medio = float(cv2.mean(delta_gray.astype(np.float32), mask=mascara_regiao)[0])
        delta_valores = delta_gray[labels == rotulo]
        limiar_delta = max(6, int(config["limiar_intensidade"]) // 2)
        delta_pos_ratio = float(np.mean(delta_valores >= limiar_delta))
        delta_neg_ratio = float(np.mean(delta_valores <= -limiar_delta))
        borda_regiao = cv2.bitwise_and(mapas["diff_edges"][recorte], mascara_regiao[recorte])
        densidade_borda = float(np.count_nonzero(borda_regiao) / max(area, 1))
        razao_aspecto = max(largura / max(altura, 1), altura / max(largura, 1))
        traco_overlap = float(
            np.count_nonzero(cv2.bitwise_and(mascara_tracos, mascara_regiao)) / max(area, 1)
        )

        tipo, criticidade = _tipo_regiao(
            area=area,
            area_pct=area_pct,
            largura=largura,
            altura=altura,
            fill_ratio=fill_ratio,
            diff_intensidade=diff_intensidade,
            diff_cor=diff_cor,
            densidade_borda=densidade_borda,
            razao_aspecto=razao_aspecto,
            sobreposicao_traco=traco_overlap,
            delta_medio=delta_medio,
            delta_pos_ratio=delta_pos_ratio,
            delta_neg_ratio=delta_neg_ratio,
            config=config,
        )

        regioes.append(
            {
                "id": len(regioes) + 1,
                "area_pixels": int(area),
                "bbox": (x, y, largura, altura),
                "percentual_imagem": round(area_pct, 4),
                "intensidade_media_diferenca": round(diff_intensidade, 2),
                "diferenca_cor_media": round(diff_cor, 2),
                "densidade_borda": round(densidade_borda, 4),
                "razao_largura_altura": round(largura / max(altura, 1), 3),
                "razao_aspecto": round(razao_aspecto, 3),
                "tipo_provavel": tipo,
                "criticidade": criticidade,
                "delta_luminosidade_medio": round(delta_medio, 2),
                "delta_positivo_ratio": round(delta_pos_ratio, 4),
                "delta_negativo_ratio": round(delta_neg_ratio, 4),
            }
        )

    regioes.sort(
        key=lambda regiao: (
            {"ALTA": 3, "MEDIA": 2, "BAIXA": 1}.get(regiao["criticidade"], 0),
            regiao["area_pixels"],
        ),
        reverse=True,
    )
    for indice, regiao in enumerate(regioes, start=1):
        regiao["id"] = indice
    return regioes


def _classificar_resultado(
    percentual: float,
    regioes: list[dict[str, Any]],
    qualidade_captura: dict[str, Any],
    alinhamento: Alinhamento,
    config: dict[str, Any],
) -> tuple[str, str, list[str]]:
    avisos: list[str] = []
    regioes_altas = [r for r in regioes if r["criticidade"] == "ALTA"]
    regioes_criticas = [r for r in regioes if r["tipo_provavel"] in TIPOS_CRITICOS]
    tracos = [r for r in regioes if r["tipo_provavel"] == "Traço fino / escrita / código"]
    objetos = [r for r in regioes if r["tipo_provavel"] == "Objeto adicionado/removido"]
    deslocamentos = [r for r in regioes if r["tipo_provavel"] == "Deslocamento / registro"]
    regioes_operacionais = [
        r
        for r in regioes
        if r["tipo_provavel"] not in {"Variação de iluminação", "Ruído pequeno"}
    ]

    if alinhamento.status == "FALHOU":
        avisos.append("Foto desalinhada. Reposicione a amostra no gabarito e tire nova foto.")
    elif alinhamento.status == "PARCIAL":
        avisos.append("Alinhamento parcial. Confirme se a amostra esta bem posicionada.")

    if qualidade_captura["status"] == "REFAZER FOTO":
        avisos.append("Qualidade da captura baixa. O resultado pode perder confiabilidade.")

    limite_falha = float(config["limite_falha"])
    existe_alta_operacional = any(r["criticidade"] == "ALTA" for r in regioes_operacionais)
    percentual_critico = bool(regioes_operacionais) and (
        (percentual >= limite_falha and existe_alta_operacional)
        or percentual >= limite_falha * 3.0
    )

    if tracos or objetos or len(regioes_altas) >= 2 or percentual_critico:
        status = "POSSÍVEL FALHA"
    elif deslocamentos and percentual >= float(config["limite_aprovacao"]):
        status = "POSSÍVEL FALHA"
    elif (
        alinhamento.status != "BOM"
        or qualidade_captura["status"] != "BOA"
        or percentual > float(config["limite_aprovacao"])
        or len(regioes_criticas) > 0
    ):
        status = "REAVALIAR"
    else:
        status = "APROVADO"

    if alinhamento.status == "FALHOU":
        orientacao = "Repetir foto"
    elif status == "APROVADO":
        orientacao = "Liberar amostra"
    elif status == "REAVALIAR":
        orientacao = "Chamar qualidade" if regioes else "Repetir foto"
    elif tracos:
        orientacao = "Chamar qualidade e verificar escrita, riscos ou codigo de barras"
    elif deslocamentos:
        orientacao = "Verificar cliche/tinta/registro/pressao"
    elif objetos:
        orientacao = "Chamar qualidade e verificar objeto adicionado ou removido"
    else:
        orientacao = "Verificar cliche/tinta/registro/pressao"

    return status, orientacao, avisos


def _rotulo_curto(tipo: str) -> str:
    if "Traço fino" in tipo:
        return "Traco fino"
    if "Objeto" in tipo:
        return "Objeto"
    if "Deslocamento" in tipo:
        return "Deslocamento"
    if "iluminação" in tipo or "iluminacao" in tipo:
        return "Iluminacao"
    if "Ruído" in tipo or "Ruido" in tipo:
        return "Ruido"
    return "Mancha"


def _cor_regiao(criticidade: str) -> tuple[int, int, int]:
    if criticidade == "ALTA":
        return (0, 0, 220)
    if criticidade == "MEDIA":
        return (0, 150, 255)
    return (220, 120, 0)


def criar_overlay_resultado(
    amostra_alinhada: np.ndarray,
    mascara_final: np.ndarray,
    regioes: list[dict[str, Any]],
) -> np.ndarray:
    resultado = amostra_alinhada.copy()
    camada = resultado.copy()
    camada[mascara_final > 0] = (0, 80, 255)
    resultado = cv2.addWeighted(camada, 0.25, resultado, 0.75, 0)

    for regiao in regioes[:14]:
        x, y, largura, altura = regiao["bbox"]
        cor = _cor_regiao(regiao["criticidade"])
        margem = 4
        pt1 = (max(0, x - margem), max(0, y - margem))
        pt2 = (
            min(resultado.shape[1] - 1, x + largura + margem),
            min(resultado.shape[0] - 1, y + altura + margem),
        )
        cv2.rectangle(resultado, pt1, pt2, cor, 2)

        texto = f'{regiao["id"]} {_rotulo_curto(regiao["tipo_provavel"])}'
        (texto_w, texto_h), _ = cv2.getTextSize(texto, cv2.FONT_HERSHEY_SIMPLEX, 0.48, 1)
        tx = pt1[0]
        ty = max(18, pt1[1] - 6)
        cv2.rectangle(
            resultado,
            (tx, ty - texto_h - 7),
            (min(resultado.shape[1] - 1, tx + texto_w + 8), ty + 3),
            cor,
            cv2.FILLED,
        )
        cv2.putText(
            resultado,
            texto,
            (tx + 4, ty - 3),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )

    return resultado


def _criar_mapa_calor(score: np.ndarray) -> np.ndarray:
    score_norm = _normalizar_mapa(score)
    heatmap = cv2.applyColorMap(score_norm, cv2.COLORMAP_JET)
    return heatmap


def _criar_legenda_visual() -> np.ndarray:
    legenda = np.full((128, 520, 3), 255, dtype=np.uint8)
    itens = [
        ((0, 0, 220), "Alta criticidade"),
        ((0, 150, 255), "Media criticidade"),
        ((220, 120, 0), "Baixa criticidade"),
    ]
    cv2.putText(legenda, "Legenda", (18, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (20, 20, 20), 2)
    for idx, (cor, texto) in enumerate(itens):
        y = 52 + idx * 26
        cv2.rectangle(legenda, (20, y - 14), (44, y + 6), cor, cv2.FILLED)
        cv2.putText(legenda, texto, (56, y + 2), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (35, 35, 35), 1)
    cv2.putText(
        legenda,
        "Mascara laranja = diferenca encontrada",
        (250, 88),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.44,
        (60, 60, 60),
        1,
    )
    return legenda


def executar_inspecao_v3(
    imagem_padrao: np.ndarray,
    imagem_amostra: np.ndarray,
    perfil_sensibilidade: str = "Rigorosa",
    configuracoes_avancadas: dict[str, Any] | None = None,
    metodo_alinhamento: str = "AUTO",
    largura_processamento: int = 1000,
) -> dict[str, Any]:
    """Executa a inspeção visual V3 com foco em pequenos defeitos de impressão."""

    try:
        padrao = _validar_imagem(imagem_padrao, "Amostra padrao")
        amostra = _validar_imagem(imagem_amostra, "Amostra coletada")
    except ValueError as exc:
        return _resultado_erro(str(exc))

    perfil, config = _perfil_configuracao(perfil_sensibilidade, configuracoes_avancadas)

    padrao_red = _redimensionar_controlado(padrao, max_largura=largura_processamento)
    amostra_red = _redimensionar_controlado(amostra, largura_alvo=padrao_red.shape[1])
    amostra_red = cv2.resize(amostra_red, (padrao_red.shape[1], padrao_red.shape[0]), interpolation=cv2.INTER_AREA)

    qualidade_padrao = avaliar_qualidade_captura(padrao_red)
    qualidade_amostra = avaliar_qualidade_captura(amostra_red)

    padrao_corrigido = corrigir_iluminacao(padrao_red)
    amostra_corrigida = corrigir_iluminacao(amostra_red)

    alinhamento = alinhar_amostra(padrao_corrigido, amostra_corrigida, metodo_alinhamento)
    amostra_alinhada = alinhamento.imagem

    mapas = _mapas_multicanal(padrao_corrigido, amostra_alinhada)
    mascara_tracos = detectar_tracos_finos(padrao_corrigido, amostra_alinhada, mapas, config)
    mascara_final, score = _fundir_mascaras(mapas, mascara_tracos, config)
    regioes = classificar_regioes(mascara_final, mascara_tracos, mapas, config)

    percentual = float(cv2.countNonZero(mascara_final) * 100.0 / mascara_final.size)
    tracos_finos = sum(1 for r in regioes if r["tipo_provavel"] == "Traço fino / escrita / código")
    qualidade_geral = dict(qualidade_amostra)
    if qualidade_padrao["status"] == "REFAZER FOTO":
        qualidade_geral["status"] = "REFAZER FOTO"
    elif qualidade_geral["status"] == "BOA" and qualidade_padrao["status"] == "ACEITÁVEL":
        qualidade_geral["status"] = "ACEITÁVEL"
    qualidade_geral["referencia"] = qualidade_padrao
    qualidade_geral["amostra"] = qualidade_amostra

    status, orientacao, avisos = _classificar_resultado(
        percentual,
        regioes,
        qualidade_geral,
        alinhamento,
        config,
    )
    avisos.insert(0, alinhamento.mensagem)

    mapa_calor = _criar_mapa_calor(score)
    resultado_marcado = criar_overlay_resultado(amostra_alinhada, mascara_final, regioes)
    legenda = _criar_legenda_visual()

    resultado = {
        "status": status,
        "status_inspecao": status,
        "orientacao_operacional": orientacao,
        "percentual": round(percentual, 4),
        "percentual_inconsistencia": round(percentual, 4),
        "quantidade_regioes": len(regioes),
        "quantidade_inconsistencias": len(regioes),
        "tracos_finos_detectados": int(tracos_finos),
        "qualidade_iluminacao": qualidade_geral["iluminacao"],
        "qualidade_captura": qualidade_geral,
        "alinhamento_status": alinhamento.status,
        "score_alinhamento": alinhamento.score,
        "metodo_alinhamento": alinhamento.metodo,
        "imagem_alinhada": amostra_alinhada,
        "mapa_calor_diferencas": mapa_calor,
        "mascara_final": mascara_final,
        "resultado_marcado": resultado_marcado,
        "legenda_visual": legenda,
        "amostra_padrao": padrao_corrigido,
        "amostra_maquina": amostra_alinhada,
        "amostra_padrao_original": padrao_red,
        "amostra_maquina_original": amostra_red,
        "mascara": mascara_final,
        "resultado_circulado": resultado_marcado,
        "regioes": regioes,
        "avisos": avisos,
        "perfil_sensibilidade": perfil,
        "configuracao": config,
        "mapas": {
            "diff_gray": mapas["diff_gray"],
            "diff_lab": mapas["diff_lab"],
            "diff_hsv": mapas["diff_hsv"],
            "diff_edges": mapas["diff_edges"],
            "diff_estrutura": mapas["diff_estrutura"],
            "score": score,
            "mascara_tracos": mascara_tracos,
        },
    }
    return resultado
