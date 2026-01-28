# Omni AI Data Platform

Omni AI Data Platform is an end-to-end data engineering and AI system that collects real-world data from multiple sources, processes it using structured ETL pipelines, applies machine learning and large language models, and presents insights through an interactive dashboard.

This project demonstrates how a small-scale local system can be designed using the same principles as large-scale industry data platforms.

---

## What This Project Does

The platform ingests three different types of data:
- Financial market data
- Business/product data
- News data

It then:
- Cleans and normalizes the raw data
- Stores it in a relational database
- Runs machine learning for prediction
- Uses AI models for explanation and classification
- Visualizes everything in a dashboard

Instead of being a single script or notebook, the system is structured as modular pipelines similar to real production systems.

---

## System Architecture

High-level flow of the system:

External APIs
|
v
Extract Layer (API Clients)
|
v
Transform Layer (Cleaning & Feature Engineering)
|
v
Load Layer (MySQL Database)
|
v
Machine Learning Models
|
v
Large Language Models (AI)
|
v
Streamlit Dashboard

Each data domain (Finance, Business, News) has its own pipeline but follows the same design pattern:
Extract → Transform → Load → Analyze → Visualize

This makes the system extensible: new data sources can be added by creating new pipelines without changing the rest of the system.

---

## Data Pipelines

The project contains three independent ETL pipelines:

Finance Pipeline:
- Pulls stock market data from Alpha Vantage
- Prepares historical price data
- Trains a prediction model
- Stores predictions in the database
- Sends results to the AI layer for explanation

Business Pipeline:
- Pulls product and sales-style data from FakeStore API
- Normalizes fields and removes noise
- Stores clean records in the database

News Pipeline:
- Pulls news headlines from NewsAPI
- Cleans and deduplicates articles
- Applies sentiment analysis
- Uses AI to classify headlines into categories such as:
  - Youth & Society
  - Economy & Debt
  - Government
  - Technology
  - Sports
  - Crime
  - Celebrity
  - Threats

---

## Machine Learning and AI

Machine Learning:
- A stock prediction model is trained using historical financial data
- Predictions are persisted in the database
- These predictions are reused by the dashboard and AI modules

Artificial Intelligence (LLM):
- AI generates natural language explanations for stock predictions
- AI classifies news headlines into meaningful categories
- This converts unstructured text into structured analytical data

This combination shows how traditional ML and modern LLMs can work together in a single system.

---

## Dashboard

The dashboard is built using Streamlit and acts as the user interface of the platform.

It provides:
- Financial prediction charts
- AI-generated explanations
- Business data summaries
- News with sentiment analysis
- Category-based filtering
- Source-based filtering
- Visual analytics (bar charts and distributions)

All data displayed in the dashboard comes directly from the database, ensuring separation between data processing and visualization.

---

## Technology Stack

- Python
- MySQL
- Pandas and NumPy
- Scikit-learn
- OpenAI API
- Streamlit
- Requests
- Matplotlib

---

## How to Run

Install dependencies:
pip install -r requirements.txt

Run pipelines:
python pipeline/finance_pipeline.py  
python pipeline/business_pipeline.py  
python pipeline/news_pipeline.py  

Run dashboard:
streamlit run app/dashboard.py  

---

## Scalability and Design Philosophy

Although this system runs locally, it follows patterns used in large-scale systems:
- Modular pipeline structure
- Clear separation of concerns
- Database-backed analytics
- AI as a service layer
- UI independent from data processing

This design allows future upgrades such as:
- Cloud databases
- Real-time streaming
- Scheduled pipeline execution
- User authentication
- Alert systems
- Model retraining workflows

---

## Why This Project Is Different

This is not a notebook or a one-off script.
It is a complete data platform with:
- Multiple pipelines
- Persistent storage
- Machine learning
- AI reasoning
- Interactive dashboard
- Expandable architecture

It reflects real-world data engineering and AI system design rather than academic examples.

---

## Author

Yajvendrasinh Champavat  
AI & Data Engineering Focus
