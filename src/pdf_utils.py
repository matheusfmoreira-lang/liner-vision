from __future__ import annotations

from io import BytesIO
from typing import Any

import fitz
from PIL import Image, UnidentifiedImageError


class ErroArquivoImagem(ValueError):
    """Erro com mensagem segura para exibir ao operador."""


def _ler_bytes(uploaded_file: Any) -> bytes:
    if uploaded_file is None:
        raise ErroArquivoImagem("Envie um arquivo para análise.")

    if hasattr(uploaded_file, "getvalue"):
        dados = uploaded_file.getvalue()
    else:
        posicao = None
        if hasattr(uploaded_file, "tell") and hasattr(uploaded_file, "seek"):
            try:
                posicao = uploaded_file.tell()
                uploaded_file.seek(0)
            except Exception:
                posicao = None
        dados = uploaded_file.read()
        if posicao is not None:
            try:
                uploaded_file.seek(posicao)
            except Exception:
                pass

    if not dados:
        raise ErroArquivoImagem("O arquivo enviado está vazio.")

    return bytes(dados)


def eh_pdf(uploaded_file: Any) -> bool:
    if uploaded_file is None:
        return False

    nome = str(getattr(uploaded_file, "name", "")).lower()
    tipo = str(getattr(uploaded_file, "type", "")).lower()
    if nome.endswith(".pdf") or "pdf" in tipo:
        return True

    try:
        return _ler_bytes(uploaded_file)[:5] == b"%PDF-"
    except ErroArquivoImagem:
        return False


def _abrir_pdf(uploaded_file: Any) -> fitz.Document:
    try:
        documento = fitz.open(stream=_ler_bytes(uploaded_file), filetype="pdf")
    except fitz.FileDataError as exc:
        raise ErroArquivoImagem(
            "Não foi possível abrir o PDF. Verifique se o arquivo não está corrompido."
        ) from exc
    except RuntimeError as exc:
        raise ErroArquivoImagem(
            "Este PDF parece estar protegido ou bloqueado. Envie uma imagem ou um PDF sem proteção."
        ) from exc
    except Exception as exc:
        raise ErroArquivoImagem(
            "Não foi possível abrir o PDF. Verifique se o arquivo não está corrompido."
        ) from exc

    if documento.needs_pass:
        documento.close()
        raise ErroArquivoImagem(
            "Este PDF parece estar protegido ou bloqueado. Envie uma imagem ou um PDF sem proteção."
        )

    if documento.page_count <= 0:
        documento.close()
        raise ErroArquivoImagem("O PDF não possui páginas válidas para análise.")

    return documento


def contar_paginas_pdf(uploaded_file: Any) -> int:
    documento = _abrir_pdf(uploaded_file)
    try:
        return int(documento.page_count)
    finally:
        documento.close()


def renderizar_pdf_para_imagem(
    uploaded_file: Any,
    pagina: int = 1,
    dpi: int = 200,
) -> Image.Image:
    documento = _abrir_pdf(uploaded_file)
    try:
        total_paginas = documento.page_count
        pagina_usuario = int(pagina)
        if pagina_usuario < 1 or pagina_usuario > total_paginas:
            raise ErroArquivoImagem("A página selecionada não existe neste PDF.")

        indice = pagina_usuario - 1
        escala = max(72, min(int(dpi), 300)) / 72.0
        matriz = fitz.Matrix(escala, escala)

        try:
            pagina_pdf = documento.load_page(indice)
            pixmap = pagina_pdf.get_pixmap(matrix=matriz, alpha=True)
        except Exception as exc:
            raise ErroArquivoImagem(
                "Não foi possível converter esta página do PDF em imagem."
            ) from exc

        modo = "RGBA" if pixmap.alpha else "RGB"
        imagem = Image.frombytes(modo, (pixmap.width, pixmap.height), pixmap.samples)
        if imagem.mode == "RGBA":
            fundo = Image.new("RGBA", imagem.size, (255, 255, 255, 255))
            fundo.alpha_composite(imagem)
            imagem = fundo.convert("RGB")
        else:
            imagem = imagem.convert("RGB")
        return imagem
    finally:
        documento.close()


def carregar_upload_como_imagem(
    uploaded_file: Any,
    pagina_pdf: int = 1,
    dpi_pdf: int = 200,
) -> Image.Image:
    if eh_pdf(uploaded_file):
        return renderizar_pdf_para_imagem(uploaded_file, pagina=pagina_pdf, dpi=dpi_pdf)

    try:
        imagem = Image.open(BytesIO(_ler_bytes(uploaded_file)))
        return imagem.convert("RGB")
    except UnidentifiedImageError as exc:
        raise ErroArquivoImagem(
            "Não foi possível abrir a imagem. Envie um arquivo PNG, JPG ou PDF válido."
        ) from exc
    except ErroArquivoImagem:
        raise
    except Exception as exc:
        raise ErroArquivoImagem(
            "Não foi possível abrir a imagem. Envie um arquivo PNG, JPG ou PDF válido."
        ) from exc
