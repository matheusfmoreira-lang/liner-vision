"""
Liner Vision - Inspeção Visual de Impressão Flexográfica
Sistema profissional para inspeção de qualidade em impressão flexográfica.
"""

import base64
from pathlib import Path

import cv2
import numpy as np
import streamlit as st

from src.inspecao import (
    AREA_MINIMA_INCONSISTENCIA_PADRAO,
    LIMIAR_DIFERENCA_PADRAO,
    LIMITE_APROVACAO_PADRAO,
    LIMITE_ATENCAO_PADRAO,
    executar_inspecao,
)
from src.relatorio import (
    obter_observacao_automatica,
    registrar_relatorio_csv,
    salvar_imagens_inspecao,
)


# ==================================================
# CONFIGURAÇÕES INICIAIS
# ==================================================

# Autenticação local provisória para testes.
# Em produção, substituir por banco de dados, hash de senha, Active Directory,
# OAuth ou outro mecanismo seguro de autenticação corporativa.
USUARIO_TESTE = "admin"
SENHA_TESTE = "admin123"

CAMINHO_IMAGEM_LOGIN = Path("assets") / "login_liner_full.png"


# ==================================================
# CSS GLOBAL E ESTILOS
# ==================================================

CSS_PRINCIPAL = """
<style>
    #MainMenu, footer, header, [data-testid="stDecoration"] {
        visibility: hidden;
        height: 0;
    }

    :root {
        --azul-escuro: #003B71;
        --azul-medio: #0067B1;
        --azul-claro: #E8F3FF;
        --branco: #FFFFFF;
        --fundo: #F4F7FA;
        --texto: #111827;
        --texto-cinza: #4B5563;
        --borda: #D1D5DB;
        --verde: #16A34A;
        --verde-claro: #DCFCE7;
        --verde-texto: #166534;
        --amarelo: #FACC15;
        --amarelo-claro: #FEF9C3;
        --amarelo-texto: #854D0E;
        --vermelho: #DC2626;
        --vermelho-claro: #FEE2E2;
        --vermelho-texto: #991B1B;
    }

    .stApp {
        background: var(--fundo);
        color: var(--texto);
    }

    .block-container {
        max-width: 1240px;
        padding-top: 1.1rem;
        padding-bottom: 2rem;
    }

    h1, h2, h3, p, label, span {
        letter-spacing: 0;
    }

    div[data-testid="stTextInput"] label,
    div[data-testid="stCheckbox"] label,
    div[data-testid="stNumberInput"] label,
    div[data-testid="stSlider"] label,
    div[data-testid="stFileUploader"] label {
        color: var(--texto);
        font-weight: 700;
    }

    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input {
        min-height: 46px;
        background: var(--branco);
        color: var(--texto);
        border: 1px solid var(--borda);
        border-radius: 10px;
        box-shadow: none;
    }

    div[data-testid="stTextInput"] input:focus,
    div[data-testid="stNumberInput"] input:focus {
        border-color: var(--azul-medio);
        box-shadow: 0 0 0 3px rgba(0, 103, 177, 0.14);
    }

    [data-testid="stBaseButton-primary"] {
        min-height: 46px;
        background: var(--azul-medio);
        color: var(--branco);
        border: 1px solid var(--azul-medio);
        border-radius: 10px;
        font-weight: 800;
        box-shadow: 0 10px 22px rgba(0, 103, 177, 0.22);
    }

    [data-testid="stBaseButton-primary"]:hover {
        background: var(--azul-escuro);
        border-color: var(--azul-escuro);
        color: var(--branco);
    }

    [data-testid="stBaseButton-secondary"] {
        min-height: 42px;
        background: var(--branco);
        color: var(--azul-escuro);
        border: 1px solid #A9C4DA;
        border-radius: 10px;
        font-weight: 750;
        box-shadow: none;
    }

    [data-testid="stBaseButton-secondary"]:hover {
        background: var(--azul-claro);
        color: var(--azul-escuro);
        border-color: var(--azul-medio);
    }

    [data-testid="stSidebar"] {
        background: var(--azul-escuro);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span {
        color: #F8FBFF;
    }

    [data-testid="stSidebar"] .stNumberInput input {
        background: var(--branco);
        color: var(--texto);
        border-color: #B7CBDD;
    }

    .sidebar-text {
        color: #D7E9F8;
        font-size: 0.92rem;
        line-height: 1.45;
        margin: 8px 0 20px 0;
    }

    .sidebar-param-help {
        color: #D7E9F8;
        font-size: 0.82rem;
        line-height: 1.35;
        margin: -8px 0 12px 0;
    }

    .main-header {
        background: var(--azul-escuro);
        color: var(--branco);
        padding: 24px 28px;
        border-radius: 18px;
        margin-bottom: 16px;
        box-shadow: 0 16px 38px rgba(0, 59, 113, 0.18);
    }

    .main-header h1 {
        margin: 0 0 8px 0;
        font-size: 1.9rem;
        line-height: 1.2;
        font-weight: 850;
    }

    .main-header p {
        margin: 0;
        color: #D7E9F8;
        font-size: 1rem;
    }

    .section-title {
        color: var(--azul-escuro);
        font-weight: 850;
        font-size: 1.16rem;
        margin: 6px 0 12px 0;
    }

    .upload-card {
        background: var(--branco);
        border: 1px solid var(--borda);
        border-radius: 16px;
        padding: 18px;
        box-shadow: 0 8px 28px rgba(15, 23, 42, 0.06);
    }

    .upload-title {
        color: var(--azul-escuro);
        font-weight: 800;
        margin-bottom: 6px;
    }

    .upload-help {
        color: var(--texto-cinza);
        font-size: 0.9rem;
        margin-bottom: 10px;
    }

    [data-testid="stFileUploader"] section {
        background: #FBFDFF;
        border: 1.5px dashed #9DC4E8;
        border-radius: 14px;
    }

    .result-card {
        background: #FFFFFF;
        border: 1.5px solid #D1D5DB;
        border-radius: 16px;
        padding: 24px;
        min-height: 142px;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
    }

    .result-label {
        color: #6B7280;
        font-size: 0.9rem;
        font-weight: 800;
        margin-bottom: 10px;
    }

    .result-value {
        color: #003B71;
        font-size: 2.15rem;
        line-height: 1.15;
        font-weight: 900;
    }

    .status-card {
        border-radius: 16px;
        padding: 24px;
        min-height: 142px;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
    }

    .status-approved {
        background: #DCFCE7;
        border: 1.5px solid #16A34A;
        color: #166534;
    }

    .status-attention {
        background: #FEF9C3;
        border: 1.5px solid #FACC15;
        color: #854D0E;
    }

    .status-failure {
        background: #FEE2E2;
        border: 1.5px solid #DC2626;
        color: #991B1B;
    }

    .status-card .result-label,
    .status-card .result-value {
        color: inherit;
        opacity: 1;
    }

    .observation-card {
        border-radius: 14px;
        padding: 16px 18px;
        margin-top: 14px;
        font-weight: 650;
        line-height: 1.45;
    }

    [data-testid="stTabs"] button {
        color: var(--azul-escuro);
        font-weight: 700;
    }
</style>
"""


def codificar_imagem_base64(caminho_imagem):
    """Codifica a imagem institucional para uso como fundo da tela de login."""

    if not caminho_imagem.exists():
        return ""

    return base64.b64encode(caminho_imagem.read_bytes()).decode("utf-8")


def aplicar_estilo_global():
    """Aplica estilos CSS globais para toda a aplicação."""

    st.markdown(CSS_PRINCIPAL, unsafe_allow_html=True)


def estilo_login():
    """Aplica CSS específico para a tela de login sem rolagem."""

    imagem_base64 = codificar_imagem_base64(CAMINHO_IMAGEM_LOGIN)
    fundo = (
        f"background-image: url('data:image/png;base64,{imagem_base64}');"
        if imagem_base64
        else "background: #003B71;"
    )

    st.markdown(
        f"""
        <style>
            html, body, .stApp {{
                margin: 0;
                padding: 0;
                height: 100%;
                overflow: hidden;
            }}

            .stApp {{
                {fundo}
                background-size: cover;
                background-position: center center;
                background-repeat: no-repeat;
            }}

            #MainMenu, footer, header, [data-testid="stDecoration"],
            [data-testid="stSidebar"] {{
                display: none;
            }}

            .block-container {{
                max-width: 100vw !important;
                width: 100vw !important;
                height: 100vh !important;
                padding: 0 !important;
                margin: 0 !important;
                overflow: hidden;
            }}

            .login-container {{
                position: relative;
                height: 100vh;
                width: 100vw;
                overflow: hidden;
            }}

            div[data-testid="stHorizontalBlock"] {{
                height: 100vh;
                align-items: center;
            }}

            .login-card-title {{
                width: 420px;
                margin: 0 auto;
                box-sizing: border-box;
                background: rgba(255, 255, 255, 0.96);
                border: 1px solid rgba(255, 255, 255, 0.6);
                border-bottom: 0;
                border-radius: 24px 24px 0 0;
                padding: 36px 36px 12px 36px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                text-align: center;
            }}

            .login-card-title h1 {{
                margin: 0;
                color: #003B71;
                font-size: 30px;
                line-height: 1.1;
                font-weight: 850;
            }}

            .login-card-title .subtitle-system {{
                color: #4B5563;
                font-size: 14px;
                margin: 6px 0 18px 0;
            }}

            .login-lock {{
                width: 48px;
                height: 48px;
                border-radius: 999px;
                background: #E8F3FF;
                color: #0067B1;
                display: inline-flex;
                align-items: center;
                justify-content: center;
                font-size: 24px;
                margin-bottom: 14px;
            }}

            .login-card-title h2 {{
                margin: 0;
                color: #0B2F5B;
                font-size: 24px;
                line-height: 1.2;
                font-weight: 800;
                text-transform: uppercase;
            }}

            .login-card-title p {{
                margin: 10px 0 0 0;
                color: #4B5563;
                font-size: 15px;
                line-height: 1.45;
            }}

            div[data-testid="stForm"] {{
                width: 420px;
                margin: 0 auto;
                box-sizing: border-box;
                padding: 16px 36px 36px 36px;
                background: rgba(255, 255, 255, 0.96);
                border: 1px solid rgba(255, 255, 255, 0.6);
                border-top: 0;
                border-radius: 0 0 24px 24px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            }}

            div[data-testid="stTextInput"] label,
            div[data-testid="stCheckbox"] label {{
                color: #374151;
                font-weight: 700;
                text-transform: uppercase;
                font-size: 13px;
            }}

            div[data-testid="stCheckbox"] label {{
                text-transform: none;
                font-size: 14px;
            }}

            div[data-testid="stTextInput"] input {{
                min-height: 44px;
                background: #FFFFFF;
                color: #111827;
                border: 1px solid #D1D5DB;
                border-radius: 10px;
                padding: 10px 14px;
            }}

            div[data-testid="stTextInput"] input:focus {{
                border-color: #0067B1;
                box-shadow: 0 0 0 2px rgba(0, 103, 177, 0.14);
            }}

            [data-testid="stBaseButton-primary"] {{
                width: 100%;
                min-height: 46px;
                background: #0067B1;
                color: #FFFFFF;
                border: 0;
                border-radius: 10px;
                font-weight: 800;
                font-size: 16px;
            }}

            [data-testid="stBaseButton-primary"]:hover {{
                background: #003B71;
                color: #FFFFFF;
            }}

            .login-footer-text {{
                text-align: center;
                font-size: 11px;
                color: #6B7280;
                margin-top: 22px;
                padding-top: 14px;
                border-top: 1px solid #E5E7EB;
                line-height: 1.45;
            }}

            [data-testid="column"] {{
                position: static !important;
            }}

            @media (max-width: 700px) {{
                .login-card-title,
                div[data-testid="stForm"] {{
                    width: min(92vw, 420px);
                    padding-left: 26px;
                    padding-right: 26px;
                }}
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def carregar_upload(upload):
    """Converte uma imagem enviada no Streamlit para o formato OpenCV."""

    # A imagem enviada pelo operador chega como bytes. O OpenCV utiliza um
    # array NumPy para decodificar e processar a amostra.
    bytes_amostra = np.frombuffer(upload.getvalue(), dtype=np.uint8)
    return cv2.imdecode(bytes_amostra, cv2.IMREAD_COLOR)


def converter_bgr_para_rgb(amostra_bgr):
    """Converte imagem BGR do OpenCV para RGB, formato esperado pela interface."""

    return cv2.cvtColor(amostra_bgr, cv2.COLOR_BGR2RGB)


def inicializar_estado():
    """Inicializa as variáveis de sessão necessárias para o sistema."""

    if "logado" not in st.session_state:
        st.session_state["logado"] = False


def verificar_login(usuario, senha):
    """Verifica as credenciais temporárias do operador."""

    return usuario == USUARIO_TESTE and senha == SENHA_TESTE


def logout():
    """Realiza o logout do sistema."""

    st.session_state["logado"] = False
    st.session_state.pop("usuario_logado", None)
    st.session_state.pop("lembrar_acesso", None)
    st.rerun()


def tela_login():
    """Exibe a tela de login posicionada à direita sobre o fundo institucional."""

    estilo_login()

    # As colunas posicionam o card mais à direita da imagem institucional,
    # mantendo o formulário estável e sem sobreposição direta sobre a arte.
    st.markdown('<div class="login-container">', unsafe_allow_html=True)
    coluna_esquerda, coluna_centro, coluna_direita = st.columns([1.45, 1, 0.35])

    with coluna_centro:
        st.markdown(
            """
            <div class="login-card-title">
                <h1>Liner Vision</h1>
                <div class="subtitle-system">Inspeção Visual de Impressão Flexográfica</div>
                <div class="login-lock">🔒</div>
                <h2>Acesso ao sistema</h2>
                <p>Informe suas credenciais para acessar o Liner Vision.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("login_form", clear_on_submit=False):
            usuario = st.text_input("Usuário", placeholder="Digite seu usuário")
            senha = st.text_input("Senha", type="password", placeholder="Digite sua senha")
            lembrar = st.checkbox("Lembrar acesso")
            entrar = st.form_submit_button("Entrar", use_container_width=True)

            st.markdown(
                """
                <div class="login-footer-text">
                    Liner Plásticos | Transformando qualidade em soluções<br>
                    © 2025 Liner Plásticos. Todos os direitos reservados.<br>
                    Criado por Matheus F. Moreira
                </div>
                """,
                unsafe_allow_html=True,
            )

        if entrar:
            if verificar_login(usuario, senha):
                st.session_state["logado"] = True
                st.session_state["usuario_logado"] = usuario
                st.session_state["lembrar_acesso"] = lembrar
                st.rerun()
            else:
                st.error("Usuário ou senha inválidos.")

    st.markdown("</div>", unsafe_allow_html=True)


def painel_parametros():
    """Exibe o painel de parâmetros na sidebar com textos corrigidos."""

    st.sidebar.markdown("### ⚙️ Parâmetros de verificação")
    st.sidebar.markdown(
        "Antes de executar a inspeção, ajuste as configurações abaixo. "
        "Eles controlam a sensibilidade do sistema na comparação entre a "
        "amostra padrão e a amostra retirada em máquina."
    )

    limiar_diferenca = st.sidebar.slider(
        "Limiar de diferença",
        min_value=1,
        max_value=100,
        value=LIMIAR_DIFERENCA_PADRAO,
        step=1,
    )
    st.sidebar.caption(
        "Controle a sensibilidade da comparação. Valores menores detectam diferenças mais sutis."
    )

    area_minima = st.sidebar.number_input(
        "Área mínima de inconsistência",
        min_value=10,
        max_value=2000,
        value=AREA_MINIMA_INCONSISTENCIA_PADRAO,
        step=10,
    )
    st.sidebar.caption("Ignore regiões muito pequenas para reduzir alarmes falsos.")

    limite_aprovacao = st.sidebar.number_input(
        "Limite para aprovação (%)",
        min_value=0.1,
        max_value=10.0,
        value=LIMITE_APROVACAO_PADRAO,
        step=0.1,
        format="%.1f",
    )
    st.sidebar.caption("Percentual máximo para classificação da amostra como aprovada.")

    limite_atencao = st.sidebar.number_input(
        "Limite para atenção (%)",
        min_value=0.1,
        max_value=20.0,
        value=LIMITE_ATENCAO_PADRAO,
        step=0.1,
        format="%.1f",
    )
    st.sidebar.caption("Acima desse limite, o sistema indica possível falha de impressão.")

    if limite_atencao < limite_aprovacao:
        st.sidebar.warning("O limite para atenção deve ser maior ou igual ao limite para aprovação.")

    return {
        "limiar_diferenca": limiar_diferenca,
        "area_minima": int(area_minima),
        "limite_aprovacao": limite_aprovacao,
        "limite_atencao": limite_atencao,
    }


def painel_upload():
    """Exibe os uploaders de imagens."""

    st.markdown('<div class="section-title">Imagens da inspeção</div>', unsafe_allow_html=True)
    coluna_padrao, coluna_maquina = st.columns(2)

    with coluna_padrao:
        st.markdown(
            """
            <div class="upload-card">
                <div class="upload-title">Amostra padrão</div>
                <div class="upload-help">Referência visual liberada pela qualidade.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        upload_padrao = st.file_uploader(
            "Selecionar amostra padrão",
            type=["png", "jpg", "jpeg"],
            key="upload_padrao",
            label_visibility="collapsed",
        )

    with coluna_maquina:
        st.markdown(
            """
            <div class="upload-card">
                <div class="upload-title">Amostra retirada em máquina</div>
                <div class="upload-help">Imagem retirada da impressora flexográfica.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        upload_maquina = st.file_uploader(
            "Selecionar amostra retirada em máquina",
            type=["png", "jpg", "jpeg"],
            key="upload_maquina",
            label_visibility="collapsed",
        )

    return upload_padrao, upload_maquina


def obter_classe_status(status):
    """Define a classe CSS conforme o status da inspeção."""

    if status == "APROVADO":
        return "status-approved"

    if status == "ATENÇÃO":
        return "status-attention"

    return "status-failure"


def formatar_percentual(valor):
    """Formata o percentual usando vírgula decimal para leitura operacional."""

    return f"{valor:.2f}%".replace(".", ",")


def painel_resultados(resultado, observacao):
    """Exibe os resultados da inspeção visual com textos corrigidos."""

    status = resultado["status_inspecao"]
    classe_status = obter_classe_status(status)

    st.markdown(
        '<div class="section-title">Resultado da inspeção visual</div>',
        unsafe_allow_html=True,
    )
    coluna_percentual, coluna_quantidade, coluna_status = st.columns(3)

    with coluna_percentual:
        percentual = formatar_percentual(resultado["percentual_inconsistencia"])
        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-label">📊 Inconsistência visual</div>
                <div class="result-value">{percentual}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with coluna_quantidade:
        quantidade = resultado["quantidade_inconsistencias"]
        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-label">📍 Regiões inconsistentes</div>
                <div class="result-value">{quantidade}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with coluna_status:
        if status == "APROVADO":
            icone = "✅"
        elif status == "ATENÇÃO":
            icone = "⚠️"
        else:
            icone = "❌"

        st.markdown(
            f"""
            <div class="status-card {classe_status}">
                <div class="result-label">{icone} Status da inspeção:</div>
                <div class="result-value">{status}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if status == "APROVADO":
        st.success(f"✅ {observacao}")
    elif status == "ATENÇÃO":
        st.warning(f"⚠️ {observacao}")
    else:
        st.error(f"❌ {observacao}")


def painel_imagens_comparadas(amostra_padrao, amostra_maquina, resultado):
    """Exibe as imagens comparadas em abas com textos corretos."""

    st.markdown('<div class="section-title">Imagens comparadas</div>', unsafe_allow_html=True)
    aba_padrao, aba_maquina, aba_mascara, aba_resultado = st.tabs(
        [
            "📋 Amostra padrão",
            "🏭 Amostra retirada em máquina",
            "🎭 Máscara de inconsistências",
            "🔴 Resultado com inconsistências circuladas",
        ]
    )

    with aba_padrao:
        st.image(
            converter_bgr_para_rgb(amostra_padrao),
            caption="Amostra padrão - Imagem de referência",
            use_container_width=True,
        )

    with aba_maquina:
        st.image(
            converter_bgr_para_rgb(amostra_maquina),
            caption="Amostra retirada em máquina - Imagem a ser inspecionada",
            use_container_width=True,
        )

    with aba_mascara:
        st.image(
            resultado["mascara_inconsistencias"],
            caption="Máscara de inconsistências - Regiões com diferenças detectadas",
            channels="GRAY",
            use_container_width=True,
        )

    with aba_resultado:
        st.image(
            converter_bgr_para_rgb(resultado["resultado_inspecao_visual"]),
            caption="Resultado com inconsistências circuladas - Regiões destacadas em vermelho",
            use_container_width=True,
        )


def tela_principal():
    """Exibe a tela principal do sistema após login."""

    aplicar_estilo_global()
    parametros = painel_parametros()

    coluna_cabecalho, coluna_sair = st.columns([0.82, 0.18])
    with coluna_cabecalho:
        st.markdown(
            """
            <div class="main-header">
                <h1>Liner Vision — Inspeção Visual de Impressão Flexográfica</h1>
                <p>Comparação entre amostra padrão e amostra retirada em máquina.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with coluna_sair:
        st.write("")
        st.write("")
        if st.button("Sair", use_container_width=True):
            logout()

    st.success("Login realizado com sucesso. Área principal do sistema carregada.")

    imagem_padrao, imagem_maquina = painel_upload()

    executar = st.button(
        "Executar inspeção visual",
        type="primary",
        use_container_width=True,
    )

    if not executar:
        st.info("Envie as duas amostras e execute a inspeção visual.")
        return

    if imagem_padrao is None or imagem_maquina is None:
        st.error("Envie a amostra padrão e a amostra retirada em máquina.")
        return

    if parametros["limite_atencao"] < parametros["limite_aprovacao"]:
        st.error("Corrija os limites de aprovação e atenção antes de executar a inspeção.")
        return

    amostra_padrao = carregar_upload(imagem_padrao)
    amostra_maquina = carregar_upload(imagem_maquina)

    if amostra_padrao is None or amostra_maquina is None:
        st.error("Não foi possível carregar uma das amostras enviadas.")
        return

    with st.spinner("Processando inspeção visual..."):
        resultado = executar_inspecao(
            amostra_padrao_aprovada=amostra_padrao,
            amostra_maquina=amostra_maquina,
            limiar_diferenca=parametros["limiar_diferenca"],
            area_minima=parametros["area_minima"],
            limite_aprovacao=parametros["limite_aprovacao"],
            limite_atencao=parametros["limite_atencao"],
        )

    arquivos_gerados = salvar_imagens_inspecao(
        resultado["mapa_diferencas"],
        resultado["mascara_inconsistencias"],
        resultado["resultado_inspecao_visual"],
    )
    caminho_relatorio_csv, registro_csv = registrar_relatorio_csv(
        nome_amostra_padrao=imagem_padrao.name,
        nome_amostra_maquina=imagem_maquina.name,
        percentual_inconsistencia=resultado["percentual_inconsistencia"],
        quantidade_inconsistencias=resultado["quantidade_inconsistencias"],
        status_inspecao=resultado["status_inspecao"],
        limiar_diferenca=parametros["limiar_diferenca"],
        area_minima=parametros["area_minima"],
    )

    observacao = registro_csv.get("observacao_automatica")
    if not observacao:
        observacao = obter_observacao_automatica(resultado["status_inspecao"])

    painel_resultados(resultado, observacao)
    painel_imagens_comparadas(amostra_padrao, amostra_maquina, resultado)

    with st.expander("Arquivos da inspeção"):
        for caminho in arquivos_gerados:
            st.write(str(caminho))
        st.write(str(caminho_relatorio_csv))


def main():
    """Função principal do sistema."""

    st.set_page_config(
        page_title="Liner Vision - Inspeção Visual",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="auto",
    )
    inicializar_estado()

    if st.session_state["logado"]:
        tela_principal()
    else:
        tela_login()


if __name__ == "__main__":
    main()
