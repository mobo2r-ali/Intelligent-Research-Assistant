<div align="center">

<img src="assets/readme/banner.png" alt="Intelligent Research Assistant Banner" width="100%">

# 🚀 Intelligent Research Assistant

### Your AI-Powered Gateway to Smarter Research

**Search • Extract • Analyze • Organize • Discover**

<br>

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Scikit-learn](https://img.shields.io/badge/Scikit--learn-Machine%20Learning-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)

[![GitHub Repository](https://img.shields.io/badge/GitHub-Repository-181717?style=flat-square&logo=github)](https://github.com/mobo2r-ali/Intelligent-Research-Assistant)
[![License](https://img.shields.io/badge/License-See%20LICENSE-blue?style=flat-square)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-329%20Passed-success?style=flat-square&logo=pytest)](tests/)

<br>

**Turning scattered information into organized knowledge.**

</div>

---

## 🧭 Table of Contents

- [🌌 Overview](#-overview)
- [✨ Key Features](#-key-features)
- [🖥️ Application Preview](#️-application-preview)
- [🏗️ Architecture](#️-architecture)
- [🧰 Technology Stack](#-technology-stack)
- [⚙️ Installation](#️-installation)
- [🚀 Run the Application](#-run-the-application)
- [📤 Export Research Results](#-export-research-results)
- [🧪 Testing](#-testing)
- [📚 Documentation](#-documentation)
- [🗺️ Project Roadmap](#️-project-roadmap)
- [🤝 Contributing](#-contributing)

---

## 🌌 Overview

**Intelligent Research Assistant** is a Python-based research
and information management application designed to simplify
the process of discovering, collecting, processing, and
organizing information from multiple research sources.

It combines web search, content extraction, data preprocessing,
Natural Language Processing (NLP), Machine Learning (ML),
advanced filtering, and local database storage in one
integrated workflow.

With an interactive Streamlit interface, users can explore
research results, evaluate relevance, manage saved records,
and export collected information into multiple formats.

### 🎯 The Mission

Make research workflows more organized, accessible,
and efficient through intelligent automation.

---

## ✨ Key Features

<table>
<tr>
<td width="50%">

### 🔎 Multi-Source Search

- GitHub
- Wikipedia
- OpenAlex
- arXiv
- Crossref

</td>
<td width="50%">

### 🌐 Web Extraction

- Web page extraction
- Content collection
- Structured research data
- Source metadata

</td>
</tr>
<tr>
<td width="50%">

### 🧹 Data Processing

- Text cleaning
- Data normalization
- Preprocessing pipeline
- Multilingual text handling

</td>
<td width="50%">

### 🧠 NLP & Machine Learning

- Tokenization
- Text analysis
- Keyword extraction
- Machine Learning classification

</td>
</tr>
<tr>
<td width="50%">

### 🎯 Intelligent Filtering

- Relevance scoring
- Result ranking
- Advanced filtering
- Duplicate handling

</td>
<td width="50%">

### 🗄️ Research Database

- SQLite storage
- Record management
- Search history
- JSON metadata

</td>
</tr>
<tr>
<td width="50%">

### 📊 Interactive Dashboard

- Streamlit interface
- Research overview
- Search results
- Research library

</td>
<td width="50%">

### 📦 Multiple Export Formats

- JSON
- CSV
- Excel
- PDF

</td>
</tr>
</table>

---

## 🖥️ Application Preview

Explore the actual application interface.

### 📊 Research Dashboard

<p align="center">
  <img src="assets/readme/dashboard.png" alt="Research Assistant Dashboard" width="100%">
</p>

### 🔎 Research Search

<p align="center">
  <img src="assets/readme/search.png" alt="Research Search Interface" width="100%">
</p>

### 📚 Research Library

<p align="center">
  <img src="assets/readme/library.png" alt="Research Library Interface" width="100%">
</p>

---

## 🏗️ Architecture

The project is organized into modular components.

```text
Intelligent-Research-Assistant/
│
├── app/
│   ├── app.py
│   ├── config.py
│   ├── database.py
│   ├── analysis.py
│   ├── search.py
│   ├── library.py
│   ├── components/
│   └── pages/
│
├── src/
│   ├── search/
│   ├── scraping/
│   ├── preprocessing/
│   ├── nlp/
│   ├── ml/
│   ├── filtering/
│   ├── database/
│   └── export/
│
├── tests/
│
├── notebooks/
│
├── docs/
│
├── assets/
│   └── readme/
│
├── data/
│
├── requirements.txt
├── LICENSE
└── README.md
```

### 🔄 Research Workflow

```text
Research Query
      │
      ▼
 Multi-Source Search
      │
      ▼
 Web Extraction
      │
      ▼
 Data Preprocessing
      │
      ▼
 NLP & Machine Learning
      │
      ▼
 Relevance Scoring
      │
      ▼
 Filtering & Ranking
      │
      ▼
 SQLite Database
      │
      ▼
 Streamlit Dashboard
      │
      ▼
 JSON | CSV | Excel | PDF
```

---

## 🧰 Technology Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Dashboard | Streamlit |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| NLP | NLTK, spaCy, Transformers |
| Web Extraction | BeautifulSoup, Trafilatura |
| Database | SQLite |
| Excel Export | OpenPyXL |
| PDF Generation | ReportLab |
| Testing | Pytest, Pytest-Cov |
| Code Quality | Ruff |

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/mobo2r-ali/Intelligent-Research-Assistant.git

cd Intelligent-Research-Assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux / macOS / WSL:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

---

## 🚀 Run the Application

Launch the Streamlit dashboard:

```bash
streamlit run app/app.py
```

Open the local URL displayed in the terminal.

---

## 📤 Export Research Results

The application supports four export formats.

| Format | Purpose |
|---|---|
| JSON | Structured research data |
| CSV | Tabular data exchange |
| Excel | Formatted spreadsheets |
| PDF | Readable research reports |

### Example

```python
from src.export import (
    export_json,
    export_csv,
    export_excel,
    export_pdf,
)

# Example: records retrieved from the research database
# records must be a list of dictionaries

export_json(records, "data/exports/results.json")
export_csv(records, "data/exports/results.csv")
export_excel(records, "data/exports/results.xlsx")
export_pdf(records, "data/exports/results.pdf")
```

### 🌍 Multilingual Support

The export pipeline preserves Unicode text in JSON, CSV,
and Excel files.

PDF generation also supports Persian and Arabic-script
text using dedicated text shaping and bidirectional
processing libraries.

> **PDF environment note:** The current PDF implementation
> expects Arial font files at the configured Windows/WSL paths.
> See [Export Documentation](docs/export.md).

---

## 🧪 Testing

The project includes automated tests for its core modules.

Run the complete test suite:

```bash
pytest -v
```

Run a specific module:

```bash
pytest tests/test_export.py -v
```

Run tests with coverage:

```bash
pytest --cov=src --cov-report=term-missing
```

**Previously verified test result: 329 passed.**

---

## 📚 Documentation

Detailed module documentation is available in `docs/`.

| Module | Documentation |
|---|---|
| Search Engine | [search_engine.md](docs/search_engine.md) |
| Web Scraping | [scraping.md](docs/scraping.md) |
| Preprocessing | [perprocessing.md](docs/perprocessing.md) |
| NLP | [nlp.md](docs/nlp.md) |
| Machine Learning | [machine_learning.md](docs/machine_learning.md) |
| Filtering | [filtering_search.md](docs/filtering_search.md) |
| Database | [database.md](docs/database.md) |
| Export | [export.md](docs/export.md) |

---

## 🗺️ Project Roadmap

| Stage | Description | Status |
|---|---|---|
| 0 | Planning & Architecture | ✅ Completed |
| 1 | Search Engine | ✅ Completed |
| 2 | Web Scraping | ✅ Completed |
| 3 | Data Preprocessing | ✅ Completed |
| 4 | Natural Language Processing | ✅ Completed |
| 5 | Machine Learning | ✅ Completed |
| 6 | Filtering & Advanced Search | ✅ Completed |
| 7 | SQLite Database | ✅ Completed |
| 8 | Streamlit Dashboard | ✅ Completed |
| 9 | Export, Testing & Documentation | 🔄 Finalization |

---

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome.

If you discover a bug or have an idea for a new feature,
please open an issue in the GitHub repository.

---

<div align="center">

### 🌟 Built to Make Research Smarter

**Intelligent Research Assistant**

*Search smarter. Analyze deeper. Discover more.*

<br>

[⬆ Back to Top](#-intelligent-research-assistant)

</div>
