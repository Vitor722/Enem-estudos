"""
Agente de Estudos ENEM — Streamlit App
Instalar: pip install streamlit google-genai
Rodar:    streamlit run app.py
"""

import streamlit as st
import json
import random
import os
from google import genai

# ── Página ────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ENEM Estudos",
    page_icon="🎓",
    layout="centered",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=Inter:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

h1, h2, h3 {
    font-family: 'Syne', sans-serif !important;
}

.stApp {
    background: #0d0d0d;
    color: #f0f0f0;
}

.card {
    background: #1a1a1a;
    border: 1px solid #2a2a2a;
    border-radius: 16px;
    padding: 28px 32px;
    margin-bottom: 20px;
}

.badge {
    display: inline-block;
    background: #f0c040;
    color: #0d0d0d;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 12px;
    padding: 4px 12px;
    border-radius: 999px;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 16px;
}

.enunciado {
    font-size: 17px;
    line-height: 1.7;
    color: #e8e8e8;
    white-space: pre-wrap;
}

.alternativa-label {
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    color: #f0c040;
    font-size: 15px;
}

.placar-box {
    display: flex;
    gap: 16px;
    margin-bottom: 24px;
}

.placar-item {
    flex: 1;
    background: #1a1a1a;
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    border: 1px solid #2a2a2a;
}

.placar-num {
    font-family: 'Syne', sans-serif;
    font-size: 32px;
    font-weight: 800;
}

.placar-label {
    font-size: 12px;
    color: #888;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.explicacao-box {
    background: #111;
    border-left: 3px solid #f0c040;
    border-radius: 0 12px 12px 0;
    padding: 20px 24px;
    margin-top: 16px;
    font-size: 15px;
    line-height: 1.7;
    color: #ddd;
}

div[data-testid="stRadio"] label {
    font-size: 15px !important;
    color: #e0e0e0 !important;
}

div.stButton > button {
    background: #f0c040;
    color: #0d0d0d;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    border: none;
    border-radius: 10px;
    padding: 10px 28px;
    font-size: 15px;
    cursor: pointer;
    width: 100%;
}

div.stButton > button:hover {
    background: #ffd966;
}

.result-correct {
    background: #0f2b1a;
    border: 1px solid #1a5c35;
    border-radius: 12px;
    padding: 16px 20px;
    color: #4ade80;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 16px;
    margin-top: 12px;
}

.result-wrong {
    background: #2b0f0f;
    border: 1px solid #5c1a1a;
    border-radius: 12px;
    padding: 16px 20px;
    color: #f87171;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 16px;
    margin-top: 12px;
}
</style>
""", unsafe_allow_html=True)

# ── Banco de questões ─────────────────────────────────────────────────────────
QUESTOES = [
    {
        "id": 1, "materia": "Matemática", "ano": 2023,
        "enunciado": (
            "Uma loja oferece dois planos de pagamento para um produto que custa R$ 1.200,00:\n"
            "Plano A: 10% de desconto à vista.\n"
            "Plano B: sem entrada + 3 parcelas de R$ 420,00.\n\n"
            "A diferença entre o valor pago no Plano B e no Plano A é de:"
        ),
        "alternativas": {"A": "R$ 60,00", "B": "R$ 80,00", "C": "R$ 100,00", "D": "R$ 120,00", "E": "R$ 140,00"},
        "gabarito": "D",
    },
    {
        "id": 2, "materia": "Português", "ano": 2022,
        "enunciado": (
            "Leia o trecho:\n"
            "'A linguagem é a casa do ser.' (Heidegger)\n\n"
            "A figura de linguagem predominante nesse enunciado é:"
        ),
        "alternativas": {"A": "Hipérbole", "B": "Metonímia", "C": "Metáfora", "D": "Ironia", "E": "Eufemismo"},
        "gabarito": "C",
    },
    {
        "id": 3, "materia": "História", "ano": 2022,
        "enunciado": (
            "A Revolução Industrial, iniciada na Inglaterra no século XVIII, transformou "
            "profundamente as relações de trabalho. Entre as principais consequências sociais "
            "desse processo, destaca-se:"
        ),
        "alternativas": {
            "A": "A valorização do trabalho artesanal e manual.",
            "B": "A formação do proletariado urbano e as péssimas condições de trabalho.",
            "C": "A diminuição do êxodo rural e fortalecimento do campo.",
            "D": "A extinção do trabalho infantil nas fábricas.",
            "E": "O aumento da autonomia dos trabalhadores sobre a produção.",
        },
        "gabarito": "B",
    },
    {
        "id": 4, "materia": "Biologia", "ano": 2023,
        "enunciado": (
            "A fotossíntese é um processo fundamental para a vida na Terra.\n"
            "Equação: 6CO₂ + 6H₂O + luz → C₆H₁₂O₆ + 6O₂\n\n"
            "O oxigênio liberado nesse processo tem origem:"
        ),
        "alternativas": {
            "A": "Na decomposição do gás carbônico.",
            "B": "Na fotólise da água.",
            "C": "Na oxidação da glicose.",
            "D": "Na respiração celular das plantas.",
            "E": "Na decomposição da clorofila.",
        },
        "gabarito": "B",
    },
    {
        "id": 5, "materia": "Geografia", "ano": 2021,
        "enunciado": (
            "O fenômeno El Niño consiste no aquecimento anormal das águas superficiais "
            "do oceano Pacífico. No Brasil, seus efeitos mais comuns incluem:"
        ),
        "alternativas": {
            "A": "Chuvas excessivas no Nordeste e secas no Sul.",
            "B": "Secas no Nordeste e chuvas excessivas no Sul.",
            "C": "Aumento de temperatura uniforme em todo o território.",
            "D": "Redução das chuvas na Amazônia e aumento no Cerrado.",
            "E": "Efeitos apenas nas regiões costeiras do país.",
        },
        "gabarito": "B",
    },
]

# ── Estado da sessão ──────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "tela": "inicio",        # inicio | questao | resultado_parcial | fim
        "banco": [],
        "idx": 0,
        "acertos": 0,
        "erros": 0,
        "historico": [],
        "resposta_enviada": False,
        "explicacao": "",
        "resposta_usuario": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── Gemini ────────────────────────────────────────────────────────────────────
def get_client():
    key = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
    if not key:
        return None
    return genai.Client(api_key=key)

def explicar(q, resposta_usuario):
    client = get_client()
    if not client:
        return "⚠️ Chave Gemini não configurada. Adicione em `.streamlit/secrets.toml`."
    acertou = resposta_usuario == q["gabarito"]
    prompt = f"""
Você é um professor preparatório para o ENEM, didático e encorajador.

Questão de {q['materia']} (ENEM {q['ano']}):
{q['enunciado']}

Alternativas: {json.dumps(q['alternativas'], ensure_ascii=False)}
Gabarito: {q['gabarito']}
Resposta do aluno: {resposta_usuario} ({'CORRETA' if acertou else 'ERRADA'})

Explique em até 180 palavras:
1. Por que a alternativa {q['gabarito']} é correta.
2. {"Parabenize brevemente." if acertou else f"Por que a alternativa {resposta_usuario} está errada."}
3. Uma dica rápida de estudo sobre o tema.
"""
    r = client.models.generate_content(model="gemini-2.0-flash", contents=prompt)
    return r.text

# ── Tela: Início ──────────────────────────────────────────────────────────────
if st.session_state.tela == "inicio":
    st.markdown("# 🎓 Agente de Estudos")
    st.markdown("### Prepare-se para o ENEM com questões reais e explicações por IA.")
    st.markdown("---")

    materias = sorted({q["materia"] for q in QUESTOES})
    opcoes = ["Todas as matérias"] + materias
    escolha = st.selectbox("Escolha a matéria:", opcoes)

    if st.button("Começar →"):
        if escolha == "Todas as matérias":
            banco = QUESTOES.copy()
        else:
            banco = [q for q in QUESTOES if q["materia"] == escolha]
        random.shuffle(banco)
        st.session_state.banco = banco
        st.session_state.idx = 0
        st.session_state.acertos = 0
        st.session_state.erros = 0
        st.session_state.historico = []
        st.session_state.resposta_enviada = False
        st.session_state.explicacao = ""
        st.session_state.resposta_usuario = None
        st.session_state.tela = "questao"
        st.rerun()

# ── Tela: Questão ─────────────────────────────────────────────────────────────
elif st.session_state.tela == "questao":
    banco = st.session_state.banco
    idx = st.session_state.idx

    if idx >= len(banco):
        st.session_state.tela = "fim"
        st.rerun()

    q = banco[idx]
    total = len(banco)

    # Placar
    st.markdown(f"""
    <div class="placar-box">
        <div class="placar-item">
            <div class="placar-num" style="color:#4ade80">{st.session_state.acertos}</div>
            <div class="placar-label">Acertos</div>
        </div>
        <div class="placar-item">
            <div class="placar-num" style="color:#f87171">{st.session_state.erros}</div>
            <div class="placar-label">Erros</div>
        </div>
        <div class="placar-item">
            <div class="placar-num" style="color:#f0c040">{idx + 1}/{total}</div>
            <div class="placar-label">Questão</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Card da questão
    st.markdown(f"""
    <div class="card">
        <div class="badge">📚 {q['materia']} — ENEM {q['ano']}</div>
        <div class="enunciado">{q['enunciado']}</div>
    </div>
    """, unsafe_allow_html=True)

    # Alternativas
    opcoes_alt = [f"{k} — {v}" for k, v in q["alternativas"].items()]

    if not st.session_state.resposta_enviada:
        escolha_alt = st.radio("Escolha sua resposta:", opcoes_alt, index=None, key=f"radio_{idx}")

        if st.button("Confirmar resposta"):
            if escolha_alt is None:
                st.warning("Selecione uma alternativa antes de confirmar.")
            else:
                letra = escolha_alt[0]
                st.session_state.resposta_usuario = letra
                acertou = letra == q["gabarito"]
                if acertou:
                    st.session_state.acertos += 1
                else:
                    st.session_state.erros += 1
                st.session_state.historico.append({
                    "materia": q["materia"], "acertou": acertou
                })
                with st.spinner("🤖 Gemini explicando..."):
                    st.session_state.explicacao = explicar(q, letra)
                st.session_state.resposta_enviada = True
                st.rerun()
    else:
        # Mostrar resultado
        letra = st.session_state.resposta_usuario
        acertou = letra == q["gabarito"]

        # Destacar alternativas
        for k, v in q["alternativas"].items():
            if k == q["gabarito"]:
                st.markdown(f'<div class="result-correct">✅ ({k}) {v}</div>', unsafe_allow_html=True)
            elif k == letra and not acertou:
                st.markdown(f'<div class="result-wrong">❌ ({k}) {v}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<span style="color:#666">({k}) {v}</span>', unsafe_allow_html=True)

        # Explicação
        st.markdown(f'<div class="explicacao-box">🤖 <strong>Explicação do Gemini:</strong><br><br>{st.session_state.explicacao}</div>', unsafe_allow_html=True)

        st.markdown("")
        if st.button("Próxima questão →"):
            st.session_state.idx += 1
            st.session_state.resposta_enviada = False
            st.session_state.explicacao = ""
            st.session_state.resposta_usuario = None
            st.rerun()

# ── Tela: Fim ─────────────────────────────────────────────────────────────────
elif st.session_state.tela == "fim":
    total = st.session_state.acertos + st.session_state.erros
    pct = (st.session_state.acertos / total * 100) if total > 0 else 0

    st.markdown("# 🏁 Sessão Encerrada!")
    st.markdown(f"""
    <div class="placar-box">
        <div class="placar-item">
            <div class="placar-num" style="color:#4ade80">{st.session_state.acertos}</div>
            <div class="placar-label">Acertos</div>
        </div>
        <div class="placar-item">
            <div class="placar-num" style="color:#f87171">{st.session_state.erros}</div>
            <div class="placar-label">Erros</div>
        </div>
        <div class="placar-item">
            <div class="placar-num" style="color:#f0c040">{pct:.0f}%</div>
            <div class="placar-label">Aproveitamento</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if pct >= 70:
        st.success("🎉 Ótimo desempenho! Continue assim!")
    elif pct >= 50:
        st.info("💪 Bom progresso! Revise os temas que errou.")
    else:
        st.warning("📖 Continue estudando! A prática leva à perfeição.")

    if st.button("Recomeçar"):
        for k in ["tela","banco","idx","acertos","erros","historico","resposta_enviada","explicacao","resposta_usuario"]:
            del st.session_state[k]
        st.rerun()
