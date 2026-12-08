# Head of Data — Course Projects (Group 3)

A set of six hands-on projects from the **Head of Data** course at Albert School. They cover Git workflows, web scraping, SQL in BigQuery, API automation, NLP information retrieval and a local RAG chatbot.

**Team (Group 3):** Hadiqa Javaid, Nayé Kanoute, Yu Tung Cheng, Nicholas Dollet

---

## Projects

| # | Folder | Topic | Stack |
|---|---|---|---|
| 1 | [`github_tests`](github_tests) | Git branching and merging | Git, GitHub |
| 2 | [`email_parsing_project`](email_parsing_project) | Extract order data from Deliveroo email receipts | Python, BeautifulSoup, regex |
| 3 | [`deliveroo_plus_tagging`](deliveroo_plus_tagging) | Detect Deliveroo Plus subscription periods | BigQuery SQL |
| 4 | [`slack_api_project`](slack_api_project) | Slack bot: messages, image upload, Wikipedia replies | Python, Slack SDK, Slack Bolt |
| 5 | [`NLP_information_retrieval`](NLP_information_retrieval) | TF-IDF search, Levenshtein distance, classification evaluation | Python, NumPy, pandas, scikit-learn |
| 6 | [`streamlit_app`](streamlit_app) | RAG chatbot that answers questions about *Othello* | Streamlit, LangChain, ChromaDB, LM Studio |

---

### 1. GitHub tests
First-class exercise. Each member creates a branch, commits changes, and merges it into `main`. The branches are deleted after the merge.

### 2. Email parsing
Parses ~100 Deliveroo receipt emails (HTML) and extracts the order (number, date, delivery fee, total), the restaurant, the customer and the ordered items (quantity, name, price). The output is saved to `results.json`.
- Script: `email_parsin_group_3.py`
- Details: see the [project README](email_parsing_project/README.md)

### 3. Deliveroo Plus tagging
A BigQuery query that builds an enriched table from a synthetic Deliveroo Plus dataset. It uses window functions (`LAG`, running `SUM`) to group consecutive free-delivery orders per customer into sessions. A customer is tagged as subscribed when a session has at least 3 consecutive free deliveries. Each order is then tagged as inside or outside a subscription.

### 4. Slack API
A Python script with three parts:
1. Send a message to a Slack channel.
2. Upload all images from a folder to the channel.
3. Listen for messages that start with `Wikipedia:` and reply with a summary of the Wikipedia page (Socket Mode).

### 5. NLP information retrieval
| Notebook | Content |
|---|---|
| `tf_idf.ipynb` | TF-IDF and cosine similarity implemented from scratch to find the 5 closest products for each search query |
| `levenshtein_distance.ipynb` | Levenshtein distance with dynamic programming, batch computation on word pairs, and runtime analysis by string length |
| `document_classification.ipynb` | Evaluation of a product classifier against ground truth: accuracy (84.5%), per-class precision, recall, F1 and confusion matrix |

### 6. Streamlit RAG chatbot
A chatbot that answers questions about Shakespeare's *Othello* and cites the source passages.
- `ingest.py` splits `othello.txt` into chunks, embeds them with `all-MiniLM-L6-v2` and stores them in ChromaDB.
- `main_app.py` retrieves the top 3 chunks and sends them to a local LLM (Ministral 3B) served by LM Studio.
- Setup: see the [project README](streamlit_app/README.md)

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
| Slack API | `pip install slack_sdk slack_bolt wikipedia` | Set the `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` environment variables, then `python slack_api.py` |
| NLP | `pip install pandas numpy matplotlib scikit-learn` | Open the notebooks in Jupyter |
| Streamlit | `pip install -r requirements.txt` | Start the LM Studio local server, then `python ingest.py` and `streamlit run main_app.py` |
