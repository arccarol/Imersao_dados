import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuração da Página ---
st.set_page_config(
    page_title="Dashboard de Salários na Área de Dados",
    page_icon="📊",
    layout="wide"
)

# --- Carregamento dos dados ---
df = pd.read_csv("https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv")

# --- Barra Lateral (Filtros) ---
st.sidebar.header("🔍 Filtros")

anos_disponiveis = sorted(df['ano'].unique())
anos_selecionados = st.sidebar.multiselect("Ano", anos_disponiveis, default=anos_disponiveis)

senioridades_disponiveis = sorted(df['senioridade'].unique())
senioridades_selecionadas = st.sidebar.multiselect("Senioridade", senioridades_disponiveis, default=senioridades_disponiveis)

contratos_disponiveis = sorted(df['contrato'].unique())
contratos_selecionados = st.sidebar.multiselect("Tipo de Contrato", contratos_disponiveis, default=contratos_disponiveis)

tamanhos_disponiveis = sorted(df['tamanho_empresa'].unique())
tamanhos_selecionados = st.sidebar.multiselect("Tamanho da Empresa", tamanhos_disponiveis, default=tamanhos_disponiveis)

# --- Filtragem do DataFrame ---
df_filtrado = df[
    (df['ano'].isin(anos_selecionados)) &
    (df['senioridade'].isin(senioridades_selecionadas)) &
    (df['contrato'].isin(contratos_selecionados)) &
    (df['tamanho_empresa'].isin(tamanhos_selecionados))
]

# --- Conteúdo Principal ---
st.title("🎲 Dashboard de Análise de Salários na Área de Dados")
st.markdown("Explore os dados salariais na área de dados nos últimos anos. Utilize os filtros à esquerda para refinar sua análise.")

# --- Métricas Principais ---
st.subheader("Métricas gerais (Salário anual em USD)")

if not df_filtrado.empty: #se não tiver vazio
    salario_medio = df_filtrado['usd'].mean() #media da coluna salario
    salario_maximo = df_filtrado['usd'].max() #maior valor da coluna salario
    total_registros = df_filtrado.shape[0] #quantidade de linhas do dataframe
    cargo_mais_frequente = df_filtrado["cargo"].mode()[0] #retorna valores mais comuns
else:
    salario_medio, salario_maximo, total_registros, cargo_mais_frequente = 0, 0, 0, "" # se tiver vazio deixa tudo 0

col1, col2, col3, col4 = st.columns(4) #cria os quatro cartoes
col1.metric("Salário médio", f"${salario_medio:,.0f}") #salario media formatado em moeda, sem casa decimais 
col2.metric("Salário máximo", f"${salario_maximo:,.0f}") #salario media formatado em moeda, sem casa decimais
col3.metric("Total de registros", f"{total_registros:,}") #formata o numero com separador
col4.metric("Cargo mais frequente", cargo_mais_frequente)

st.markdown("---")

# --- Gráficos ---
st.subheader("Gráficos") #subtitulo

col_graf1, col_graf2 = st.columns(2) #duvude a area em colunas, 2 colunas

with col_graf1: #bloco do primeiro grafico
    if not df_filtrado.empty: #se não tiver vazio
        top_cargos = df_filtrado.groupby('cargo')['usd'].mean().nlargest(10).sort_values(ascending=True).reset_index() #calcula o saalrio media e agrupa nos 10 maiores salarios medios 
        grafico_cargos = px.bar( #grafio de barras
            top_cargos,
            x='usd',
            y='cargo',
            orientation='h',
            title="Top 10 cargos por salário médio",
            labels={'usd': 'Média salarial anual (USD)', 'cargo': ''}
        ) #criação do grafico
        grafico_cargos.update_layout(title_x=0.1, yaxis={'categoryorder': 'total ascending'}) #do menor para o maior de cima para baixo
        st.plotly_chart(grafico_cargos, use_container_width=True) #exibir/renderizar
    else:
        st.warning("Nenhum dado para exibir no gráfico de cargos.")

with col_graf2: #bloco do segundo grafico
    if not df_filtrado.empty: #se não estiver vazio
        grafico_hist = px.histogram( #cria um histograma
            df_filtrado,
            x='usd',
            nbins=30, #numeros de intervalos
            title="Distribuição de salários anuais",
            labels={'usd': 'Faixa salarial (USD)', 'count': ''}
        )
        grafico_hist.update_layout(title_x=0.1) #ajustar grafico
        st.plotly_chart(grafico_hist, use_container_width=True) #renderizar
    else:
        st.warning("Nenhum dado para exibir no gráfico de distribuição.")

col_graf3, col_graf4 = st.columns(2) #segunda linha com duas colunas 

with col_graf3: #bloco do terceiro codigo
    if not df_filtrado.empty: #se não estiver vazio
        remoto_contagem = df_filtrado['remoto'].value_counts().reset_index() #conta a quantidade de cada tipo de trabalho
        remoto_contagem.columns = ['tipo_trabalho', 'quantidade'] #renomeia as colunas
        grafico_remoto = px.pie( #grafico de pizza
            remoto_contagem,
            names='tipo_trabalho',
            values='quantidade',
            title='Proporção dos tipos de trabalho',
            hole=0.5 #grafico com buraco
        )
        grafico_remoto.update_traces(textinfo='percent+label') #exibe as porcentagens
        grafico_remoto.update_layout(title_x=0.1) #move o titulo
        st.plotly_chart(grafico_remoto, use_container_width=True) #renderiza
    else:
        st.warning("Nenhum dado para exibir no gráfico dos tipos de trabalho.")

with col_graf4: #bloco do quarto grafico
    if not df_filtrado.empty: # se não tiver vazio
        df_ds = df_filtrado[df_filtrado['cargo'] == 'Data Scientist'] #Filtra os dados para incluir apenas registros onde o cargo é "Data Scientist".
        media_ds_pais = df_ds.groupby('residencia_iso3')['usd'].mean().reset_index() #agrupa os dados por pais e calcula a media do salario por pais
        grafico_paises = px.choropleth( #mapa de calor geográfico
            media_ds_pais,
            locations='residencia_iso3',
            color='usd',
            color_continuous_scale='rdylgn', #escala de cores contínua, variando do vermelho ao verde.
            title='Salário médio de Cientista de Dados por país',
            labels={'usd': 'Salário médio (USD)', 'residencia_iso3': 'País'}
        )
        grafico_paises.update_layout(title_x=0.1) #arrumar titulo
        st.plotly_chart(grafico_paises, use_container_width=True) #criar o grafico
    else:
        st.warning("Nenhum dado para exibir no gráfico de países.")

# --- Tabela Detalhada ---
st.subheader("Dados Detalhados") #subtitulo para seção da tabela
st.dataframe(df_filtrado) #exibe o dataframe em formato de tabela
