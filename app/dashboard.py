import streamlit as st
import pandas as pd
import yaml
import mysql.connector
from openai import OpenAI
import requests
from io import BytesIO
import tldextract

st.set_page_config(page_title="Omni AI Data Platform", layout="wide")

# ---------- CONFIG ----------
def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)

config = load_config()
db_config = config["database"]
openai_key = config["apis"]["openai"]

client = OpenAI(api_key=openai_key)

# ---------- DB CONNECTION ----------
def get_connection():
    return mysql.connector.connect(
        host=db_config["host"],
        user=db_config["user"],
        password=db_config["password"],
        database=db_config["name"],
        port=db_config["port"]
    )

# ---------- LOAD DATA ----------
def load_table(query):
    conn = get_connection()
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# ---------- UI ----------
st.title("📊 Omni AI Data Intelligence Platform")
import subprocess

if st.button("🔄 Run Full Data Pipeline"):
    st.info("Running master pipeline... please wait")
    result = subprocess.run(
        ["python", "pipeline/master_pipeline.py"],
        capture_output=True,
        text=True
    )
    st.success("Pipeline finished!")
    st.code(result.stdout)


tab1, tab2, tab3, tab4 = st.tabs(["Business", "Finance", "News", "AI Chat"])

# -------- BUSINESS TAB --------
with tab1:
    st.header("Business Products")
    df_business = load_table("SELECT * FROM business_products LIMIT 50")
    st.dataframe(df_business)

# -------- FINANCE TAB --------
with tab2:
    st.header("Finance Prices")

    df_finance = load_table("SELECT * FROM finance_prices ORDER BY date DESC LIMIT 100")
    df_pred = load_table("SELECT * FROM finance_predictions ORDER BY id DESC LIMIT 50")

    # ----- KPI CARDS -----
    if len(df_pred) > 1:
        latest_price = df_pred.iloc[0]["predicted_next_close"]
        prev_price = df_pred.iloc[1]["predicted_next_close"]
        change_pct = ((latest_price - prev_price) / prev_price) * 100

        trend = "📈 Upward" if change_pct > 0 else "📉 Downward"

        col1, col2, col3 = st.columns(3)
        col1.metric("Latest Prediction", f"{latest_price:.2f}")
        col2.metric("Change %", f"{change_pct:.2f}%")
        col3.metric("Trend", trend)

    st.subheader("Price Chart")
    st.line_chart(df_finance.set_index("date")[["close"]])

    st.subheader("Prediction Data")
    st.dataframe(df_pred)


# -------- NEWS TAB --------
with tab3:
    st.header("Latest News")

    df_news = load_table("""
        SELECT source, title, description, publishedat, url
        FROM news_articles 
        ORDER BY publishedat DESC 
        LIMIT 20
    """)

    # --------- CLEANING ---------
    df_news = df_news.drop_duplicates(subset=["title"])
    df_news["publishedat"] = pd.to_datetime(df_news["publishedat"])

    # --------- SENTIMENT (KEEP THIS) ---------
    positive_words = ["good", "growth", "success", "rise", "win", "record"]
    negative_words = ["bad", "decline", "loss", "fall", "crisis", "drop"]

    def get_sentiment(text):
        text = str(text).lower()
        pos = sum(word in text for word in positive_words)
        neg = sum(word in text for word in negative_words)
        if pos > neg:
            return "Positive"
        elif neg > pos:
            return "Negative"
        else:
            return "Neutral"

    df_news["sentiment"] = df_news["title"].apply(get_sentiment)

    # --------- CATEGORY CLASSIFICATION ---------
    from openai import OpenAI

    client = OpenAI(api_key=openai_key)

    def classify_category_ai(title):
        prompt = f"""
    Classify this news headline into one of these categories ONLY:
    Youth & Society, Economy & Debt, Government, Technology, Sports, Crime, Celebrity, Threats, General.

    Headline: "{title}"

    Respond with only the category name.
    """

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
            temperature=0
            )
            category = response.choices[0].message.content.strip()
            return category
        except:
            return "General"

    df_news["category"] = df_news["title"].apply(classify_category_ai)


    # --------- FILTERS ---------
    sources = ["All"] + sorted(df_news["source"].dropna().unique().tolist())
    categories = ["All"] + sorted(df_news["category"].unique().tolist())

    col1, col2 = st.columns(2)
    with col1:
        selected_source = st.selectbox("Filter by source", sources)
    with col2:
        selected_category = st.selectbox("Filter by category", categories)

    if selected_source != "All":
        df_news = df_news[df_news["source"] == selected_source]

    if selected_category != "All":
        df_news = df_news[df_news["category"] == selected_category]

    # --------- HEADLINE CARDS ---------
    st.subheader("📰 Top Headlines")

    category_icons = {
        "bbc": "📰",
        "wired": "💻",
        "verge": "💻",
        "gizmodo": "💻",
        "slashdot": "💻",
        "yahoo": "📰"
    }

    for _, row in df_news.head(10).iterrows():
        src = str(row["source"]).lower()
        icon = "📰"
        for key in category_icons:
            if key in src:
                icon = category_icons[key]

        st.markdown(
            f"""
            <div style="padding:15px; border-radius:12px; background-color:#1a1d24; margin-bottom:15px;">
                <span style="font-size:30px;">{icon}</span><br>
                <strong>{row['source']}</strong><br>
                <span style="font-size:18px;">{row['title']}</span><br>
                <span style="color:gray;">{row['publishedat'].strftime('%d %b %Y %H:%M')}</span><br>
                <span>Category: <b>{row['category']}</b></span><br>
                <span>Sentiment: <b>{row['sentiment']}</b></span>
            </div>
            """,
            unsafe_allow_html=True
        )

    # --------- SOURCE CHART ---------
    st.subheader("📊 News by Source")
    st.bar_chart(df_news["source"].value_counts())

    # --------- SENTIMENT CHART ---------
    st.subheader("📈 Sentiment Distribution")
    st.bar_chart(df_news["sentiment"].value_counts())



    # --------- SENTIMENT (simple rule-based) ---------
    positive_words = ["good", "growth", "success", "rise", "win", "record"]
    negative_words = ["bad", "decline", "loss", "fall", "crisis", "drop"]

    def get_sentiment(text):
        text = str(text).lower()
        pos = sum(word in text for word in positive_words)
        neg = sum(word in text for word in negative_words)
        if pos > neg:
            return "Positive"
        elif neg > pos:
            return "Negative"
        else:
            return "Neutral"

    df_news["sentiment"] = df_news["title"].apply(get_sentiment)

    # --------- HEADLINE CARDS ---------
    st.subheader("📰 Top Headlines")

    category_icons = {
        "bbc": "📰",
        "wired": "💻",
        "verge": "💻",
        "gizmodo": "💻",
        "slashdot": "💻",
        "yahoo": "📰",
        "darioamodei": "🧠"
    }

    for _, row in df_news.head(10).iterrows():
        src = str(row["source"]).lower()
        icon = "📰"
        for key in category_icons:
            if key in src:
                icon = category_icons[key]
        st.markdown(
            f"""
            <div style="padding:15px; border-radius:12px; background-color:#1a1d24; margin-bottom:15px;">
                <span style="font-size:30px;">{icon}</span><br>
                <strong>{row['source']}</strong><br>
                <span style="font-size:18px;">{row['title']}</span><br>
                <span style="color:gray;">{row['publishedat'].strftime('%d %b %Y %H:%M')}</span><br>
                <span>Sentiment: <b>{row['sentiment']}</b></span>
            </div>
            """,
            unsafe_allow_html=True
        )



    # --------- SOURCE CHART ---------
    st.subheader("📊 News by Source")
    source_counts = df_news["source"].value_counts()
    st.bar_chart(source_counts)

    # --------- SENTIMENT CHART ---------
    st.subheader("📈 Sentiment Distribution")
    sentiment_counts = df_news["sentiment"].value_counts()
    st.bar_chart(sentiment_counts)


# -------- AI CHAT TAB --------
with tab4:
    st.header("Ask AI about your data")

    user_question = st.text_input("Ask a question (e.g. What is the market trend?)")

    if st.button("Ask AI"):
        df_summary = load_table("""
            SELECT date, predicted_next_close 
            FROM finance_predictions 
            ORDER BY id DESC LIMIT 30
        """)

        # Detect finance-related questions
        finance_keywords = ["market", "stock", "price", "trend", "growth"]
        is_finance_question = any(word in user_question.lower() for word in finance_keywords)

        if is_finance_question:
            st.subheader("📈 Market Prediction Chart")
            chart_df = df_summary.set_index("date")
            st.line_chart(chart_df["predicted_next_close"])

            st.subheader("📋 Prediction Data")
            st.dataframe(df_summary)

        data_text = df_summary.to_string(index=False)

        prompt = f"""
You are a professional financial and business analyst AI.

You have access to recent stock prediction data below:
{data_text}

The user asked:
{user_question}

Write a detailed but easy-to-understand analysis with:

1. A short overview of the situation  
2. What the data indicates (trend and pattern)  
3. Possible reasons based on market behavior or news  
4. Short-term outlook  
5. Beginner-friendly takeaway  

Write in clear paragraphs (not one-liners, not bullet spam).
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

        st.success(response.choices[0].message.content)
