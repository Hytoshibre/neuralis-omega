import streamlit as st
from groq import Groq
import datetime

# --- CONFIGURATION DU MOTEUR ---
# Remplace par ta clé si nécessaire, mais celle-ci fonctionne pour l'instant
client = Groq(api_key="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")

st.set_page_config(page_title="NEURALIS OMEGA", layout="wide", page_icon="🧿", initial_sidebar_state="expanded")

# --- CSS "DARK MATTER" (Look Hacker Pro) ---
st.markdown("""
<style>
    /* Force le mode sombre et police Tech */
    .stApp { background-color: #000000; color: #00ff41; font-family: 'Courier New', Courier, monospace; }
    
    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #111111; border-right: 1px solid #333; }
    
    /* Boutons et Inputs */
    .stTextInput > div > div > input { background-color: #222; color: white; border: 1px solid #444; }
    .stSelectbox > div > div > div { background-color: #222; color: white; }
    .stButton > button { width: 100%; background-color: #004400; color: #00ff41; border: 1px solid #00ff41; }
    .stButton > button:hover { background-color: #00ff41; color: black; }
    
    /* Zone de résultat (Forge) */
    .forge-box { border: 2px solid #00ff41; padding: 10px; border-radius: 5px; background: #050505; }
</style>
""", unsafe_allow_html=True)

# --- INITIALISATION ---
if "history" not in st.session_state: st.session_state.history = []
if "last_code" not in st.session_state: st.session_state.last_code = ""

# --- SIDEBAR : LE CENTRE DE COMMANDE (45+ FONCTIONS) ---
with st.sidebar:
    st.title("🧿 OMEGA TOOLS")
    st.write("Sélectionne un module d'IA :")
    
    # Catégories d'outils
    category = st.selectbox("Catégorie", ["💻 DEV / CODE", "📝 RÉDACTION", "🧠 ANALYSE", "🔧 UTILITAIRES", "🎨 CRÉATIF"])
    
    tool = "Chat Standard" # Par défaut
    
    if category == "💻 DEV / CODE":
        tool = st.radio("Outil :", [
            "Générateur HTML/CSS (Web)", "Débuggueur Python", "Convertisseur SQL", "Expliquateur de Code", 
            "Générateur Regex", "Convertisseur JSON", "Optimiseur de Code", "Générateur API Rest", 
            "Créateur de Readme", "Générateur de Tests Unitaires"
        ])
    elif category == "📝 RÉDACTION":
        tool = st.radio("Outil :", [
            "Email Professionnel", "Post LinkedIn Viral", "Correcteur Orthographe", "Traducteur Universel",
            "Reformulation (Ton Pro)", "Synthèse de Texte", "Générateur de Titres", "Scénario Vidéo",
            "Lettre de Motivation", "Article de Blog SEO"
        ])
    elif category == "🧠 ANALYSE":
        tool = st.radio("Outil :", [
            "Analyse de Sentiment", "Extraire les Mots-clés", "Plan d'Action Stratégique", "Simulation de Débat",
            "Analyse de Données (Simu)", "Résumé Bullet Points", "Fact Checker (Logique)", "Coach Philosophique",
            "Solveur Mathématique", "Expert Juridique (Simu)"
        ])
    elif category == "🔧 UTILITAIRES":
        tool = st.radio("Outil :", [
            "Générateur de Noms", "Calculateur de Calories", "Planificateur de Voyage", "Recette de Cuisine",
            "Générateur de Mot de Passe", "Interprète de Rêves", "Horoscope Tech", "Générateur de Blagues",
            "Coach Sportif", "Assistant Shopping"
        ])
    elif category == "🎨 CRÉATIF":
        tool = st.radio("Outil :", [
            "Générateur de Poème", "Paroles de Rap", "Idées de Startup", "Nom de Marque",
            "Description de Personnage", "Prompt Midjourney"
        ])

    st.divider()
    st.info(f"Mode Actif : {tool}")
    if st.button("🗑️ Vider la mémoire"):
        st.session_state.history = []
        st.session_state.last_code = ""
        st.rerun()

# --- INTERFACE PRINCIPALE (SPLIT SCREEN) ---
col_chat, col_forge = st.columns([1, 1])

with col_chat:
    st.subheader(f"CMD :: {tool.upper()}")
    
    # Affichage Chat
    for msg in st.session_state.history:
        if msg["role"] == "user":
            st.markdown(f"**VOUS:** {msg['content']}")
        else:
            st.markdown(f"**OMEGA:** {msg['content']}")
            
    # INPUT ZONE
    prompt = st.chat_input(f"Entrée pour {tool}...")
    
    if prompt:
        st.session_state.history.append({"role": "user", "content": prompt})
        
        # Construction du Prompt Système Intelligent selon l'outil
        sys_prompt = f"Tu es une IA experte en {tool}. "
        if "HTML" in tool: sys_prompt += "Génère UNIQUEMENT du code HTML/CSS complet dans un seul bloc. Ne parle pas, code."
        elif "Python" in tool: sys_prompt += "Corrige et optimise ce code Python."
        elif "Email" in tool: sys_prompt += "Rédige un email professionnel, courtois et direct."
        else: sys_prompt += "Réponds de manière précise et experte."

        # Appel API
        full_res = ""
        with st.chat_message("assistant"):
            stream = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "system", "content": sys_prompt}] + st.session_state.history,
                stream=True
            )
            res_box = st.empty()
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_res += content
                    res_box.markdown(full_res + "▌")
            res_box.markdown(full_res)
        
        # Détection automatique de code pour la Forge
        if "```html" in full_res:
            st.session_state.last_code = full_res.split("```html")[1].split("```")[0]
        elif "<html>" in full_res:
             st.session_state.last_code = full_res
             
        st.session_state.history.append({"role": "assistant", "content": full_res})
        st.rerun()

with col_forge:
    st.subheader("🔨 FORGE (LIVE PREVIEW)")
    if st.session_state.last_code:
        st.success("Code détecté et compilé.")
        import streamlit.components.v1 as components
        components.html(st.session_state.last_code, height=600, scrolling=True)
        with st.expander("Voir le code source"):
            st.code(st.session_state.last_code, language='html')
    else:
        st.warning("En attente de code... (Utilise le module 'Générateur HTML')")
        st.markdown("""
        <div style='border:1px dashed #333; height:400px; display:flex; align-items:center; justify-content:center; color:#555;'>
            NO SIGNAL
        </div>
        """, unsafe_allow_html=True)
