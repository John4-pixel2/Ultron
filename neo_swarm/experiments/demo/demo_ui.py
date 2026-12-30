import sys
from pathlib import Path

import streamlit as st

DEMO_ROOT = Path(__file__).parent
if str(DEMO_ROOT) not in sys.path:
    sys.path.insert(0, str(DEMO_ROOT))
from database_agent import DatabaseAgent
from retrieval_agent import RetrievalAgent

if 'retrieval_agent' not in st.session_state:
    st.session_state.retrieval_agent = RetrievalAgent()
if 'db_agent' not in st.session_state:
    try:
        st.session_state.db_agent = DatabaseAgent(supabase_url=st.secrets['supabase']['url'], supabase_key=st.secrets['supabase']['key'])
    except (KeyError, FileNotFoundError):
        st.error('Supabase secrets not found. Please create `.streamlit/secrets.toml`.')
        st.session_state.db_agent = DatabaseAgent()
if 'extracted_products' not in st.session_state:
    st.session_state.extracted_products = None

def handle_data_extraction():
    url = 'https://dummyjson.com/products'
    with st.spinner('Retrieval Agent is fetching data...'):
        result = st.session_state.retrieval_agent.fetch_and_summarize(url)
        st.info(f'Retrieval Agent Report: {result['summary']}')
        st.session_state.extracted_products = result['raw_data']
        if result['raw_data']:
            st.success('Data is ready for the Database Agent.')
        else:
            st.error('No data was extracted.')

def handle_database_insertion():
    if not st.session_state.db_agent.is_available():
        st.error('Supabase is not configured. Please check your .env file.')
        return
    products = st.session_state.get('extracted_products', [])
    if not products:
        st.warning("No data to insert. Please run 'Trigger Retrieval Agent' first.")
        return
    products_to_insert = products[:5]
    with st.spinner('Database Agent is inserting data...'):
        data_for_db = [{'id': p.get('id'), 'title': p.get('title'), 'description': p.get('description'), 'price': p.get('price'), 'brand': p.get('brand')} for p in products_to_insert]
        result = st.session_state.db_agent.insert_products(data_for_db)
        st.info(f'Database Agent Report: {result}')
        if 'Successfully inserted' in result:
            st.success("Data has been written to your Supabase 'products' table.")
st.set_page_config(layout='wide')
st.title('🤖 Banking-Agent Demo')
st.markdown('A demonstration for the mentor: Agents extract data and persist it to a database.')
col1, col2 = st.columns(2)
with col1:
    st.subheader('Step 1: Data Extraction')
    if st.button('Trigger Retrieval Agent'):
        handle_data_extraction()
with col2:
    st.subheader('Step 2: Database Persistence')
    if st.button('Trigger Database Agent'):
        handle_database_insertion()
st.subheader('Chat with Assistant (Code Injection Demo)')
user_input = st.text_input("Ask the assistant a question (e.g., 'show me extraction code')")
if user_input:
    if 'extract' in user_input.lower():
        st.info('Assistant: Here is the code to extract the data:')
        st.code("import requests\nresponse = requests.get('https://dummyjson.com/products')\nprint(response.json()['products'][:3])", language='python')
    elif 'db' in user_input.lower():
        st.info('Assistant: Here is the code to insert data into the database:')
        st.code("from supabase import create_client\nsupabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))\nsupabase.table('products').insert({'id': 1, 'title': 'Test'}).execute()", language='python')
