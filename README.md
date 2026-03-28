# Debate Club

A multi-agent debate simulator built with [AgentScope](https://github.com/modelscope/agentscope) and GPT-4o. Two AI agents argue opposite sides of any topic you choose, while an impartial Judge delivers the final verdict.

---

## How It Works

| Agent | Role |
|-------|------|
| **Pro** | Argues strongly *in favour* of the motion |
| **Con** | Argues strongly *against* the motion |
| **Judge** | Watches the full debate and declares a winner |

Each debate follows this structure:

1. **Opening statements** — Pro and Con each make their case
2. **Debate rounds** — agents respond to each other (1–5 rounds)
3. **Closing statements** — each side summarises why they win
4. **Judge's verdict** — impartial ruling with reasoning

---

## Requirements

- Python 3.14+
- An [OpenAI API key](https://platform.openai.com/api-keys)

---

## Setup

**1. Clone the repo**

```bash
git clone <your-repo-url>
cd Debate
```

**2. Create and activate the virtual environment**

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Add your OpenAI API key**

Create a `.env` file in the project root:

```
OPENAI_API_KEY=sk-...
```

> `.env` is listed in `.gitignore` and will never be committed.

---

## Usage

```bash
python debate_club/main.py
```

You will be prompted to:

1. **Pick a topic** — choose a preset number or type your own
2. **Choose rounds** — enter a number between 1 and 5 (default: 3)

### Preset topics

| # | Topic |
|---|-------|
| 1 | Artificial intelligence will do more good than harm to society |
| 2 | Remote work is better than working from an office |
| 3 | Social media has had a net negative effect on society |
| 4 | University degrees are still worth pursuing in 2025 |
| 5 | Electric vehicles are ready to fully replace petrol cars today |
| 6 | Humans should prioritise Mars colonisation over solving Earth's problems |

---

## Project Structure

```
Debate/
├── debate_club/
│   └── main.py          # Entry point — agents, debate loop, CLI
├── .env                 # Your API key (never committed)
├── .gitignore
├── .python-version      # Pins Python 3.14
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `agentscope` | Multi-agent framework (ReActAgent, MsgHub, memory) |
| `openai` | GPT-4o API client |
| `python-dotenv` | Loads `.env` file at startup |
