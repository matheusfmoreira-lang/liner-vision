"""
Liner Vision — Inspeção Visual de Impressão Flexográfica

Interface Streamlit refatorada para uso em produção e qualidade.
O foco é uma experiência clara, profissional e com bom contraste visual.
"""

import base64
import os
from pathlib import Path

import cv2
import numpy as np
import streamlit as st


# ==================================================
# CONSTANTES GLOBAIS
# ==================================================

AZUL_ESCURO = "#003B71"
AZUL_MEDIO = "#0067B1"
AZUL_CLARO = "#E8F3FF"
FUNDO = "#F4F7FA"
BRANCO = "#FFFFFF"
TEXTO_ESCURO = "#111827"
TEXTO_MEDIO = "#4B5563"
BORDA = "#D1D5DB"
VERDE = "#16A34A"
VERDE_CLARO = "#DCFCE7"
AMARELO = "#FACC15"
AMARELO_CLARO = "#FEF9C3"
VERMELHO = "#DC2626"
VERMELHO_CLARO = "#FEE2E2"

BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"
RESULTADOS_DIR = BASE_DIR / "resultados"

CAMINHO_IMAGEM_LOGIN = ASSETS_DIR / "login_liner_full.png"
CAMINHO_WALLPAPER_INSPECAO = ASSETS_DIR / "wallpaper_inspecao.png"
os.makedirs(RESULTADOS_DIR, exist_ok=True)

CREDENCIAIS = {
    "admin": "admin123",
    "qualidade1": "123456",
    "operador1": "123456",
    "supervisor": "123456",
}


st.set_page_config(
    page_title="Liner Vision - Inspeção Visual",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# ESTADO E AUTENTICAÇÃO
# ==================================================

def inicializar_estado():
    """Inicializa as variáveis de sessão usadas pelo sistema."""

    st.session_state.setdefault("logado", False)
    st.session_state.setdefault("usuario", "")
    st.session_state.setdefault("resultado_atual", None)
    st.session_state.setdefault("observacao_atual", "")


def verificar_login(usuario, senha):
    """Verifica credenciais temporárias de acesso ao sistema."""

    return CREDENCIAIS.get(usuario) == senha


def logout():
    """Encerra a sessão do usuário logado."""

    st.session_state["logado"] = False
    st.session_state["usuario"] = ""
    st.session_state["resultado_atual"] = None
    st.session_state["observacao_atual"] = ""
    st.rerun()


# ==================================================
# CSS
# ==================================================

def _imagem_login_base64():
    """Converte a imagem de login em base64 para uso como background CSS."""

    if not CAMINHO_IMAGEM_LOGIN.exists():
        return ""

    return base64.b64encode(CAMINHO_IMAGEM_LOGIN.read_bytes()).decode("utf-8")


def carregar_imagem_base64(caminho):
    """Carrega uma imagem local em base64 para aplicação visual via CSS."""

    if not caminho.exists():
        return ""

    return base64.b64encode(caminho.read_bytes()).decode("utf-8")


def css_login():
    """Aplica estilos exclusivos da tela de login."""

    imagem_base64 = _imagem_login_base64()
    if imagem_base64:
        fundo_login = f"""
            background-image: url("data:image/png;base64,{imagem_base64}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        """
    else:
        fundo_login = f"background: linear-gradient(135deg, {AZUL_ESCURO} 0%, {AZUL_MEDIO} 100%);"

    st.markdown(
        f"""
        <style>
            html, body, [data-testid="stAppViewContainer"], .stApp {{
                height: 100vh !important;
                min-height: 100vh !important;
                overflow: hidden !important;
            }}

            #MainMenu, footer, header {{
                visibility: hidden;
                height: 0;
            }}

            .stApp {{
                {fundo_login}
            }}

            .main .block-container {{
                max-width: 100% !important;
                height: 100vh !important;
                padding-top: 0 !important;
                padding-bottom: 0 !important;
                padding-left: 3rem !important;
                padding-right: 3rem !important;
                display: flex;
                align-items: center;
                position: relative;
                z-index: 1;
            }}

            .main .block-container > div {{
                width: 100%;
            }}

            .login-page {{
                height: 100vh !important;
                min-height: 100vh !important;
                display: flex !important;
                align-items: center !important;
                width: 100%;
            }}

            div[data-testid="stForm"] {{
                width: 100% !important;
                max-width: 420px !important;
                max-height: 88vh !important;
                overflow: hidden !important;
                margin-left: auto !important;
                margin-right: 4vw !important;
                background: #FFFFFF !important;
                border: 1px solid rgba(255, 255, 255, 0.85) !important;
                border-radius: 22px !important;
                padding: 26px 34px !important;
                box-shadow: 0 18px 45px rgba(0, 0, 0, 0.25) !important;
                position: relative;
                z-index: 10;
                color: {TEXTO_ESCURO} !important;
            }}

            div[data-testid="stVerticalBlock"] {{
                gap: 0.5rem !important;
            }}

            div[data-testid="stForm"] > div {{
                gap: 0.5rem !important;
            }}

            .login-title {{
                color: {AZUL_ESCURO} !important;
                text-align: center;
                font-size: 30px !important;
                margin: 0 0 6px 0 !important;
                font-weight: 800 !important;
            }}

            .login-heading {{
                color: {AZUL_ESCURO} !important;
                text-align: center;
                font-size: 26px !important;
                margin: 0 0 8px 0 !important;
                font-weight: 700 !important;
            }}

            .login-subtitle {{
                color: #374151 !important;
                text-align: center;
                margin: 0 0 12px 0 !important;
                font-size: 14px !important;
            }}

            .login-icon {{
                color: {AZUL_MEDIO} !important;
                text-align: center;
                font-size: 34px !important;
                margin: 8px 0 10px 0 !important;
            }}

            .login-footer {{
                text-align: center !important;
                color: {TEXTO_MEDIO} !important;
                font-size: 12px !important;
                margin-top: 14px !important;
                padding-top: 10px !important;
                border-top: 1px solid #E5E7EB;
            }}

            div[data-testid="stTextInput"] {{
                margin-bottom: 6px !important;
            }}

            div[data-testid="stTextInput"] label {{
                color: {TEXTO_ESCURO} !important;
                font-weight: 600 !important;
            }}

            div[data-testid="stTextInput"] input {{
                background-color: {BRANCO} !important;
                color: {TEXTO_ESCURO} !important;
                border: 1px solid {BORDA} !important;
                border-radius: 10px !important;
                height: 42px !important;
                min-height: 42px !important;
                padding: 8px 12px !important;
            }}

            div[data-testid="stTextInput"] input::placeholder {{
                color: #6B7280 !important;
                opacity: 1 !important;
            }}

            div[data-testid="stTextInput"] input:focus {{
                border-color: {AZUL_MEDIO} !important;
                box-shadow: 0 0 0 2px rgba(0, 103, 177, 0.18) !important;
            }}

            div[data-testid="stCheckbox"] label,
            div[data-testid="stCheckbox"] span {{
                color: #374151 !important;
                font-weight: 600 !important;
            }}

            div[data-testid="stCheckbox"] svg {{
                color: {AZUL_MEDIO} !important;
                fill: {AZUL_MEDIO} !important;
            }}

            div[data-testid="stFormSubmitButton"] button {{
                width: 100% !important;
                height: 46px !important;
                min-height: 46px !important;
                background-color: {AZUL_MEDIO} !important;
                color: {BRANCO} !important;
                border: none !important;
                border-radius: 10px !important;
                font-weight: 700 !important;
                margin-top: 4px !important;
            }}

            div[data-testid="stFormSubmitButton"] button:hover {{
                background-color: {AZUL_ESCURO} !important;
                color: {BRANCO} !important;
            }}

            div[data-testid="stFormSubmitButton"] button * {{
                color: {BRANCO} !important;
            }}

            @media (max-width: 900px) {{
                .main .block-container {{
                    padding-left: 1rem !important;
                    padding-right: 1rem !important;
                    align-items: center;
                }}

                div[data-testid="stForm"] {{
                    margin: 1rem auto;
                    max-width: 420px;
                }}
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def css_sistema():
    """Aplica estilos exclusivos da tela principal do sistema."""

    wallpaper_base64 = carregar_imagem_base64(CAMINHO_WALLPAPER_INSPECAO)
    if wallpaper_base64:
        fundo_sistema = f"""
            background-image:
                linear-gradient(rgba(244, 247, 250, 0.86), rgba(244, 247, 250, 0.86)),
                url("data:image/png;base64,{wallpaper_base64}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        """
    else:
        fundo_sistema = f"""
            background:
                radial-gradient(circle at top right, rgba(0, 103, 177, 0.10), transparent 32%),
                radial-gradient(circle at bottom left, rgba(0, 59, 113, 0.08), transparent 28%),
                linear-gradient(135deg, {FUNDO} 0%, #EEF4FA 100%) !important;
        """

    st.markdown(
        f"""
        <style>
            #MainMenu, footer, header {{
                visibility: hidden;
                height: 0;
            }}

            .stApp {{
                {fundo_sistema}
                color: {TEXTO_ESCURO};
            }}

            .main .block-container {{
                max-width: 1240px;
                padding-top: 1.1rem;
                padding-bottom: 2rem;
                position: relative;
                z-index: 1;
            }}

            [data-testid="stSidebar"] {{
                background: {AZUL_ESCURO};
                border-right: 1px solid rgba(255, 255, 255, 0.12);
            }}

            [data-testid="stSidebar"] h1,
            [data-testid="stSidebar"] h2,
            [data-testid="stSidebar"] h3,
            [data-testid="stSidebar"] p,
            [data-testid="stSidebar"] label,
            [data-testid="stSidebar"] span {{
                color: {BRANCO};
            }}

            [data-testid="stSidebar"] .sidebar-help {{
                color: #D7E9F8;
                font-size: 0.84rem;
                line-height: 1.35;
                margin: -6px 0 14px 0;
            }}

            [data-testid="stSidebar"] input {{
                background: {BRANCO};
                color: {AZUL_ESCURO};
                border-radius: 10px;
            }}

            [data-testid="stSidebar"] div[data-baseweb="select"] > div {{
                background: {BRANCO};
                color: {AZUL_ESCURO};
            }}

            .header-card {{
                background: {AZUL_ESCURO};
                color: {BRANCO};
                border-radius: 16px;
                padding: 20px 24px;
                box-shadow: 0 12px 28px rgba(0, 59, 113, 0.18);
            }}

            .header-card h1 {{
                color: {BRANCO};
                margin: 0 0 6px 0;
                font-size: 1.55rem;
                line-height: 1.25;
            }}

            .header-card p {{
                color: #D7E9F8;
                margin: 3px 0;
                font-size: 0.96rem;
            }}

            .logout-wrap button {{
                background: {BRANCO};
                color: {AZUL_ESCURO};
                border: 1px solid #A9C4DA;
                border-radius: 10px;
                font-weight: 800;
                min-height: 42px;
            }}

            .logout-wrap button:hover {{
                background: {AZUL_CLARO};
                color: {AZUL_ESCURO};
                border-color: {AZUL_MEDIO};
            }}

            .section-title {{
                color: {AZUL_ESCURO};
                font-size: 1.2rem;
                font-weight: 850;
                margin: 10px 0 12px 0;
            }}

            .content-card {{
                background: rgba(255, 255, 255, 0.96) !important;
                border: 1px solid {BORDA} !important;
                border-radius: 16px !important;
                padding: 20px;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.06) !important;
                margin-bottom: 14px;
            }}

            .upload-card-header {{
                background: rgba(255, 255, 255, 0.96) !important;
                border: 1px solid {BORDA} !important;
                border-radius: 16px !important;
                padding: 24px;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.06) !important;
                margin-bottom: 14px;
            }}

            .content-card h3,
            .upload-card-header h3 {{
                color: {AZUL_ESCURO};
                margin: 0 0 8px 0;
                font-size: 1.08rem;
                line-height: 1.25;
            }}

            .content-card p,
            .upload-card-header p {{
                color: {TEXTO_MEDIO};
                margin: 0 0 12px 0;
                font-size: 0.94rem;
                line-height: 1.45;
            }}

            [data-testid="stFileUploader"] {{
                background-color: #FFFFFF !important;
                border: 1.5px dashed #93C5FD !important;
                border-radius: 14px !important;
                padding: 18px !important;
                margin-bottom: 18px !important;
                box-shadow: 0 6px 18px rgba(15, 23, 42, 0.05) !important;
            }}

            [data-testid="stFileUploader"] section {{
                background-color: #FFFFFF !important;
                border: none !important;
                padding: 0 !important;
            }}

            [data-testid="stFileUploader"] * {{
                color: {TEXTO_ESCURO} !important;
                opacity: 1 !important;
            }}

            [data-testid="stFileUploader"] p {{
                color: {TEXTO_MEDIO} !important;
                font-size: 0.92rem !important;
                line-height: 1.35 !important;
            }}

            [data-testid="stFileUploader"] small,
            [data-testid="stFileUploader"] span {{
                color: {TEXTO_ESCURO} !important;
            }}

            [data-testid="stFileUploader"] label {{
                color: {TEXTO_ESCURO} !important;
                font-weight: 700 !important;
            }}

            [data-testid="stFileUploader"] button {{
                background-color: {AZUL_MEDIO} !important;
                color: #FFFFFF !important;
                border-radius: 10px !important;
                border: none !important;
                min-height: 38px !important;
                padding: 8px 16px !important;
                font-weight: 700 !important;
            }}

            [data-testid="stFileUploader"] button * {{
                color: #FFFFFF !important;
                opacity: 1 !important;
            }}

            div[data-testid="stTextArea"] textarea,
            div[data-testid="stTextInput"] input,
            div[data-testid="stNumberInput"] input {{
                background: {BRANCO};
                color: {TEXTO_ESCURO};
                border: 1px solid {BORDA};
                border-radius: 12px;
            }}

            div[data-testid="stTextArea"] textarea {{
                min-height: 92px;
                line-height: 1.45;
            }}

            .stButton > button {{
                background-color: {AZUL_MEDIO} !important;
                color: #FFFFFF !important;
                border-radius: 12px !important;
                border: none !important;
                height: 48px !important;
                font-weight: 700 !important;
            }}

            .stButton > button:hover {{
                background-color: {AZUL_ESCURO} !important;
                color: #FFFFFF !important;
            }}

            .stButton > button * {{
                color: #FFFFFF !important;
            }}

            [data-testid="stBaseButton-primary"] {{
                background: {AZUL_MEDIO};
                color: {BRANCO};
                border: 1px solid {AZUL_MEDIO};
                border-radius: 12px;
                min-height: 48px;
                font-weight: 850;
            }}

            [data-testid="stBaseButton-primary"]:hover {{
                background: {AZUL_ESCURO};
                border-color: {AZUL_ESCURO};
                color: {BRANCO};
            }}

            .logout-wrap button {{
                background: {BRANCO} !important;
                color: {AZUL_ESCURO} !important;
                border: 1px solid #A9C4DA !important;
            }}

            .logout-wrap button:hover {{
                background: {AZUL_CLARO} !important;
                color: {AZUL_ESCURO} !important;
            }}

            .metric-card {{
                background: rgba(255, 255, 255, 0.96) !important;
                border: 1px solid {BORDA} !important;
                border-radius: 16px !important;
                padding: 24px;
                min-height: 138px;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.06) !important;
            }}

            .metric-title {{
                color: {TEXTO_MEDIO};
                font-size: 0.92rem;
                font-weight: 850;
                margin-bottom: 10px;
            }}

            .metric-value {{
                color: {AZUL_ESCURO};
                font-size: 2.05rem;
                line-height: 1.1;
                font-weight: 900;
            }}

            .status-card {{
                border-radius: 16px;
                padding: 24px;
                min-height: 138px;
                box-shadow: 0 10px 28px rgba(15, 23, 42, 0.08);
            }}

            .status-approved {{
                background: {VERDE_CLARO};
                border: 1.5px solid {VERDE};
                color: #166534;
            }}

            .status-attention {{
                background: {AMARELO_CLARO};
                border: 1.5px solid {AMARELO};
                color: #854D0E;
            }}

            .status-failure {{
                background: {VERMELHO_CLARO};
                border: 1.5px solid {VERMELHO};
                color: #991B1B;
            }}

            .status-card .metric-title,
            .status-card .metric-value {{
                color: inherit;
            }}

            .stTabs [data-baseweb="tab"] {{
                color: {TEXTO_MEDIO} !important;
            }}

            .stTabs [aria-selected="true"] {{
                color: {AZUL_MEDIO} !important;
                font-weight: 700 !important;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ==================================================
# PROCESSAMENTO DE IMAGENS
# ==================================================

def carregar_imagem_upload(upload):
    """Converte uma imagem enviada no Streamlit para o formato BGR do OpenCV."""

    if upload is None:
        return None

    bytes_imagem = np.frombuffer(upload.getvalue(), dtype=np.uint8)
    return cv2.imdecode(bytes_imagem, cv2.IMREAD_COLOR)


def converter_bgr_para_rgb(imagem_bgr):
    """Converte imagem BGR do OpenCV para RGB, formato esperado pelo Streamlit."""

    return cv2.cvtColor(imagem_bgr, cv2.COLOR_BGR2RGB)


def redimensionar_para_largura(imagem, largura_alvo=800):
    """Redimensiona uma imagem para largura fixa preservando proporção."""

    altura, largura = imagem.shape[:2]
    altura_alvo = int(largura_alvo * (altura / largura))
    return cv2.resize(imagem, (largura_alvo, altura_alvo), interpolation=cv2.INTER_AREA)


def classificar_status(percentual_inconsistencia, limite_aprovacao, limite_atencao):
    """Classifica a amostra conforme limites operacionais definidos."""

    if percentual_inconsistencia <= limite_aprovacao:
        return "APROVADO"

    if percentual_inconsistencia <= limite_atencao:
        return "ATENÇÃO"

    return "POSSÍVEL FALHA DE IMPRESSÃO"


def obter_observacao_automatica(status):
    """Retorna a observação automática conforme status da inspeção."""

    if status == "APROVADO":
        return "Amostra dentro dos parâmetros definidos."

    if status == "ATENÇÃO":
        return "Amostra requer avaliação do operador."

    return (
        "Possível falha de impressão detectada. Recomenda-se verificar máquina, "
        "clichê, tinta, pressão e registro."
    )


def processar_inspecao(
    imagem_padrao,
    imagem_maquina,
    limiar_diferenca,
    area_minima,
    limite_aprovacao,
    limite_atencao,
):
    """Executa o fluxo de inspeção visual com OpenCV."""

    amostra_padrao = redimensionar_para_largura(imagem_padrao, 800)
    amostra_maquina = redimensionar_para_largura(imagem_maquina, 800)

    altura_padrao, largura_padrao = amostra_padrao.shape[:2]
    amostra_maquina = cv2.resize(
        amostra_maquina,
        (largura_padrao, altura_padrao),
        interpolation=cv2.INTER_AREA,
    )

    cinza_padrao = cv2.cvtColor(amostra_padrao, cv2.COLOR_BGR2GRAY)
    cinza_maquina = cv2.cvtColor(amostra_maquina, cv2.COLOR_BGR2GRAY)

    cinza_padrao = cv2.GaussianBlur(cinza_padrao, (5, 5), 0)
    cinza_maquina = cv2.GaussianBlur(cinza_maquina, (5, 5), 0)

    mapa_diferencas = cv2.absdiff(cinza_padrao, cinza_maquina)
    _, mascara = cv2.threshold(
        mapa_diferencas,
        int(limiar_diferenca),
        255,
        cv2.THRESH_BINARY,
    )

    kernel = np.ones((3, 3), np.uint8)
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, kernel, iterations=1)

    contornos, _ = cv2.findContours(
        mascara,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    mascara_filtrada = np.zeros_like(mascara)
    resultado_circulado = amostra_maquina.copy()
    quantidade_regioes = 0

    for contorno in contornos:
        area = cv2.contourArea(contorno)

        if area < int(area_minima):
            continue

        quantidade_regioes += 1
        cv2.drawContours(mascara_filtrada, [contorno], -1, 255, thickness=cv2.FILLED)

        (x, y), raio = cv2.minEnclosingCircle(contorno)
        centro = (int(x), int(y))
        raio = max(int(raio), 8)
        cv2.circle(resultado_circulado, centro, raio, (0, 0, 255), 3)
        cv2.putText(
            resultado_circulado,
            str(quantidade_regioes),
            (centro[0] + raio + 6, centro[1]),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2,
        )

    percentual = (cv2.countNonZero(mascara_filtrada) / mascara_filtrada.size) * 100
    status = classificar_status(percentual, limite_aprovacao, limite_atencao)

    return {
        "percentual": percentual,
        "quantidade_regioes": quantidade_regioes,
        "status": status,
        "mascara": mascara_filtrada,
        "resultado_circulado": resultado_circulado,
        "amostra_padrao": amostra_padrao,
        "amostra_maquina": amostra_maquina,
    }


# ==================================================
# TELAS E SEÇÕES
# ==================================================

def tela_login():
    """Renderiza a tela de login com card visível no lado direito."""

    st.markdown('<div class="login-page">', unsafe_allow_html=True)

    coluna_esquerda, coluna_login = st.columns([1.55, 0.75])

    with coluna_esquerda:
        st.empty()

    with coluna_login:
        with st.form("login_form", clear_on_submit=False):
            st.markdown("<h1 class='login-title'>Liner Vision</h1>", unsafe_allow_html=True)
            st.markdown(
                "<p class='login-subtitle'>Inspeção Visual de Impressão Flexográfica</p>",
                unsafe_allow_html=True,
            )
            st.markdown("<div class='login-icon'>🔒</div>", unsafe_allow_html=True)
            st.markdown("<h2 class='login-heading'>Acesso ao sistema</h2>", unsafe_allow_html=True)
            st.markdown(
                "<p class='login-subtitle'>Informe suas credenciais para continuar.</p>",
                unsafe_allow_html=True,
            )

            usuario = st.text_input("Usuário", placeholder="Digite seu usuário", key="login_user")
            senha = st.text_input("Senha", type="password", placeholder="Digite sua senha", key="login_pass")
            entrar = st.form_submit_button("Entrar", use_container_width=True)

            st.markdown(
                "<div class='login-footer'>Liner Plásticos | Criado por Matheus F. Moreira</div>",
                unsafe_allow_html=True,
            )

        if entrar:
            if verificar_login(usuario, senha):
                st.session_state["logado"] = True
                st.session_state["usuario"] = usuario
                st.rerun()
            else:
                st.error("Usuário ou senha inválidos.")

    st.markdown("</div>", unsafe_allow_html=True)


def painel_lateral_parametros():
    """Renderiza a sidebar com parâmetros de verificação."""

    st.sidebar.markdown("## Parâmetros de verificação")
    st.sidebar.markdown(
        """
        <p class="sidebar-help">
        Antes de executar a inspeção, ajuste as configurações abaixo.
        Elas controlam a sensibilidade do sistema na comparação entre a
        amostra padrão aprovada e a amostra coletada na máquina.
        </p>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.markdown("### Operação")
    linha = st.sidebar.selectbox("Linha de produção", ["Colorflex", "G4 - 01", "G4 - 02"])

    st.sidebar.markdown("### Sensibilidade")
    limiar = st.sidebar.slider("Limiar de diferença", 1, 100, 30)
    st.sidebar.markdown(
        "<p class='sidebar-help'>Controla a sensibilidade da comparação. Valores menores detectam diferenças mais sutis.</p>",
        unsafe_allow_html=True,
    )

    area_minima = st.sidebar.number_input("Área mínima de inconsistência", 10, 2000, 100, step=10)
    st.sidebar.markdown(
        "<p class='sidebar-help'>Ignora regiões muito pequenas para reduzir falsos alarmes.</p>",
        unsafe_allow_html=True,
    )

    limite_aprovacao = st.sidebar.number_input("Limite para aprovação (%)", 0.1, 10.0, 1.0, step=0.1)
    st.sidebar.markdown(
        "<p class='sidebar-help'>Percentual máximo para considerar a amostra aprovada.</p>",
        unsafe_allow_html=True,
    )

    limite_atencao = st.sidebar.number_input("Limite para atenção (%)", 0.1, 20.0, 2.0, step=0.1)
    st.sidebar.markdown(
        "<p class='sidebar-help'>Acima desse limite, o sistema indica possível falha de impressão.</p>",
        unsafe_allow_html=True,
    )

    return {
        "linha": linha,
        "limiar": limiar,
        "area_minima": area_minima,
        "limite_aprovacao": limite_aprovacao,
        "limite_atencao": limite_atencao,
    }


def secao_cabecalho(linha):
    """Renderiza o cabeçalho da tela principal e o botão de saída."""

    coluna_header, coluna_sair = st.columns([0.84, 0.16])

    with coluna_header:
        st.markdown(
            f"""
            <div class="header-card">
                <h1>Liner Vision — Inspeção Visual de Impressão Flexográfica</h1>
                <p>Comparação entre amostra padrão aprovada e amostra coletada na máquina.</p>
                <p>Operador: <b>{st.session_state["usuario"]}</b> | Linha: <b>{linha}</b></p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with coluna_sair:
        st.markdown("<div class='logout-wrap'>", unsafe_allow_html=True)
        st.write("")
        if st.button("Sair", use_container_width=True):
            logout()
        st.markdown("</div>", unsafe_allow_html=True)


def secao_observacoes():
    """Renderiza o card de observações do registro."""

    st.markdown('<div class="section-title">Observações do Registro</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="content-card">
            <h3>Registro operacional</h3>
            <p>Registre informações sobre clichê, tinta, pressão, registro, substrato ou condição da máquina.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    return st.text_area(
        "Observações do Registro",
        placeholder="Exemplo: verificar pressão do lado esquerdo, tinta com variação ou possível falha de registro.",
        label_visibility="collapsed",
        height=92,
    )


def secao_uploads():
    """Renderiza a seção de upload das amostras e o botão de inspeção."""

    st.markdown("<h2 class='section-title'>Imagens da inspeção</h2>", unsafe_allow_html=True)
    coluna_padrao, coluna_maquina = st.columns(2)

    with coluna_padrao:
        st.markdown(
            """
            <div class="upload-card-header">
                <h3>Amostra Padrão</h3>
                <p>Imagem de referência liberada pela qualidade.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        aba_upload_padrao, aba_camera_padrao = st.tabs(
            ["Carregar imagem do computador", "Tirar foto pela câmera"]
        )

        with aba_upload_padrao:
            upload_padrao = st.file_uploader(
                "Selecionar imagem da Amostra Padrão",
                type=["png", "jpg", "jpeg"],
                key="upload_padrao",
                label_visibility="collapsed",
            )

        with aba_camera_padrao:
            foto_padrao = st.camera_input(
                "Tirar foto da Amostra Padrão",
                key="camera_padrao",
                label_visibility="collapsed",
            )

    with coluna_maquina:
        st.markdown(
            """
            <div class="upload-card-header">
                <h3>Amostra Coletada</h3>
                <p>Imagem coletada diretamente da impressora flexográfica.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        aba_upload_maquina, aba_camera_maquina = st.tabs(
            ["Carregar imagem do computador", "Tirar foto pela câmera"]
        )

        with aba_upload_maquina:
            upload_maquina = st.file_uploader(
                "Selecionar imagem da Amostra Coletada",
                type=["png", "jpg", "jpeg"],
                key="upload_maquina",
                label_visibility="collapsed",
            )

        with aba_camera_maquina:
            foto_maquina = st.camera_input(
                "Tirar foto da Amostra Coletada",
                key="camera_maquina",
                label_visibility="collapsed",
            )

    executar = st.button("Executar Inspeção", type="primary", use_container_width=True)

    amostra_padrao = foto_padrao if foto_padrao is not None else upload_padrao
    amostra_maquina = foto_maquina if foto_maquina is not None else upload_maquina

    return amostra_padrao, amostra_maquina, executar


def _classe_status_card(status):
    """Define a classe CSS do card de status."""

    if status == "APROVADO":
        return "status-approved"

    if status == "ATENÇÃO":
        return "status-attention"

    return "status-failure"


def _formatar_percentual(valor):
    """Formata percentual com vírgula decimal."""

    return f"{valor:.2f}%".replace(".", ",")


def secao_resultados(resultado):
    """Renderiza os cards de resultado da inspeção visual."""

    st.markdown('<div class="section-title">Resultado da inspeção visual</div>', unsafe_allow_html=True)

    coluna_percentual, coluna_regioes, coluna_status = st.columns(3)

    with coluna_percentual:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">Inconsistência visual</div>
                <div class="metric-value">{_formatar_percentual(resultado["percentual"])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with coluna_regioes:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">Regiões inconsistentes</div>
                <div class="metric-value">{resultado["quantidade_regioes"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with coluna_status:
        classe = _classe_status_card(resultado["status"])
        st.markdown(
            f"""
            <div class="status-card {classe}">
                <div class="metric-title">Status da inspeção</div>
                <div class="metric-value" style="font-size:1.35rem;">{resultado["status"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    observacao = obter_observacao_automatica(resultado["status"])
    if resultado["status"] == "APROVADO":
        st.success(observacao)
    elif resultado["status"] == "ATENÇÃO":
        st.warning(observacao)
    else:
        st.error(observacao)


def secao_imagens_comparadas(resultado):
    """Renderiza as imagens comparadas em abas com rótulos padronizados."""

    st.markdown('<div class="section-title">Imagens comparadas</div>', unsafe_allow_html=True)
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "📋 Amostra Padrão",
            "🏭 Amostra Coletada",
            "🎭 Máscara de inconsistências",
            "🔴 Resultado com inconsistências circuladas",
        ]
    )

    with tab1:
        st.image(
            converter_bgr_para_rgb(resultado["amostra_padrao"]),
            caption="Amostra Padrão",
            use_container_width=True,
        )

    with tab2:
        st.image(
            converter_bgr_para_rgb(resultado["amostra_maquina"]),
            caption="Amostra Coletada",
            use_container_width=True,
        )

    with tab3:
        st.image(
            resultado["mascara"],
            caption="Máscara de inconsistências",
            channels="GRAY",
            use_container_width=True,
        )

    with tab4:
        st.image(
            converter_bgr_para_rgb(resultado["resultado_circulado"]),
            caption="Resultado com inconsistências circuladas",
            use_container_width=True,
        )


def tela_principal():
    """Renderiza a tela principal do sistema."""

    parametros = painel_lateral_parametros()
    secao_cabecalho(parametros["linha"])
    observacoes = secao_observacoes()
    upload_padrao, upload_maquina, executar = secao_uploads()

    if executar:
        imagem_padrao = carregar_imagem_upload(upload_padrao)
        imagem_maquina = carregar_imagem_upload(upload_maquina)

        if imagem_padrao is None or imagem_maquina is None:
            st.warning("Envie a amostra padrão aprovada e a amostra coletada na máquina antes de executar.")
            return

        with st.spinner("Processando inspeção visual..."):
            resultado = processar_inspecao(
                imagem_padrao,
                imagem_maquina,
                parametros["limiar"],
                parametros["area_minima"],
                parametros["limite_aprovacao"],
                parametros["limite_atencao"],
            )

        st.session_state["resultado_atual"] = resultado
        st.session_state["observacao_atual"] = observacoes

    if st.session_state.get("resultado_atual") is not None:
        secao_resultados(st.session_state["resultado_atual"])
        secao_imagens_comparadas(st.session_state["resultado_atual"])


def main():
    """Controla o fluxo geral do app."""

    inicializar_estado()

    if not st.session_state["logado"]:
        css_login()
        tela_login()
        return

    css_sistema()
    tela_principal()


if __name__ == "__main__":
    main()
