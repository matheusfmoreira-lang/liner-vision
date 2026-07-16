from io import BytesIO

import fitz
import numpy as np
import pytest
from PIL import Image

from src.pdf_utils import (
    ErroArquivoImagem,
    carregar_upload_como_imagem,
    contar_paginas_pdf,
    eh_pdf,
    renderizar_pdf_para_imagem,
)


class UploadMemoria(BytesIO):
    def __init__(self, dados: bytes, nome: str, tipo: str):
        super().__init__(dados)
        self.name = nome
        self.type = tipo

    def getvalue(self) -> bytes:
        return super().getvalue()


def criar_upload_png() -> UploadMemoria:
    imagem = Image.new("RGB", (48, 32), (12, 80, 140))
    buffer = BytesIO()
    imagem.save(buffer, format="PNG")
    return UploadMemoria(buffer.getvalue(), "amostra.png", "image/png")


def criar_pdf_memoria(quantidade_paginas: int = 1) -> bytes:
    documento = fitz.open()
    for indice in range(quantidade_paginas):
        pagina = documento.new_page(width=120, height=84)
        cor = (0.15 + indice * 0.18, 0.35, 0.75)
        pagina.draw_rect(fitz.Rect(12, 12, 72, 48), color=cor, fill=cor)
        pagina.insert_text((14, 68), f"pagina {indice + 1}", fontsize=12, color=(0, 0, 0))
    dados = documento.tobytes()
    documento.close()
    return dados


def criar_upload_pdf(quantidade_paginas: int = 1) -> UploadMemoria:
    return UploadMemoria(criar_pdf_memoria(quantidade_paginas), "arte.pdf", "application/pdf")


def test_upload_png_continua_funcionando():
    resultado = carregar_upload_como_imagem(criar_upload_png())

    assert resultado.mode == "RGB"
    assert resultado.size == (48, 32)
    assert np.asarray(resultado).shape == (32, 48, 3)


def test_pdf_simples_de_uma_pagina_converte_para_rgb():
    upload = criar_upload_pdf()

    assert eh_pdf(upload)
    assert contar_paginas_pdf(upload) == 1

    resultado = carregar_upload_como_imagem(upload)

    assert resultado.mode == "RGB"
    assert resultado.size[0] > 0
    assert resultado.size[1] > 0


def test_pdf_multiplas_paginas_renderiza_pagina_especifica():
    upload = criar_upload_pdf(quantidade_paginas=3)

    assert contar_paginas_pdf(upload) == 3

    pagina_2 = renderizar_pdf_para_imagem(upload, pagina=2, dpi=120)

    assert pagina_2.mode == "RGB"
    assert pagina_2.size[0] > 100
    assert pagina_2.size[1] > 80


def test_pdf_invalido_gera_erro_amigavel():
    upload = UploadMemoria(b"isto nao e um pdf valido", "quebrado.pdf", "application/pdf")

    with pytest.raises(ErroArquivoImagem, match="N.o foi poss.vel abrir o PDF"):
        carregar_upload_como_imagem(upload)


def test_saida_pdf_e_compativel_com_pipeline_opencv():
    upload = criar_upload_pdf()

    imagem_rgb = carregar_upload_como_imagem(upload)
    matriz_rgb = np.asarray(imagem_rgb)
    matriz_bgr = matriz_rgb[:, :, ::-1].copy()

    assert matriz_rgb.ndim == 3
    assert matriz_rgb.shape[2] == 3
    assert matriz_bgr.dtype == np.uint8
