import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime

# Налаштування сторінки
st.set_page_config(page_title="GitHub Project Monitor", layout="wide")
st.title("📊 Моніторинг проєктів у GitHub")

# 1. ОТРИМАННЯ ДАНИХ ЧЕРЕЗ GITHUB API
def get_github_data(repo_full_name):
    base_url = f"https://api.github.com/repos/{repo_full_name}"
    
    # Отримання загальної інформації (зірки)
    repo_info = requests.get(base_url).json()
    
    # Отримання коммітів (останні 100)
    commits = requests.get(f"{base_url}/commits?per_page=100").json()
    
    return repo_info, commits

# Ввід даних користувачем
repo_input = st.text_input("Введіть назву репозиторію (наприклад: streamlit/streamlit)", "streamlit/streamlit")

if st.button("Запустити аналіз"):
    repo_data, commits_data = get_github_data(repo_input)
    
    # Перевірка на помилки API
    if 'message' in repo_data and repo_data['message'] == 'Not Found':
        st.error("Репозиторій не знайдено!")
    else:
        # 2. РЕЙТИНГ ПРОЄКТУ ЗА ЗІРКАМИ
        col1, col2, col3 = st.columns(3)
        col1.metric("⭐ Зірки", repo_data.get('stargazers_count'))
        col2.metric("🍴 Форки", repo_data.get('forks_count'))
        col3.metric("❓ Open Issues", repo_data.get('open_issues_count'))

        # Підготовка даних для аналізу динаміки
        dates = [commit['commit']['author']['date'][:10] for commit in commits_data]
        df = pd.DataFrame(dates, columns=['date'])
        df['date'] = pd.to_datetime(df['date'])
        df_counts = df.groupby('date').size().reset_index(name='commits_count')

        # 3. ПОБУДОВА ГРАФА АКТИВНОСТІ
        st.subheader("📈 Граф активності коммітів")
        fig_activity = px.line(df_counts, x='date', y='commits_count', 
                              title="Кількість коммітів за останній час",
                              labels={'commits_count': 'Кількість коммітів', 'date': 'Дата'})
        st.plotly_chart(fig_activity, use_container_width=True)

        # 4. АНАЛІЗ ДИНАМІКИ РОЗРОБКИ
        st.subheader("🔍 Аналіз динаміки")
        avg_commits = df_counts['commits_count'].mean()
        st.write(f"Середня інтенсивність розробки: **{avg_commits:.2f}** коммітів на день активності.")
        
        # Візуалізація розподілу активності
        fig_dist = px.bar(df_counts, x='date', y='commits_count', color='commits_count')
        st.plotly_chart(fig_dist, use_container_width=True)