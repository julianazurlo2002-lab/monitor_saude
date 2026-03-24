import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import sqlite3
from datetime import datetime

# --- CONFIGURAÇÃO (DEVE SER A PRIMEIRA LINHA) ---
st.set_page_config(page_title="Meu Monitor de Saúde", layout="wide")

# --- BANCO DE DADOS ---
def salvar_dados(peso, altura, imc):
    conn = sqlite3.connect('saude_oficial.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS registros 
                 (data TEXT, peso REAL, altura REAL, imc REAL)''')
    data_atual = datetime.now().strftime("%d/%m/%Y %H:%M")
    c.execute("INSERT INTO registros VALUES (?, ?, ?, ?)", (data_atual, peso, altura, imc))
    conn.commit()
    conn.close()

def carregar_dados():
    try:
        conn = sqlite3.connect('saude_oficial.db')
        df = pd.read_sql_query("SELECT * FROM registros", conn)
        conn.close()
        return df
    except:
        return pd.DataFrame()

# --- INTERFACE ---
st.title("📊 Monitor de Saúde Profissional")

with st.sidebar:
    st.header("Novo Registro")
    # USANDO KEYS ÚNICAS PARA EVITAR O ERRO QUE DEU ANTES
    p = st.number_input("Peso (kg)", min_value=1.0, step=0.1, key="k_peso")
    a = st.number_input("Altura (m)", min_value=0.5, step=0.01, key="k_altura")
    
    if st.button("Salvar Medição", key="k_botao"):
        imc_calc = round(p / (a ** 2), 2)
        salvar_dados(p, a, imc_calc)
        st.success("Salvo com sucesso!")
        st.rerun()

# --- EXIBIÇÃO ---
df = carregar_dados()

if not df.empty:
    # Gráfico com indicador de Bom/Ruim
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['data'], y=df['imc'], mode='lines+markers', name='Meu IMC'))
    
    # Faixas coloridas de referência
    fig.add_hrect(y0=10, y1=18.5, fillcolor="yellow", opacity=0.2, annotation_text="Abaixo do Peso")
    fig.add_hrect(y0=18.5, y1=25, fillcolor="green", opacity=0.2, annotation_text="Ideal (Bom)")
    fig.add_hrect(y0=25, y1=40, fillcolor="red", opacity=0.2, annotation_text="Sobrepeso (Ruim)")
    
    st.plotly_chart(fig, width='stretch', key="plotly_chart_1")
    st.table(df.tail(5))
else:
    st.info("Digite seu peso e altura na barra lateral e clique em Salvar!")
    # ... (mantenha as funções de banco de dados e o início do código igual)

# 2.5 NOVA FUNÇÃO PARA APAGAR
def apagar_registro(data_id):
    conn = sqlite3.connect('saude_oficial.db')
    c = conn.cursor()
    c.execute("DELETE FROM registros WHERE data = ?", (data_id,))
    conn.commit()
    conn.close()

# 3. INTERFACE LATERAL (INPUT + DELETE)
with st.sidebar:
    st.header("📝 Novo Registro")
    p_input = st.number_input("Peso (kg)", min_value=1.0, step=0.1, key="v7_peso")
    a_input = st.number_input("Altura (m)", min_value=0.5, step=0.01, key="v7_alt")
    
    if st.button("Salvar Medição", key="v7_btn_salvar"):
        if p_input > 0 and a_input > 0:
            res_imc = round(p_input / (a_input ** 2), 2)
            salvar_dados(p_input, a_input, res_imc)
            st.success(f"Salvo! IMC: {res_imc}")
            st.rerun()

    st.divider()
    st.header("🗑️ Gerenciar Dados")
    df = carregar_dados()
    
    if not df.empty:
        # Criamos uma lista com as datas para o usuário escolher qual apagar
        registro_para_deletar = st.selectbox("Selecione a data para apagar:", df['data'].tolist())
        
        if st.button("Apagar Registro", type="primary"):
            apagar_registro(registro_para_deletar)
            st.warning(f"Registro de {registro_para_deletar} removido!")
            st.rerun()

# 4. EXIBIÇÃO (Gráfico e Tabela)
if not df.empty:
    st.subheader("Evolução do seu IMC")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['data'], y=df['imc'], mode='lines+markers', name='Meu IMC'))
    
    # Faixas de Referência
    fig.add_hrect(y0=10, y1=18.5, fillcolor="yellow", opacity=0.2, annotation_text="Abaixo do Peso")
    fig.add_hrect(y0=18.5, y1=25, fillcolor="green", opacity=0.2, annotation_text="Ideal (Bom)")
    fig.add_hrect(y0=25, y1=40, fillcolor="red", opacity=0.2, annotation_text="Sobrepeso (Ruim)")
    
    st.plotly_chart(fig, use_container_width=True, key="plotly_chart_2")
    st.markdown("### Histórico Recente")
    st.dataframe(df.tail(10), use_container_width=True) # Dataframe fica mais bonito que st.table
else:
    st.info("Digite seu peso e altura na barra lateral e clique em Salvar!")