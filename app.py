"""
Liner Vision - Inspecao visual de impressao flexografica.

Interface Streamlit voltada para lideres de impressao e colaboradores da
qualidade. O processamento principal usa o pipeline V3 em src/processamento_v3.
"""

from __future__ import annotations

import base64
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pandas as pd
import streamlit as st

from src.pdf_utils import (
    ErroArquivoImagem,
    carregar_upload_como_imagem,
    contar_paginas_pdf,
    eh_pdf,
)
from src.processamento_v3 import executar_inspecao_v3


BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"
RESULTADOS_DIR = BASE_DIR / "resultados"
CAMINHO_IMAGEM_LOGIN = ASSETS_DIR / "login_liner_full.png"
CAMINHO_WALLPAPER_INSPECAO = ASSETS_DIR / "wallpaper_inspecao.png"
CAMINHO_USUARIOS = BASE_DIR / "usuarios.json"
RESULTADOS_DIR.mkdir(exist_ok=True)

AZUL_ESCURO = "#061B2E"
AZUL_MEDIO = "#00AEEF"
VERDE = "#22C55E"
AMARELO = "#F59E0B"
VERMELHO = "#EF4444"
FUNDO = "#061B2E"
TEXTO = "#F8FAFC"
TEXTO_SUAVE = "#CBD5E1"
BORDA = "#1E5A82"

PERFIS_OPERADOR = ["Rotina", "Rigorosa", "Muito sensível"]


st.set_page_config(
    page_title="Liner Vision - Inspecao de Impressao",
    page_icon="LV",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _arquivo_base64(caminho: Path) -> str:
    if not caminho.exists():
        return ""
    return base64.b64encode(caminho.read_bytes()).decode("utf-8")


def inicializar_estado() -> None:
    st.session_state.setdefault("logado", False)
    st.session_state.setdefault("usuario", "")
    st.session_state.setdefault("resultado_atual", None)
    st.session_state.setdefault("historico_sessao", [])


def _adicionar_credenciais(credenciais: dict[str, Any], origem: Any) -> None:
    if not isinstance(origem, dict):
        return

    if "usuarios" in origem and isinstance(origem["usuarios"], dict):
        _adicionar_credenciais(credenciais, origem["usuarios"])
        return

    if "usuario" in origem and ("senha" in origem or "senha_hash" in origem):
        credenciais[str(origem["usuario"])] = {
            "senha": origem.get("senha"),
            "senha_hash": origem.get("senha_hash"),
        }
        return

    for usuario, dados in origem.items():
        if isinstance(dados, dict) and "senha" in dados:
            credenciais[str(usuario)] = {"senha": str(dados["senha"])}
        elif isinstance(dados, dict) and "senha_hash" in dados:
            credenciais[str(usuario)] = {"senha_hash": str(dados["senha_hash"])}
        elif isinstance(dados, (str, int, float)):
            credenciais[str(usuario)] = str(dados)


def carregar_credenciais() -> dict[str, Any]:
    """Carrega credenciais de st.secrets ou usuarios.json sem exibir segredos."""

    credenciais: dict[str, Any] = {}
    try:
        for secao in ("credenciais", "credentials", "auth", "usuarios"):
            if secao not in st.secrets:
                continue
            _adicionar_credenciais(credenciais, dict(st.secrets[secao]))
    except Exception:
        pass

    if CAMINHO_USUARIOS.exists():
        try:
            dados_usuarios = json.loads(CAMINHO_USUARIOS.read_text(encoding="utf-8"))
            _adicionar_credenciais(credenciais, dados_usuarios)
        except Exception:
            pass

    return credenciais


def verificar_login(usuario: str, senha: str) -> bool:
    credenciais = carregar_credenciais()
    if not usuario or usuario not in credenciais:
        return False

    credencial = credenciais[usuario]
    if isinstance(credencial, dict):
        senha_plana = credencial.get("senha")
        if senha_plana is not None and str(senha_plana) == senha:
            return True
        senha_hash = credencial.get("senha_hash")
        if senha_hash is not None:
            digest = hashlib.sha256(senha.encode("utf-8")).hexdigest()
            return digest == str(senha_hash)
        return False

    return str(credencial) == senha


def logout() -> None:
    st.session_state["logado"] = False
    st.session_state["usuario"] = ""
    st.session_state["resultado_atual"] = None
    st.rerun()


def css_global() -> None:
    wallpaper = _arquivo_base64(CAMINHO_WALLPAPER_INSPECAO)
    if wallpaper:
        fundo = f"""
            background-image:
                linear-gradient(rgba(6, 27, 46, 0.94), rgba(6, 27, 46, 0.96)),
                url("data:image/png;base64,{wallpaper}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        """
    else:
        fundo = "background: linear-gradient(135deg, #061B2E 0%, #082A47 55%, #031225 100%);"

    st.markdown(
        f"""
        <style>
            #MainMenu, footer, header {{
                visibility: hidden;
                height: 0;
            }}

            .stApp {{
                {fundo}
                color: {TEXTO};
            }}

            h1, h2, h3, h4, h5, h6, p, label, span {{
                color: {TEXTO} !important;
            }}

            .main .block-container {{
                max-width: 1260px;
                padding-top: 1.2rem;
                padding-bottom: 2.4rem;
            }}

            [data-testid="stSidebar"] {{
                background: #063B66;
                color: #FFFFFF;
                border-right: 1px solid {BORDA};
            }}

            [data-testid="stSidebar"] label,
            [data-testid="stSidebar"] p,
            [data-testid="stSidebar"] span,
            [data-testid="stSidebar"] h1,
            [data-testid="stSidebar"] h2,
            [data-testid="stSidebar"] h3 {{
                color: #FFFFFF !important;
            }}

            [data-testid="stSidebar"] input,
            [data-testid="stSidebar"] textarea,
            [data-testid="stSidebar"] div[data-baseweb="select"] > div {{
                background: #0A4A7A !important;
                color: #FFFFFF !important;
                border: 1px solid {BORDA} !important;
            }}

            input, textarea,
            div[data-baseweb="select"] > div {{
                background: #0F2942 !important;
                color: #FFFFFF !important;
                border: 1px solid {BORDA} !important;
            }}

            input::placeholder,
            textarea::placeholder {{
                color: #CBD5E1 !important;
                opacity: 1 !important;
            }}

            div[data-baseweb="select"] span {{
                color: #FFFFFF !important;
            }}

            .lv-header {{
                background: rgba(11, 53, 88, 0.94);
                color: #FFFFFF;
                border-radius: 8px;
                padding: 20px 24px;
                border: 1px solid {BORDA};
                box-shadow: 0 12px 30px rgba(0, 0, 0, 0.22);
            }}

            .lv-header h1 {{
                margin: 0;
                font-size: 1.55rem;
                line-height: 1.2;
                color: #FFFFFF !important;
            }}

            .lv-header p {{
                margin: 6px 0 0 0;
                color: #DCEBFA;
            }}

            .lv-step {{
                background: rgba(11, 53, 88, 0.94);
                border: 1px solid {BORDA};
                border-radius: 8px;
                padding: 16px;
                min-height: 118px;
                box-shadow: 0 10px 24px rgba(0, 0, 0, 0.18);
            }}

            .lv-step h3 {{
                margin: 0 0 8px 0;
                color: #FFFFFF !important;
                font-size: 1.02rem;
            }}

            .lv-muted {{
                color: {TEXTO_SUAVE};
                font-size: 0.92rem;
            }}

            .lv-status {{
                border-radius: 8px;
                padding: 18px;
                min-height: 126px;
                border: 1px solid {BORDA};
                background: rgba(11, 53, 88, 0.94);
                color: {TEXTO};
            }}

            .lv-status h2 {{
                margin: 0 0 8px 0;
                font-size: 1.42rem;
            }}

            .lv-ok {{
                border-color: rgba(34, 197, 94, 0.7);
                background: rgba(20, 83, 45, 0.48);
                color: #DCFCE7;
            }}

            .lv-review {{
                border-color: rgba(245, 158, 11, 0.75);
                background: rgba(120, 53, 15, 0.50);
                color: #FEF3C7;
            }}

            .lv-fail {{
                border-color: rgba(239, 68, 68, 0.75);
                background: rgba(127, 29, 29, 0.52);
                color: #FEE2E2;
            }}

            .lv-summary-grid {{
                display: grid;
                grid-template-columns: repeat(5, minmax(140px, 1fr));
                gap: 12px;
                margin: 12px 0 14px 0;
            }}

            .lv-summary-card {{
                background: rgba(11, 53, 88, 0.94);
                border: 1px solid {BORDA};
                border-radius: 8px;
                padding: 14px 16px;
                min-height: 96px;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.20);
            }}

            .lv-summary-card.status-ok {{
                border-color: rgba(34, 197, 94, 0.75);
                background: rgba(20, 83, 45, 0.52);
            }}

            .lv-summary-card.status-review {{
                border-color: rgba(245, 158, 11, 0.75);
                background: rgba(120, 53, 15, 0.52);
            }}

            .lv-summary-card.status-fail {{
                border-color: rgba(239, 68, 68, 0.75);
                background: rgba(127, 29, 29, 0.56);
            }}

            .lv-summary-title {{
                color: {TEXTO_SUAVE};
                font-size: 0.78rem;
                font-weight: 800;
                text-transform: uppercase;
                letter-spacing: 0;
                margin-bottom: 8px;
            }}

            .lv-summary-value {{
                color: #FFFFFF;
                font-size: 1.32rem;
                line-height: 1.15;
                font-weight: 900;
                overflow-wrap: anywhere;
            }}

            .lv-summary-card.status-ok .lv-summary-value {{
                color: #DCFCE7;
            }}

            .lv-summary-card.status-review .lv-summary-value {{
                color: #FEF3C7;
            }}

            .lv-summary-card.status-fail .lv-summary-value {{
                color: #FEE2E2;
            }}

            .lv-guidance {{
                background: rgba(11, 53, 88, 0.94);
                border: 1px solid {BORDA};
                border-left: 5px solid {AZUL_MEDIO};
                border-radius: 8px;
                padding: 16px 18px;
                margin: 8px 0 18px 0;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.20);
            }}

            .lv-guidance-title {{
                color: #FFFFFF !important;
                font-weight: 900;
                margin-bottom: 6px;
            }}

            .lv-image-title {{
                color: #FFFFFF !important;
                font-size: 1rem;
                font-weight: 900;
                margin: 0 0 8px 0;
            }}

            .lv-card {{
                background: rgba(11, 53, 88, 0.94);
                border: 1px solid {BORDA};
                border-radius: 8px;
                padding: 16px;
            }}

            .lv-kpi {{
                font-size: 1.45rem;
                font-weight: 800;
                color: #FFFFFF;
            }}

            div.stButton > button {{
                min-height: 48px;
                border-radius: 8px;
                font-weight: 800;
                background: {AZUL_MEDIO} !important;
                color: #FFFFFF !important;
                border: 1px solid rgba(0, 174, 239, 0.85) !important;
            }}

            div.stButton > button[kind="primary"] {{
                min-height: 56px;
                font-size: 1.05rem;
                background: {AZUL_MEDIO};
                border-color: {AZUL_MEDIO};
            }}

            div.stButton > button * {{
                color: #FFFFFF !important;
            }}

            [data-testid="stFileUploader"] {{
                background: rgba(11, 53, 88, 0.94) !important;
                border: 1.5px dashed #00AEEF !important;
                border-radius: 10px !important;
                padding: 14px !important;
            }}

            [data-testid="stFileUploader"] section {{
                background: transparent !important;
                border: none !important;
            }}

            [data-testid="stFileUploader"] * {{
                color: #F8FAFC !important;
                opacity: 1 !important;
            }}

            [data-testid="stFileUploader"] small,
            [data-testid="stFileUploader"] p {{
                color: #CBD5E1 !important;
            }}

            [data-testid="stFileUploader"] button {{
                background: #00AEEF !important;
                color: #FFFFFF !important;
                border: 1px solid rgba(255,255,255,0.18) !important;
                border-radius: 8px !important;
            }}

            div[data-testid="stDataFrame"] {{
                border: 1px solid {BORDA};
                border-radius: 8px;
                overflow: hidden;
            }}

            @media (max-width: 1100px) {{
                .lv-summary-grid {{
                    grid-template-columns: repeat(3, minmax(140px, 1fr));
                }}
            }}

            @media (max-width: 700px) {{
                .main .block-container {{
                    padding-left: 1rem;
                    padding-right: 1rem;
                }}

                .lv-summary-grid {{
                    grid-template-columns: 1fr;
                }}

                .lv-summary-card {{
                    min-height: 82px;
                }}
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def css_login() -> None:
    imagem_login = _arquivo_base64(CAMINHO_IMAGEM_LOGIN)
    if imagem_login:
        fundo = f"""
            background-image: url("data:image/png;base64,{imagem_login}");
            background-size: cover;
            background-position: center;
        """
    else:
        fundo = "background: linear-gradient(135deg, #061B2E 0%, #082A47 55%, #031225 100%);"

    st.markdown(
        f"""
        <style>
            #MainMenu, footer, header {{
                visibility: hidden;
                height: 0;
            }}

            .stApp {{
                {fundo}
                color: #F8FAFC;
            }}

            .main .block-container {{
                max-width: 100%;
                width: 100%;
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: flex-end;
                padding: 24px 6vw 24px 24px;
                box-sizing: border-box;
            }}

            .main .block-container > div {{
                width: 100%;
            }}

            div[data-testid="stForm"] {{
                width: 100%;
                max-width: 480px;
                margin-left: auto;
                margin-right: 0;
                background: rgba(3, 18, 38, 0.90);
                border-radius: 8px;
                padding: 28px 34px;
                border: 1px solid rgba(0, 174, 239, 0.30);
                box-shadow: 0 18px 42px rgba(0,0,0,0.36);
                backdrop-filter: blur(10px);
            }}

            .login-title {{
                color: #FFFFFF !important;
                text-align: center;
                margin: 0;
                font-size: 2rem;
                font-weight: 850;
            }}

            .login-subtitle {{
                color: #DCEBFA !important;
                text-align: center;
                margin: 6px 0 18px 0;
            }}

            div[data-testid="stForm"] label,
            div[data-testid="stForm"] p,
            div[data-testid="stForm"] span {{
                color: #FFFFFF !important;
                opacity: 1 !important;
            }}

            div[data-testid="stTextInput"] input {{
                background: #0F172A !important;
                color: #FFFFFF !important;
                border: 1px solid rgba(0, 174, 239, 0.45) !important;
                border-radius: 8px !important;
            }}

            div[data-testid="stTextInput"] input::placeholder {{
                color: #CBD5E1 !important;
                opacity: 1 !important;
            }}

            div[data-testid="stTextInput"] svg {{
                color: #CBD5E1 !important;
                fill: #CBD5E1 !important;
            }}

            div[data-testid="stFormSubmitButton"] button {{
                background: #00AEEF !important;
                color: #FFFFFF !important;
                border: 1px solid rgba(255,255,255,0.18) !important;
                border-radius: 8px !important;
                font-weight: 850 !important;
            }}

            div[data-testid="stFormSubmitButton"] button * {{
                color: #FFFFFF !important;
            }}

            @media (max-width: 900px) {{
                .main .block-container {{
                    justify-content: center;
                    padding: 24px;
                }}

                .main .block-container > div {{
                    width: 100%;
                }}

                div[data-testid="stForm"] {{
                    max-width: 480px;
                    margin-left: auto;
                    margin-right: auto;
                    padding: 24px;
                }}
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def carregar_imagem_upload(upload: Any, pagina_pdf: int = 1) -> np.ndarray | None:
    if upload is None:
        return None
    imagem_rgb = carregar_upload_como_imagem(upload, pagina_pdf=pagina_pdf, dpi_pdf=200)
    return cv2.cvtColor(np.array(imagem_rgb), cv2.COLOR_RGB2BGR)


def bgr_para_rgb(imagem: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(imagem, cv2.COLOR_BGR2RGB)


def tela_login() -> None:
    css_login()
    with st.form("login_form", clear_on_submit=False):
        st.markdown("<h1 class='login-title'>Liner Vision</h1>", unsafe_allow_html=True)
        st.markdown(
            "<p class='login-subtitle'>Inspecao Visual de Impressao Flexografica</p>",
            unsafe_allow_html=True,
        )
        usuario = st.text_input("Usuario", placeholder="Digite seu usuario")
        senha = st.text_input("Senha", type="password", placeholder="Digite sua senha")
        entrar = st.form_submit_button("Entrar", use_container_width=True)

    if entrar:
        credenciais = carregar_credenciais()
        if not credenciais:
            st.error("Credenciais nao configuradas. Acione o responsavel pelo sistema.")
        elif verificar_login(usuario, senha):
            st.session_state["logado"] = True
            st.session_state["usuario"] = usuario
            st.rerun()
        else:
            st.error("Usuario ou senha invalidos. Confira as credenciais e tente novamente.")


def painel_lateral_parametros() -> dict[str, Any]:
    st.sidebar.markdown("## Operacao")
    perfil = st.sidebar.selectbox("Perfil de sensibilidade", PERFIS_OPERADOR, index=1)
    linha = st.sidebar.selectbox("Linha de producao", ["Colorflex", "G4 - 01", "G4 - 02", "Outra"])
    turno = st.sidebar.selectbox("Turno", ["A", "B", "C", "Administrativo"])
    identificacao = st.sidebar.text_input("OP ou identificacao da amostra", placeholder="Ex.: OP 12345")
    observacoes = st.sidebar.text_area("Observacoes", placeholder="Registre cliche, tinta, pressao, registro ou substrato.")

    return {
        "perfil": perfil,
        "linha": linha,
        "turno": turno,
        "identificacao": identificacao,
        "observacoes": observacoes,
        "metodo_alinhamento": "AUTO",
        "configuracoes_avancadas": {},
    }


def secao_cabecalho(parametros: dict[str, Any]) -> None:
    coluna_header, coluna_sair = st.columns([0.84, 0.16])
    with coluna_header:
        st.markdown(
            f"""
            <div class="lv-header">
                <h1>Liner Vision — Inspeção de Impressão</h1>
                <p>Operador: <b>{st.session_state["usuario"]}</b> |
                Linha: <b>{parametros["linha"]}</b> |
                Turno: <b>{parametros["turno"]}</b></p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with coluna_sair:
        st.write("")
        if st.button("Sair", use_container_width=True):
            logout()


def controle_pdf_upload(upload: Any, titulo: str, chave: str) -> int:
    if upload is None or not eh_pdf(upload):
        return 1

    try:
        total_paginas = contar_paginas_pdf(upload)
        st.info("PDF detectado. Selecione a página para análise.")
        pagina = st.number_input(
            "Página do PDF",
            min_value=1,
            max_value=total_paginas,
            value=1,
            step=1,
            key=f"pagina_pdf_{chave}",
        )
        imagem_preview = carregar_upload_como_imagem(upload, pagina_pdf=int(pagina), dpi_pdf=140)
        st.image(
            imagem_preview,
            caption=f"{titulo} — página {int(pagina)} do PDF convertida para imagem",
            use_container_width=True,
        )
        return int(pagina)
    except ErroArquivoImagem as exc:
        st.error(str(exc))
        return 1


def secao_uploads(parametros: dict[str, Any]) -> tuple[Any, Any, int, int, bool]:
    st.markdown("### Fluxo da inspeção")
    col1, col2, col3 = st.columns(3)
    pagina_padrao = 1
    pagina_amostra = 1

    with col1:
        st.markdown(
            """
            <div class="lv-step">
                <h3>Passo 1 — Selecionar amostra padrão</h3>
                <div class="lv-muted">Imagem ou PDF aprovado pela qualidade.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        aba_upload, aba_camera = st.tabs(["Arquivo", "Camera"])
        with aba_upload:
            upload_padrao = st.file_uploader(
                "Selecionar amostra padrão",
                type=["png", "jpg", "jpeg", "pdf"],
                help="Aceita imagem PNG/JPG ou PDF. Em PDF, selecione a página que será convertida para imagem.",
                key="upload_padrao",
            )
            pagina_padrao = controle_pdf_upload(upload_padrao, "Amostra padrão", "padrao")
        with aba_camera:
            foto_padrao = st.camera_input("Capturar amostra padrão", key="camera_padrao")

    with col2:
        st.markdown(
            """
            <div class="lv-step">
                <h3>Passo 2 — Selecionar amostra coletada</h3>
                <div class="lv-muted">Imagem ou PDF retirado da produção.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        aba_upload, aba_camera = st.tabs(["Arquivo", "Camera"])
        with aba_upload:
            upload_amostra = st.file_uploader(
                "Selecionar amostra coletada",
                type=["png", "jpg", "jpeg", "pdf"],
                help="Aceita imagem PNG/JPG ou PDF. Em PDF, selecione a página que será convertida para imagem.",
                key="upload_amostra",
            )
            pagina_amostra = controle_pdf_upload(upload_amostra, "Amostra da máquina", "amostra")
        with aba_camera:
            foto_amostra = st.camera_input("Capturar amostra coletada", key="camera_amostra")

    with col3:
        st.markdown(
            f"""
            <div class="lv-step">
                <h3>Passo 3 — Escolher sensibilidade</h3>
                <div class="lv-kpi">{parametros["perfil"]}</div>
                <div class="lv-muted">Ajuste o perfil na barra lateral.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        executar = st.button("Executar inspeção", type="primary", use_container_width=True)

    amostra_padrao = foto_padrao if foto_padrao is not None else upload_padrao
    amostra_coletada = foto_amostra if foto_amostra is not None else upload_amostra
    return amostra_padrao, amostra_coletada, pagina_padrao, pagina_amostra, executar


def classe_status(status: str) -> str:
    if status == "APROVADO":
        return "lv-ok"
    if status == "REAVALIAR":
        return "lv-review"
    return "lv-fail"


def classe_resumo_status(status: str) -> str:
    if status == "APROVADO":
        return "status-ok"
    if status == "REAVALIAR":
        return "status-review"
    return "status-fail"


def registrar_historico(resultado: dict[str, Any], parametros: dict[str, Any]) -> None:
    regioes_criticas = sum(
        1 for regiao in resultado.get("regioes", []) if regiao.get("criticidade") == "ALTA"
    )
    registro = {
        "data_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "usuario": st.session_state["usuario"],
        "linha": parametros["linha"],
        "turno": parametros["turno"],
        "op_amostra": parametros["identificacao"],
        "perfil_sensibilidade": parametros["perfil"],
        "status": resultado["status"],
        "percentual_diferenca": resultado["percentual"],
        "numero_regioes": resultado["quantidade_regioes"],
        "regioes_criticas": regioes_criticas,
        "tracos_finos_detectados": resultado["tracos_finos_detectados"],
        "qualidade_captura": resultado["qualidade_captura"]["status"],
        "qualidade_iluminacao": resultado["qualidade_iluminacao"],
        "alinhamento": resultado["alinhamento_status"],
        "score_alinhamento": resultado["score_alinhamento"],
        "observacoes": parametros["observacoes"],
    }
    st.session_state["historico_sessao"].append(registro)


def orientacao_colaborador(status: str) -> str:
    if status == "APROVADO":
        return "Resultado dentro do padrão visual. A amostra pode ser liberada conforme procedimento interno."
    if status == "REAVALIAR":
        return "Resultado inconclusivo ou com pequenas variações. Refaça a foto ou solicite conferência do responsável."
    return "Foram identificadas alterações relevantes. Verifique a amostra física e acione a qualidade/liderança."


def contar_regioes_criticas(resultado: dict[str, Any]) -> int:
    return sum(
        1 for regiao in resultado.get("regioes", []) if regiao.get("criticidade") == "ALTA"
    )


def card_resumo(titulo: str, valor: str, classe_extra: str = "") -> str:
    classes = f"lv-summary-card {classe_extra}".strip()
    return f"""
        <div class="{classes}">
            <div class="lv-summary-title">{titulo}</div>
            <div class="lv-summary-value">{valor}</div>
        </div>
    """


def secao_resumo_analise(resultado: dict[str, Any]) -> None:
    regioes_criticas = contar_regioes_criticas(resultado)
    qualidade = resultado["qualidade_captura"]["status"]
    alinhamento = resultado["alinhamento_status"]
    perfil = resultado.get("perfil_sensibilidade", "Rigorosa")
    cards = [
        card_resumo("Resultado", resultado["status"], classe_resumo_status(resultado["status"])),
        card_resumo("Sensibilidade", perfil),
        card_resumo("Regiões", str(resultado["quantidade_regioes"])),
        card_resumo("Captura", qualidade),
        card_resumo("Alinhamento", alinhamento),
    ]

    st.markdown("### Resultado da análise")
    st.markdown(
        f"""
        <div class="lv-summary-grid">
            {''.join(cards)}
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="lv-guidance">
            <div class="lv-guidance-title">Orientação operacional</div>
            <div>{orientacao_colaborador(resultado["status"])}</div>
            <div class="lv-muted" style="margin-top:8px;">
                Regiões críticas: <b>{regioes_criticas}</b>. Verifique abaixo a comparação entre a amostra padrão e a amostra da máquina.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def secao_amostras_resultado(resultado: dict[str, Any]) -> None:
    secao_resumo_analise(resultado)
    for aviso in resultado.get("avisos", []):
        if "desalinhada" in aviso.lower() or "baixa" in aviso.lower():
            st.warning(aviso)

    st.markdown("### Amostras analisadas")
    col_padrao, col_maquina = st.columns(2)

    with col_padrao:
        st.markdown('<div class="lv-image-title">Amostra padrão</div>', unsafe_allow_html=True)
        st.image(
            bgr_para_rgb(resultado.get("amostra_padrao_original", resultado["amostra_padrao"])),
            use_container_width=True,
        )

    with col_maquina:
        st.markdown('<div class="lv-image-title">Amostra da máquina</div>', unsafe_allow_html=True)
        st.image(
            bgr_para_rgb(resultado.get("amostra_maquina_original", resultado["amostra_maquina"])),
            use_container_width=True,
        )

    st.markdown("### Resultado marcado")
    st.image(
        bgr_para_rgb(resultado["resultado_marcado"]),
        caption="Resultado da análise",
        use_container_width=True,
    )


def secao_historico() -> None:
    historico = st.session_state.get("historico_sessao", [])
    if not historico:
        return

    st.markdown("### Histórico da sessão")
    colunas_operacionais = [
        "data_hora",
        "status",
        "perfil_sensibilidade",
        "numero_regioes",
        "regioes_criticas",
        "qualidade_captura",
        "observacoes",
    ]
    df = pd.DataFrame(historico)
    df = df[[coluna for coluna in colunas_operacionais if coluna in df.columns]]
    st.dataframe(df, use_container_width=True, hide_index=True)
    csv = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Baixar CSV do histórico",
        data=csv,
        file_name="historico_liner_vision_sessao.csv",
        mime="text/csv",
        use_container_width=True,
    )


def tela_principal() -> None:
    css_global()
    parametros = painel_lateral_parametros()
    secao_cabecalho(parametros)
    st.write("")
    upload_padrao, upload_amostra, pagina_padrao, pagina_amostra, executar = secao_uploads(parametros)

    if executar:
        try:
            imagem_padrao = carregar_imagem_upload(upload_padrao, pagina_pdf=pagina_padrao)
            imagem_amostra = carregar_imagem_upload(upload_amostra, pagina_pdf=pagina_amostra)
        except ErroArquivoImagem as exc:
            st.error(str(exc))
            return

        if imagem_padrao is None or imagem_amostra is None:
            st.warning("Envie a amostra padrão e a amostra coletada antes de executar a inspeção.")
            return

        with st.spinner("Processando inspeção visual V3..."):
            resultado = executar_inspecao_v3(
                imagem_padrao,
                imagem_amostra,
                perfil_sensibilidade=parametros["perfil"],
                configuracoes_avancadas=parametros["configuracoes_avancadas"],
                metodo_alinhamento=parametros["metodo_alinhamento"],
            )

        st.session_state["resultado_atual"] = resultado
        registrar_historico(resultado, parametros)

    resultado_atual = st.session_state.get("resultado_atual")
    if resultado_atual is not None:
        st.write("")
        secao_amostras_resultado(resultado_atual)
        secao_historico()


def main() -> None:
    inicializar_estado()
    if not st.session_state["logado"]:
        tela_login()
        return
    tela_principal()


if __name__ == "__main__":
    main()
