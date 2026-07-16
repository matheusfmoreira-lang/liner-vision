from __future__ import annotations

from pathlib import Path
import sys

import cv2
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.processamento_v3 import executar_inspecao_v3

RESULTADOS_DIR = ROOT / "resultados"
CSV_SAIDA = RESULTADOS_DIR / "avaliacao_pipeline_v3.csv"


def criar_imagem_base() -> np.ndarray:
    imagem = np.full((520, 760, 3), (238, 239, 235), dtype=np.uint8)
    cv2.rectangle(imagem, (44, 42), (716, 478), (250, 250, 247), 2)
    cv2.rectangle(imagem, (82, 92), (310, 170), (42, 104, 183), -1)
    cv2.rectangle(imagem, (330, 92), (660, 132), (40, 165, 90), -1)
    cv2.rectangle(imagem, (120, 220), (255, 285), (190, 80, 48), -1)
    cv2.circle(imagem, (520, 265), 44, (62, 75, 190), -1)
    cv2.putText(imagem, "LINER", (104, 145), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3, cv2.LINE_AA)
    cv2.putText(imagem, "OP 12345", (350, 121), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(imagem, "AMOSTRA PADRAO", (112, 365), cv2.FONT_HERSHEY_SIMPLEX, 0.78, (70, 70, 70), 2, cv2.LINE_AA)
    for ponto in [(62, 62), (698, 62), (62, 458), (698, 458)]:
        cv2.circle(imagem, ponto, 12, (25, 25, 25), -1)
        cv2.circle(imagem, ponto, 6, (245, 245, 245), -1)
    return imagem


def montar_casos() -> list[tuple[str, str, np.ndarray, np.ndarray]]:
    base = criar_imagem_base()
    casos: list[tuple[str, str, np.ndarray, np.ndarray]] = []

    amostra = base.copy()
    cv2.rectangle(amostra, (590, 175), (625, 207), (210, 218, 226), -1)
    cv2.rectangle(amostra, (590, 175), (625, 207), (55, 55, 55), 1)
    casos.append(("papel_adicionado", "POSSÍVEL FALHA", base, amostra))

    base_removido = criar_imagem_base()
    cv2.rectangle(base_removido, (585, 310), (615, 338), (35, 35, 35), -1)
    amostra = base_removido.copy()
    cv2.rectangle(amostra, (585, 310), (615, 338), (250, 250, 247), -1)
    casos.append(("papel_removido", "POSSÍVEL FALHA", base_removido, amostra))

    amostra = base.copy()
    cv2.line(amostra, (365, 190), (505, 216), (10, 10, 10), 1, cv2.LINE_AA)
    casos.append(("traco_fino", "POSSÍVEL FALHA", base, amostra))

    amostra = base.copy()
    for i, espessura in enumerate([2, 1, 3, 1, 2, 4, 1, 2, 1, 3, 2]):
        x = 548 + i * 7
        cv2.rectangle(amostra, (x, 350), (x + espessura, 404), (5, 5, 5), -1)
    casos.append(("codigo_barras_sintetico", "POSSÍVEL FALHA", base, amostra))

    amostra = base.copy()
    cv2.rectangle(amostra, (120, 220), (255, 285), (250, 250, 247), -1)
    cv2.rectangle(amostra, (134, 225), (269, 290), (190, 80, 48), -1)
    casos.append(("deslocamento_leve", "REAVALIAR/POSSÍVEL FALHA", base, amostra))

    amostra = base.copy()
    cv2.circle(amostra, (520, 265), 44, (20, 145, 230), -1)
    casos.append(("variacao_cor", "REAVALIAR/POSSÍVEL FALHA", base, amostra))

    amostra = cv2.convertScaleAbs(base, alpha=1.0, beta=12)
    casos.append(("iluminacao_leve", "APROVADO/REAVALIAR", base, amostra))

    amostra = base.copy()
    ruido = np.random.default_rng(42).normal(0, 3, base.shape).astype(np.int16)
    amostra = np.clip(amostra.astype(np.int16) + ruido, 0, 255).astype(np.uint8)
    casos.append(("ruido_leve", "APROVADO/REAVALIAR", base, amostra))

    matriz = cv2.getRotationMatrix2D((base.shape[1] / 2, base.shape[0] / 2), 1.2, 1.0)
    amostra = cv2.warpAffine(base, matriz, (base.shape[1], base.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    casos.append(("rotacao_pequena", "APROVADO/REAVALIAR/POSSÍVEL FALHA", base, amostra))

    return casos


def aprovado_no_teste(esperado: str, obtido: str, regioes: int, tracos: int) -> str:
    if "/" in esperado:
        return "sim" if obtido in set(esperado.split("/")) else "nao"
    if esperado == "POSSÍVEL FALHA":
        return "sim" if obtido == esperado and (regioes > 0 or tracos > 0) else "nao"
    return "sim" if obtido == esperado else "nao"


def main() -> None:
    RESULTADOS_DIR.mkdir(exist_ok=True)
    linhas = []
    for caso, esperado, referencia, amostra in montar_casos():
        resultado = executar_inspecao_v3(
            referencia,
            amostra,
            perfil_sensibilidade="Engenharia/Teste",
        )
        linhas.append(
            {
                "caso": caso,
                "esperado": esperado,
                "status_obtido": resultado["status"],
                "quantidade_regioes": resultado["quantidade_regioes"],
                "percentual": resultado["percentual"],
                "tracos_finos_detectados": resultado["tracos_finos_detectados"],
                "qualidade_captura": resultado["qualidade_captura"]["status"],
                "alinhamento": resultado["alinhamento_status"],
                "aprovado_no_teste": aprovado_no_teste(
                    esperado,
                    resultado["status"],
                    resultado["quantidade_regioes"],
                    resultado["tracos_finos_detectados"],
                ),
            }
        )

    df = pd.DataFrame(linhas)
    df.to_csv(CSV_SAIDA, index=False, encoding="utf-8-sig")
    print(df.to_string(index=False))
    print(f"\nCSV salvo em: {CSV_SAIDA}")


if __name__ == "__main__":
    main()
