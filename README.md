# End-to-End Data Toolkit for a Food-Delivery Business

This repository shows the main tasks of a data team in a consumer business such as Deliveroo or a retailer, from raw data to tools that teams use every day. Order data first comes in as unstructured email receipts, so we **parse them into structured JSON**. In the data warehouse, we **use SQL in BigQuery to detect Deliveroo Plus subscribers**, which supports loyalty and retention analysis. To find products in a messy catalog, we **build search and text-matching tools with NLP** (TF-IDF, Levenshtein distance) and evaluate a product classifier. To share information with teams, we **automate Slack messages with a bot**. Finally, we **build a local RAG chatbot** that answers questions from a document and cites its sources.

**Team (Group 3):** Hadiqa Javaid, Nayé Kanoute, Yu Tung Cheng, Nicholas Dollet — Head of Data course, Albert School.

---

## How to run

Each project runs on its own. Create a virtual environment, install the libraries for that project, and change the hard-coded file paths to your own folders.

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
```

| Project | Install | Run |
|---|---|---|
| Email parsing | `pip install beautifulsoup4 requests` | `python email_parsin_group_3.py` |
| Deliveroo Plus | — | Run the `.sql` file in BigQuery (change the project and dataset names) |
| NLP | `pip install pandas numpy matplotlib scikit-learn` | Open the notebooks in Jupyter |
| Slack API | `pip install slack_sdk slack_bolt wikipedia` | Set the `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` environment variables, then `python slack_api.py` |
| Streamlit | `pip install -r requirements.txt` | Start the LM Studio local server, then `python ingest.py` and `streamlit run main_app.py` |

---

## Projects

| # | Folder | Business question | Stack |
|---|---|---|---|
| 1 | [`email_parsing_project`](email_parsing_project) | How do we turn order receipts into usable data? | Python, BeautifulSoup, regex |
| 2 | [`deliveroo_plus_tagging`](deliveroo_plus_tagging) | Which customers are subscribers, and which orders are inside a subscription? | BigQuery SQL |
| 3 | [`NLP_information_retrieval`](NLP_information_retrieval) | How do we match search queries to products and measure classification quality? | Python, NumPy, pandas, scikit-learn |
| 4 | [`slack_api_project`](slack_api_project) | How do we push information to teams automatically? | Python, Slack SDK, Slack Bolt |
| 5 | [`streamlit_app`](streamlit_app) | How do we let users ask questions about a document? | Streamlit, LangChain, ChromaDB, LM Studio |

---

### 1. Email parsing
Parses ~100 Deliveroo receipt emails (HTML) and extracts the order (number, date, delivery fee, total), the restaurant, the customer and the ordered items (quantity, name, price). The output is saved to `results.json`.
- Script: `email_parsin_group_3.py`
- Details: see the [project README](email_parsing_project/README.md)

### 2. Deliveroo Plus tagging
A BigQuery query that builds an enriched table from a synthetic Deliveroo Plus dataset. It uses window functions (`LAG`, running `SUM`) to group consecutive free-delivery orders per customer into sessions. A customer is tagged as subscribed when a session has at least 3 consecutive free deliveries. Each order is then tagged as inside or outside a subscription.

### 3. NLP information retrieval
| Notebook | Content |
|---|---|
| `tf_idf.ipynb` | TF-IDF and cosine similarity implemented from scratch to find the 5 closest products for each search query |
| `levenshtein_distance.ipynb` | Levenshtein distance with dynamic programming, batch computation on word pairs, and runtime analysis by string length |
| `document_classification.ipynb` | Evaluation of a product classifier against ground truth: accuracy (84.5%), per-class precision, recall, F1 and confusion matrix |

### 4. Slack API
A Python script with three parts:
1. Send a message to a Slack channel.
2. Upload all images from a folder to the channel.
3. Listen for messages that start with `Wikipedia:` and reply with a summary of the Wikipedia page (Socket Mode).

### 5. Streamlit RAG chatbot
A chatbot that answers questions about a document and cites the source passages. The demo uses Shakespeare's *Othello*.
- `ingest.py` splits `othello.txt` into chunks, embeds them with `all-MiniLM-L6-v2` and stores them in ChromaDB.
- `main_app.py` retrieves the top 3 chunks and sends them to a local LLM (Ministral 3B) served by LM Studio. No data leaves the computer.
- Setup: see the [project README](streamlit_app/README.md)
