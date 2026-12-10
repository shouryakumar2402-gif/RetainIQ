# AI-Powered Customer Churn Prediction & Retention Intelligence

**An end-to-end SaaS product analytics and predictive intelligence project**

Python · SQL · PostgreSQL · Pandas · Scikit-learn · XGBoost · SHAP · Power BI · Streamlit

---

## 1. Project Overview

AI-Powered Customer Churn Prediction & Retention Intelligence is an end-to-end data analytics and machine learning project designed to help subscription-based businesses understand customer behaviour, identify potential churn, predict retention risks, and develop data-driven retention strategies.

The project analyzes customer profiles, subscription history, product feature usage, customer support interactions, and churn events to discover patterns associated with customer retention.

The goal is not just to predict whether a customer may leave. It is to turn customer data into useful business intelligence.

### Questions the project aims to answer

- Why are customers leaving?
- Which customers are most likely to churn?
- Which product features influence engagement?
- Which customer segments have higher churn rates?
- How much recurring revenue is exposed to churn?
- What actions could help improve retention?

## 2. Business Problem

Subscription-based businesses invest in customer acquisition, product development, and customer support. When customers stop using a product or cancel subscriptions, businesses lose recurring revenue and potentially long-term customer value.

Traditional reporting often explains churn after it happens. This project aims to identify risk signals early enough for customer success and product teams to investigate and respond.

### Business objectives

1. Analyze customer behaviour and subscription patterns.
2. Identify factors associated with churn.
3. Measure customer retention and engagement.
4. Predict churn risk using machine learning.
5. Identify high-risk customer segments.
6. Estimate recurring revenue exposed to churn.
7. Generate evidence-based retention recommendations.

## 3. Dataset Information

**Suggested dataset:** RavenStack – Synthetic SaaS Dataset (Multi-Table)

**Source:** https://github.com/poov77/Synthetic_SaaS_Dataset

The dataset represents a fictional SaaS business. It is synthetic, not real customer data. Download the files from the source repository and inspect the actual columns, row counts, data types, and licensing before analysis.

### Expected data areas

| Data area | What it can support |
|---|---|
| Accounts | Customer profile and account attributes |
| Subscriptions | Plans, billing, subscription periods and recurring revenue |
| Feature usage | Product engagement and feature adoption |
| Support tickets | Support interactions and satisfaction |
| Churn events | Cancellation dates and stated churn reasons |

> **Important:** Treat filenames, column names, table relationships, and record counts in this README as provisional until verified against the downloaded dataset. Update the data dictionary to match the actual files. Do not assume every field is present.

### Dataset relationships to validate

A likely relational structure is:

```text
                         ACCOUNTS
                            |
              +-------------+-------------+
              |             |             |
              v             v             v
        SUBSCRIPTIONS  SUPPORT_TICKETS  CHURN_EVENTS
              |
              v
         FEATURE_USAGE
```

Validate the actual primary keys, foreign keys, and relationship cardinalities before creating database constraints.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas, NumPy | Data cleaning and transformation |
| PostgreSQL | Relational database |
| SQL | Business analysis and data extraction |
| Matplotlib, Seaborn, Plotly | Data visualization |
| Scikit-learn | Machine learning |
| XGBoost | Gradient-boosted modelling (optional) |
| SHAP | Model explainability |
| Power BI | Business intelligence dashboards |
| Streamlit | Interactive application |
| Git and GitHub | Version control |

## 5. Project Architecture

```text
                  RAW DATA FILES
                        |
                        v
                DATA INGESTION
                        |
                        v
               DATA QUALITY & ETL
                  Python / Pandas
                        |
                        v
                POSTGRESQL DATABASE
                        |
                        v
                   SQL ANALYSIS
                        |
                        v
              EXPLORATORY DATA ANALYSIS
                        |
                +-------+-------+
                |               |
                v               v
          PRODUCT METRICS   FEATURE ENGINEERING
                |               |
                |               v
                |        CHURN MODEL TRAINING
                |               |
                |               v
                |        MODEL EVALUATION
                |               |
                +-------+-------+
                        |
                        v
                BUSINESS DASHBOARD
                     POWER BI
                        |
                        v
                STREAMLIT APPLICATION
                        |
                        v
              RETENTION DECISION SUPPORT
```

## 6. Core Project Modules

### Module 1 — Data collection and quality

- Download and document the source data.
- Inspect schemas, data types, and missing values.
- Identify duplicate records.
- Validate keys and table relationships.
- Standardize dates and timestamps.
- Check inconsistent subscription and churn records.
- Produce a data quality report.

**Deliverables:** validated raw data, cleaned data, data dictionary, and quality report.

### Module 2 — SQL-based customer analytics

Use PostgreSQL to investigate:

- Customer distribution by industry and plan.
- Monthly recurring revenue (MRR), where supported by the data.
- Churn rate by plan and acquisition source.
- Customer support performance.
- Feature usage frequency.
- Upgrades and downgrades.
- Revenue exposed to churn.

SQL concepts to demonstrate:

- Joins
- GROUP BY and aggregate functions
- CASE WHEN
- Common Table Expressions (CTEs)
- Window functions
- Subqueries
- Date and time functions

### Module 3 — Exploratory data analysis

Use Python to examine:

1. Churn distribution.
2. Subscription plan performance.
3. Customer engagement trends.
4. Feature adoption.
5. Support satisfaction.
6. Revenue trends.
7. Customer tenure.
8. Industry-level patterns.

Use visualizations to communicate findings, not just to decorate the notebook.

### Module 4 — Customer segmentation

Create useful customer groups using verified behavioural and business features.

Possible segments:

| Segment | Example interpretation |
|---|---|
| High Value | Higher recurring revenue accounts |
| Highly Engaged | Frequent product usage |
| Low Engagement | Limited or declining usage |
| At Risk | Multiple observed risk signals |
| New Customers | Recently acquired accounts |
| Churned | Accounts with confirmed churn |

Potential methods:

- Rule-based segmentation
- RFM analysis, if suitable transaction data exists
- K-Means clustering
- Engagement scoring

Document the business meaning and limitations of each segment.

### Module 5 — Customer churn prediction

Define a prediction question before training a model.

**Suggested target:** For an account that is active at a defined prediction date, will it churn during the following 90 days?

Recommended workflow:

```text
Historical account data
          |
          v
Choose prediction date
          |
          v
Build features using past data only
          |
          v
Create future 90-day churn label
          |
          v
Chronological train/test split
          |
          v
Train baseline and candidate models
          |
          v
Evaluate and calibrate predictions
          |
          v
Produce account-level risk scores
```

Candidate algorithms:

1. Logistic Regression
2. Decision Tree
3. Random Forest
4. XGBoost (optional)

Evaluation metrics:

- Precision
- Recall
- F1-score
- ROC-AUC
- PR-AUC
- Confusion matrix
- Calibration

Do not rely on accuracy alone, especially if churn classes are imbalanced.

**Illustrative output only:**

| Account | Predicted churn probability | Example risk band |
|---|---:|---|
| Account A | 85% | High |
| Account B | 55% | Medium |
| Account C | 15% | Low |

These values are examples, not actual model results.

### Module 6 — Explainable AI

Use SHAP, where appropriate for the selected model, to explain factors contributing to predictions.

Potential factors to investigate include:

- Changes in feature usage.
- Support escalations.
- Satisfaction scores.
- Subscription downgrades.
- Account tenure.
- Billing frequency.
- Product engagement.

Deliverables:

- Global feature importance.
- SHAP summary plot.
- Individual prediction explanations.
- Clear notes about correlation versus causation.

### Module 7 — Retention intelligence

Translate findings into suggestions for human review.

| Observed signal | Possible follow-up |
|---|---|
| Low product engagement | Offer onboarding assistance |
| Repeated support issues | Review support experience |
| Subscription downgrade | Ask about changing needs |
| Low feature adoption | Provide feature education |
| High-value account with risk signals | Prioritize customer success review |
| Inactive trial account | Review trial activation journey |

These are decision-support suggestions, not automatic actions or guaranteed churn-prevention interventions.

## 7. Dashboard Requirements

Build an interactive Power BI dashboard with these pages.

### Page 1 — Executive overview

Suggested KPIs:

- Total accounts
- Active accounts
- Churned accounts
- Churn rate
- MRR, if validly derivable
- Revenue at risk, with a documented definition

Suggested visuals:

- Customer distribution
- Churn trend
- Revenue trend
- Churn by subscription plan

### Page 2 — Customer behaviour

- Customer segmentation
- Feature usage distribution
- Engagement trends
- Industry-level customer behaviour
- Tenure analysis

### Page 3 — Retention analytics

- Cohort retention heatmap
- Churn trends
- Churn reasons
- Support satisfaction
- Retention by plan

### Page 4 — Predictive intelligence

- Churn risk distribution
- Account-level risk scores
- Model evaluation metrics
- Feature importance
- SHAP explanations

### Page 5 — Revenue intelligence

- MRR and ARR, if supported
- Revenue exposed to churn
- Revenue by plan
- Upgrade and downgrade trends

## 8. Repository Structure

```text
customer-churn-intelligence/
|
|-- README.md
|-- requirements.txt
|-- .gitignore
|
|-- data/
|   |-- raw/
|   |-- processed/
|   |-- README.md
|
|-- notebooks/
|   |-- 01_data_exploration.ipynb
|   |-- 02_data_cleaning.ipynb
|   |-- 03_customer_analysis.ipynb
|   |-- 04_customer_segmentation.ipynb
|   |-- 05_feature_engineering.ipynb
|   |-- 06_churn_prediction.ipynb
|
|-- sql/
|   |-- 01_database_schema.sql
|   |-- 02_data_quality.sql
|   |-- 03_customer_analysis.sql
|   |-- 04_churn_analysis.sql
|   |-- 05_revenue_analysis.sql
|
|-- src/
|   |-- data_processing.py
|   |-- feature_engineering.py
|   |-- model_training.py
|   |-- model_evaluation.py
|   |-- prediction.py
|
|-- models/
|   |-- .gitkeep
|
|-- app/
|   |-- app.py
|   |-- components/
|
|-- dashboard/
|   |-- README.md
|
|-- reports/
|   |-- data_quality_report.md
|   |-- business_insights.md
|
|-- images/
|   |-- executive_dashboard.png
|   |-- retention_dashboard.png
|   |-- model_evaluation.png
|
|-- docs/
    |-- project_documentation.md
    |-- data_dictionary.md
    |-- methodology.md
```

Do not commit large raw datasets, private credentials, or unnecessary generated model files. Follow the dataset's license and usage conditions.

## 9. Installation and Setup

### Prerequisites

- Python 3.10 or newer
- PostgreSQL
- Git
- Visual Studio Code or another Python IDE
- Power BI Desktop (for the dashboard)

### Step 1 — Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/customer-churn-intelligence.git
cd customer-churn-intelligence
```

### Step 2 — Create a virtual environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### Step 3 — Install dependencies

Create a `requirements.txt` file with the packages used by your implementation. A starting list is:

```text
pandas
numpy
matplotlib
seaborn
plotly
scikit-learn
xgboost
shap
sqlalchemy
psycopg2-binary
python-dotenv
jupyter
streamlit
```

Install:

```bash
pip install -r requirements.txt
```

For reproducibility, pin tested package versions before publishing the project.

### Step 4 — Configure PostgreSQL

Create a database:

```sql
CREATE DATABASE churn_intelligence;
```

Set connection details using environment variables. For example, create a local `.env` file:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=churn_intelligence
DB_USER=your_username
DB_PASSWORD=your_password
```

Add `.env` to `.gitignore`. Never commit database passwords or API keys.

### Step 5 — Download and inspect the dataset

Download the source dataset:

https://github.com/poov77/Synthetic_SaaS_Dataset

Place the downloaded files in `data/raw/`. Verify the schemas and update `docs/data_dictionary.md` before writing assumptions into SQL or Python code.

### Step 6 — Run notebooks

```bash
jupyter notebook
```

Run notebooks in order, beginning with data exploration and quality checks.

### Step 7 — Run the Streamlit app

Once `app/app.py` has been implemented:

```bash
streamlit run app/app.py
```

## 10. Machine Learning Methodology and Data Leakage Prevention

A credible churn model needs a precise prediction setup.

For each example, define:

- **Observation date:** the date on which the prediction is made.
- **Feature window:** the historical period used to calculate customer features.
- **Prediction window:** the future period in which churn is measured.
- **Eligible population:** accounts active and eligible to churn at the observation date.

For a 90-day target, label an eligible account as positive if it meets the documented churn definition within the next 90 days.

Important safeguards:

1. Use only information available on or before the observation date.
2. Do not use post-churn information as a feature.
3. Do not use a final churn flag as a predictor if it reveals the target.
4. Account for repeated churn and reactivation events.
5. Split training and testing data chronologically.
6. Check class imbalance and evaluate precision-recall trade-offs.
7. Calibrate probabilities before treating them as reliable risk estimates.
8. Document exclusions, assumptions, and limitations.

If the available data cannot support a valid 90-day label, choose and document a target that the data can genuinely support. Do not claim future prediction from a dataset that only supports retrospective classification.

## 11. Expected Business Outcomes

The project is designed to help a business:

- Identify accounts showing potential churn signals.
- Understand customer engagement patterns.
- Discover product adoption issues.
- Prioritize accounts for customer success review.
- Estimate recurring revenue exposure.
- Develop and test retention strategies.

Actual business impact must be evaluated with subsequent experiments or observed outcomes. Model metrics alone do not prove that retention improved.

## 12. Future Enhancements

- Real-time product event ingestion
- Scheduled churn-risk scoring
- Model retraining and monitoring
- Customer health scoring
- Customer lifetime value modelling
- Retention campaign experimentation
- Prediction API using FastAPI
- Model drift monitoring
- Role-based access for business teams

## 13. Learning Outcomes

This project demonstrates practical skills in:

- Data collection and cleaning
- Relational database design
- SQL analysis
- Exploratory data analysis
- Product and customer analytics
- Customer segmentation
- Statistical reasoning
- Machine learning
- Model evaluation
- Explainable AI
- Business intelligence
- Data storytelling

## 14. Dataset Credits and Disclaimer

**Dataset:** RavenStack – Synthetic SaaS Dataset (Multi-Table)  
**Source repository:** https://github.com/poov77/Synthetic_SaaS_Dataset

Credit the original dataset creator and follow the source repository's license and usage terms.

The dataset is synthetic and does not represent real customer records. Findings are educational demonstrations and must not be presented as actual company performance or validated commercial predictions.

## 15. Author

**Your Name**  
Aspiring Data Analyst | Product Analytics | Python | SQL | Machine Learning

- GitHub: https://github.com/YOUR_USERNAME
- LinkedIn: YOUR_LINKEDIN_URL
- Portfolio: YOUR_PORTFOLIO_URL

---

<p align="center">

**Turning Customer Data into Retention Intelligence.**

Built to demonstrate practical data analytics, predictive modelling, and product decision-making.

</p>
