# 🎓 Agente de Estudos ENEM

App de estudos com questões reais do ENEM e explicações por IA (Google Gemini).

## Como publicar no Streamlit Cloud (grátis)

1. Crie uma conta em https://streamlit.io (pode entrar com GitHub)
2. Suba esses arquivos para um repositório no GitHub
3. No Streamlit Cloud, clique em "New app" e selecione o repositório
4. Em "Advanced settings > Secrets", adicione:
   ```
   GEMINI_API_KEY = "sua_chave_aqui"
   ```
5. Clique em Deploy — pronto! Seu app estará online.

## Rodar localmente

```bash
pip install streamlit google-genai
streamlit run app.py
```
