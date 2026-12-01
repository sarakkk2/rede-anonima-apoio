
import streamlit as st
import uuid

from banco import criar_tabelas
from pareamento import (
    entrar_na_fila,
    consultar_pareamento,
    sair_da_fila
)

st.set_page_config(
    page_title="Conecta | Rede de Apoio",
    page_icon="💚",
    layout="wide"
)

# Criar banco de dados
criar_tabelas()

# Identificação temporária
if "usuario_id" not in st.session_state:
    st.session_state.usuario_id = str(uuid.uuid4())[:8]

if "sessao_id" not in st.session_state:
    st.session_state.sessao_id = str(uuid.uuid4())

if "tipo" not in st.session_state:
    st.session_state.tipo = None

if "status" not in st.session_state:
    st.session_state.status = "inicio"

# Visual
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #F3FAF5, #E8F3EC);
}
.block-container {
    max-width: 950px;
    padding-top: 3rem;
}
h1, h2, h3 {
    color: #185C39;
}
.stButton > button {
    background: #237447;
    color: white;
    border: none;
    border-radius: 12px;
    min-height: 45px;
    font-weight: bold;
}
.stButton > button:hover {
    background: #185C39;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# Cabeçalho
st.markdown("""
<div style="text-align:center;padding:20px;">
    <div style="font-size:48px;">💚</div>
    <h1>Conecta</h1>
    <p>Um espaço de acolhimento, respeito e escuta.</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# TELA INICIAL
if st.session_state.status == "inicio":

    st.subheader("Como podemos conectar você?")
    st.write("Escolha como deseja participar da rede.")

    opcao = st.radio(
        "Perfil:",
        [
            "🎓 Estudante — Quero receber apoio",
            "💚 Ouvinte — Quero oferecer apoio"
        ]
    )

    if st.button("Entrar na rede", use_container_width=True):

        tipo = (
            "estudante"
            if opcao.startswith("🎓")
            else "ouvinte"
        )

        st.session_state.tipo = tipo

        sala = entrar_na_fila(
            st.session_state.sessao_id,
            st.session_state.usuario_id,
            tipo
        )

        if sala:
            st.session_state.sala_id = sala
            st.session_state.status = "conectado"
        else:
            st.session_state.status = "aguardando"

        st.rerun()

# TELA DE ESPERA
elif st.session_state.status == "aguardando":

    st.subheader("💚 Estamos procurando alguém para conversar")

    st.info(
        "Você entrou na fila de espera. "
        "Assim que alguém com o perfil adequado estiver disponível, "
        "vocês serão conectados."
    )

    if st.button("Verificar conexão", use_container_width=True):

        status, sala = consultar_pareamento(
            st.session_state.sessao_id
        )

        if status == "conectado":
            st.session_state.sala_id = sala
            st.session_state.status = "conectado"
            st.rerun()

        elif status == "inativo":
            st.session_state.status = "inicio"
            st.warning("Sua sessão não está mais na fila.")

        else:
            st.warning("Ainda estamos procurando alguém.")

    if st.button("Cancelar espera"):
        sair_da_fila(st.session_state.sessao_id)
        st.session_state.status = "inicio"
        st.rerun()

# TELA DE CONEXÃO
elif st.session_state.status == "conectado":

    status, sala = consultar_pareamento(
        st.session_state.sessao_id
    )

    if status != "conectado":
        st.warning("Sua conexão foi encerrada.")
        st.session_state.status = "inicio"

    else:
        st.success("Vocês foram conectados!")

        st.markdown("""
        ### 🤝 Conexão estabelecida!

        Sua sala de acolhimento está pronta.

        O próximo passo será iniciar a conversa
        com seu parceiro anônimo.
        """)

        st.caption(
            "Seu identificador: "
            + st.session_state.usuario_id
        )

        st.info(
            "Lembre-se: esta plataforma oferece acolhimento "
            "entre colegas e não substitui ajuda profissional."
        )

st.divider()

st.markdown("""
<div style="text-align:center;color:#829487;font-size:13px;">
    💚 Conecta — Hackathon IFPI
    <br>
    Escutar também é uma forma de cuidar.
</div>
""", unsafe_allow_html=True)
