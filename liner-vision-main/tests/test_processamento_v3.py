import cv2
import numpy as np

from src.processamento_v3 import executar_inspecao_v3


def criar_imagem_base():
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


def executar(base, amostra):
    return executar_inspecao_v3(base, amostra, perfil_sensibilidade="Engenharia/Teste")


def tipos(resultado):
    return {regiao["tipo_provavel"] for regiao in resultado["regioes"]}


def test_detecta_objeto_adicionado_pequeno():
    base = criar_imagem_base()
    amostra = base.copy()
    cv2.rectangle(amostra, (590, 175), (625, 207), (210, 218, 226), -1)
    cv2.rectangle(amostra, (590, 175), (625, 207), (55, 55, 55), 1)

    resultado = executar(base, amostra)

    assert resultado["quantidade_regioes"] >= 1
    assert resultado["status"] == "POSSÍVEL FALHA"
    assert "Objeto adicionado/removido" in tipos(resultado)


def test_detecta_objeto_removido_pequeno():
    base = criar_imagem_base()
    cv2.rectangle(base, (585, 310), (615, 338), (35, 35, 35), -1)
    amostra = base.copy()
    cv2.rectangle(amostra, (585, 310), (615, 338), (250, 250, 247), -1)

    resultado = executar(base, amostra)

    assert resultado["quantidade_regioes"] >= 1
    assert resultado["status"] == "POSSÍVEL FALHA"
    assert "Objeto adicionado/removido" in tipos(resultado)


def test_detecta_traco_fino_manual():
    base = criar_imagem_base()
    amostra = base.copy()
    cv2.line(amostra, (365, 190), (505, 216), (10, 10, 10), 1, cv2.LINE_AA)

    resultado = executar(base, amostra)

    assert resultado["tracos_finos_detectados"] >= 1
    assert resultado["status"] == "POSSÍVEL FALHA"
    assert "Traço fino / escrita / código" in tipos(resultado)


def test_detecta_codigo_de_barras_sintetico():
    base = criar_imagem_base()
    amostra = base.copy()
    x0, y0 = 548, 350
    for i, espessura in enumerate([2, 1, 3, 1, 2, 4, 1, 2, 1, 3, 2]):
        x = x0 + i * 7
        cv2.rectangle(amostra, (x, y0), (x + espessura, y0 + 54), (5, 5, 5), -1)

    resultado = executar(base, amostra)

    assert resultado["tracos_finos_detectados"] >= 1
    assert resultado["status"] == "POSSÍVEL FALHA"
    assert "Traço fino / escrita / código" in tipos(resultado)


def test_detecta_deslocamento_de_elemento_impresso():
    base = criar_imagem_base()
    amostra = base.copy()
    cv2.rectangle(amostra, (120, 220), (255, 285), (250, 250, 247), -1)
    cv2.rectangle(amostra, (134, 225), (269, 290), (190, 80, 48), -1)

    resultado = executar(base, amostra)

    assert resultado["quantidade_regioes"] >= 1
    assert resultado["status"] in {"REAVALIAR", "POSSÍVEL FALHA"}
    assert {"Deslocamento / registro", "Objeto adicionado/removido"} & tipos(resultado)


def test_detecta_variacao_de_cor():
    base = criar_imagem_base()
    amostra = base.copy()
    cv2.circle(amostra, (520, 265), 44, (20, 145, 230), -1)

    resultado = executar(base, amostra)

    assert resultado["quantidade_regioes"] >= 1
    assert resultado["percentual"] > 0
    assert resultado["status"] in {"REAVALIAR", "POSSÍVEL FALHA"}


def test_nao_falha_com_tamanhos_diferentes_e_luz_leve():
    base = criar_imagem_base()
    amostra = cv2.convertScaleAbs(base, alpha=1.0, beta=12)
    amostra = cv2.resize(amostra, (900, 620), interpolation=cv2.INTER_CUBIC)

    resultado = executar(base, amostra)

    assert resultado["status"] in {"APROVADO", "REAVALIAR"}
    assert resultado["alinhamento_status"] in {"BOM", "PARCIAL", "FALHOU"}


def test_nao_explode_com_imagem_vazia():
    base = criar_imagem_base()

    resultado = executar(np.array([]), base)

    assert resultado["status"] == "REAVALIAR"
    assert resultado["qualidade_captura"]["status"] == "REFAZER FOTO"
    assert "erro" in resultado


def test_nao_explode_com_rotacao_pequena():
    base = criar_imagem_base()
    matriz = cv2.getRotationMatrix2D((base.shape[1] / 2, base.shape[0] / 2), 1.2, 1.0)
    amostra = cv2.warpAffine(base, matriz, (base.shape[1], base.shape[0]), borderMode=cv2.BORDER_REPLICATE)

    resultado = executar(base, amostra)

    assert resultado["status"] in {"APROVADO", "REAVALIAR", "POSSÍVEL FALHA"}
    assert resultado["mascara_final"].shape[:2] == resultado["amostra_padrao"].shape[:2]
