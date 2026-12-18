# 🚀 MMM Copilot – Agentic AI for Marketing Analytics

An AI-powered Marketing Mix Modeling (MMM) Copilot built using **LangGraph, LangChain, Python, and LLMs**. The application combines Agentic AI, Bayesian MMM, Text-to-SQL, and Retrieval-Augmented Generation (RAG) to make marketing analytics more accessible through natural language interactions.

The goal is to bridge the gap between complex marketing analytics workflows and business users by allowing them to interact with analytical tools using simple questions.

---



## 🎯 Project Objective

Marketing analytics often involves working with multiple tools, databases, statistical models, and technical documentation.

MMM Copilot provides a unified interface where users can:

- Ask questions about marketing performance and MMM.
- Retrieve information from marketing analytics knowledge sources.
- Query structured business data using natural language.
- Access Bayesian MMM insights and media effectiveness metrics.
- Receive consolidated answers through an AI-powered interface.

## 🏗️ System Architecture

The application uses **LangGraph** to orchestrate multiple specialized tools through a central routing mechanism.

<img width="311" height="313" alt="image" src="https://github.com/user-attachments/assets/300a87c7-2138-48e4-83f1-d94f3b053d39" />


### Workflow Explanation

The workflow starts with a central Router node, which identifies the intent of the user's question and directs it to the appropriate tool.

| Component | Responsibility |
|---|---|
| Router | Understands user intent and routes queries to the appropriate workflow. |
| MMM Tool | Handles Marketing Mix Modeling-related analytical queries. |
| RAG Tool | Retrieves relevant information from the knowledge base. |
| SQL Draft | Generates SQL queries from natural language questions. |
| SQL Review | Reviews generated SQL before execution. |
| SQL Tool | Executes approved SQL queries against the database. |
| Unsupported | Handles queries outside the application's supported capabilities. |
| Answer | Combines tool outputs and generates the final response. |

### Why LangGraph?

LangGraph provides a flexible orchestration framework for building stateful, multi-step AI workflows.

In this project, it enables:

- Conditional routing based on user intent.
- Integration of multiple specialized tools.
- Controlled execution of SQL queries.
- Separation of responsibilities across different agent nodes.
- Centralized response generation.

---

## 🧠 Core Capabilities

### 1. Bayesian Marketing Mix Modeling

Integrated a Bayesian MMM workflow using **PyMC-Marketing**.

Key capabilities include:

- Geometric adstock transformation to capture media carryover effects.
- Logistic saturation to model diminishing returns.
- Channel-level contribution analysis.
- ROAS (Return on Ad Spend).
- Marginal ROAS analysis.
- Bayesian uncertainty estimation using credible intervals.

### 2. Natural Language to SQL

Users can query structured marketing and sales data without manually writing SQL.

The SQL workflow follows three stages:

1. **SQL Draft:** Generates a SQL query based on the user's question.
2. **SQL Review:** Reviews the generated query before execution.
3. **SQL Tool:** Executes the approved query and returns the results.

This separation improves control over database interactions.

### 3. Retrieval-Augmented Generation (RAG)

The RAG component retrieves relevant information from the available knowledge base to answer conceptual and documentation-related questions.

It helps connect domain-specific marketing knowledge with LLM-powered responses.

### 4. Intelligent Query Routing

The Router determines which capability is most relevant to the user's question.

Instead of sending every query through a single LLM chain, the system uses specialized tools for different tasks.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Agent Orchestration | LangGraph |
| LLM Framework | LangChain |
| Statistical Modeling | PyMC-Marketing |
| Machine Learning | Scikit-learn |
| Database | SQLite |
| RAG | Embeddings, Vector Database |
| Frontend | Streamlit |
| Version Control | Git, GitHub |
| Containerization | Docker |

---

## 📂 Project Structure

```text
mmm-copilot/
│
├── app/
│   └── streamlit_app.py
│
├── mmm_copilot/
│   ├── agents/
│   │   ├── graph.py
│   │   ├── nodes.py
│   │   └── state.py
│   │
│   ├── tools/
│   │   ├── mmm_tool.py
│   │   ├── sql_tool.py
│   │   └── rag_tool.py
│   │
│   └── ...
│
├── data/
│   └── processed/
│       └── mmm.db
│
├── artifacts/
│   └── mmm/
│       └── results.json
│
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

*Note: This is a representative structure. Adjust the tree to match the actual files in your repository.*

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone (https://github.com/adi180397/mmm-copilot)
cd mmm-copilot
```

### 2. Create a Virtual Environment

```bash
python -m venv myenv
```

Activate it on Windows:

```powershell
myenv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Configure the required LLM provider credentials and other application settings in your environment.

Do not commit API keys or sensitive credentials to GitHub.

### 5. Run the Application

```bash
streamlit run app/streamlit_app.py
```

The application will be available at:

```text
http://localhost:8501
```

---

## 🐳 Docker Deployment

The project can be packaged as a Docker image for containerized deployment.

Build the image:

```bash
docker build -t YOUR_DOCKERHUB_USERNAME/mmm-copilot:latest .
```

Push the image to Docker Hub:

```bash
docker push YOUR_DOCKERHUB_USERNAME/mmm-copilot:latest
```

Pull the image:

```bash
docker pull YOUR_DOCKERHUB_USERNAME/mmm-copilot:latest
```

---

## 💡 Key Learnings

Building this project provided hands-on experience with:

- Designing multi-agent workflows using LangGraph.
- Implementing conditional routing and tool orchestration.
- Integrating Bayesian statistical modeling with Agentic AI.
- Building natural language interfaces for structured databases.
- Implementing RAG-based knowledge retrieval.
- Connecting LLMs with domain-specific analytical tools.
- Structuring an end-to-end Python application.

---

## 🔮 Future Improvements

- Add more advanced MMM diagnostics and model interpretation capabilities.
- Improve agent evaluation and response reliability.
- Introduce automated marketing budget optimization.
- Add interactive media response curves and scenario simulations.
- Expand the knowledge base with additional MMM documentation.
- Deploy the application to a cloud environment.

---

## 🤝 Connect

I'm interested in building practical AI applications that combine Data Science, Machine Learning, Marketing Analytics, and Agentic AI.

Feel free to explore the repository, share feedback, or connect!

**GitHub:** https://github.com/adi180397

**LinkedIn:** https://www.linkedin.com/feed/foryou/

---

⭐ If you find this project interesting, consider giving the repository a star!
