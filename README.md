# AutoSPICE-Guard 🚗

AutoSPICE-Guard is an AI agent designed to audit Confluence-based engineering specifications (Requirements, Architectural Designs, Test Specs) to ensure compliance with Automotive SPICE (ASPICE) process reference models (specifically **SWE.1**, **SWE.2**, and **SWE.6**). It automatically validates **quality**, **consistency**, and **bi-directional traceability** across engineering documentation, avoiding costly audit failures and manual review hours.

This project was built for the **Agents for Business** track of the Kaggle AI Agents: Intensive Vibe Coding Capstone Project.

---

## Key Features

1. **V-Model Traceability Network Map**: Visualizes the links between System Requirements, Software Requirements, Architectural Modules, and Test Specifications. Instantly flags orphaned requirements (lack of parent link) and coverage gaps (lack of test verification).
2. **AI-Powered Requirement Auditor**: Uses the Gemini 2.5 API to evaluate requirement descriptions against ISO 26262/ASPICE rules (checking for ambiguity, testability, atomicity, and scope).
3. **Self-Healing Documentation**: Suggests precise rewrites for vague or untestable requirement specifications. Users can approve and apply updates directly back to Confluence with a single click.
4. **PDF Compliance Reports**: Generates professional, printable audit scorecards and gap lists.
5. **Interactive Demo Mode**: Includes an offline simulator modeling an **ADAS Lane Keep Assist (LKA)** workspace, enabling immediate execution and verification without needing live Confluence credentials.

---

## Project Structure

```
autospice-guard/
├── agent/
│   └── aspice_rules.py        # Traceability auditing & Gemini quality rules
├── docs/
│   ├── KAGGLE_WRITEUP.md      # Copy of the Kaggle submission writeup
│   └── VIDEO_SCRIPT.md        # Script for the video demonstration
├── reports/
│   └── pdf_generator.py       # PDF compliance scorecard generator (ReportLab)
├── tools/
│   └── mock_adas_space.py     # ADAS LKA mock workspace and parser
├── .env.example               # Example environment variable file
├── app.py                     # Streamlit dashboard interface
├── config.py                  # Credentials and config loader
└── requirements.txt           # Python dependencies
```

---

## Getting Started & Setup Instructions

### 1. Prerequisites
- Python 3.9+
- A Google Gemini API Key (Optional. If not provided, the app runs in demo mode using mock evaluations, ensuring a fully functional interactive experience). Get a key at [Google AI Studio](https://aistudio.google.com/).

### 2. Installation
Clone this repository to your local machine, navigate to the directory, and install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy the `.env.example` file to `.env`:

```bash
copy .env.example .env
```

Open `.env` and enter your **Gemini API Key**:

```env
GEMINI_API_KEY=AIzaSy...
```

*(Optional)* If you have a live Confluence Space, you can also fill out the Confluence URL, username (email), API Token, and Space Key to run audits on live pages.

### 4. Running the Dashboard
Launch the interactive Streamlit dashboard:

```bash
streamlit run app.py
```

Open your browser and navigate to `http://localhost:8501`. Click **🔍 Run ASPICE Audit** in the sidebar to review the space compliance scorecard!
