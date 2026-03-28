"""
Debate Club — 2-agent debate built with AgentScope + GPT-4o
============================================================
Two AI agents (Pro & Con) argue opposite sides of any topic you give them.
A Judge agent watches the whole debate and delivers a final verdict.

Run:
    python main.py
"""

import asyncio
import os
import sys

from dotenv import load_dotenv

load_dotenv()  # loads OPENAI_API_KEY (and any other vars) from .env

from agentscope.agent import ReActAgent
from agentscope.formatter import OpenAIChatFormatter, OpenAIMultiAgentFormatter
from agentscope.memory import InMemoryMemory
from agentscope.message import Msg
from agentscope.model import OpenAIChatModel
from agentscope.pipeline import MsgHub

# ── built-in debate topics (used when user types a number) ───────────────────
PRESET_TOPICS = [
    "Artificial intelligence will do more good than harm to society",
    "Remote work is better than working from an office",
    "Social media has had a net negative effect on society",
    "University degrees are still worth pursuing in 2025",
    "Electric vehicles are ready to fully replace petrol cars today",
    "Humans should prioritise Mars colonisation over solving Earth's problems",
]

BANNER = """
╔══════════════════════════════════════════════════════════════╗
║            Debate Club — Powered by AgentScope               ║
║       Two AI agents argue opposite sides of any topic        ║
╚══════════════════════════════════════════════════════════════╝
"""


# ── helpers ──────────────────────────────────────────────────────────────────

def divider(label: str = "") -> None:
    line = "─" * 60
    if label:
        pad = (60 - len(label) - 2) // 2
        print(f"\n{'─'*pad} {label} {'─'*pad}\n")
    else:
        print(f"\n{line}\n")


def get_model(stream: bool = True) -> OpenAIChatModel:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print(
            "\n[ERROR] OPENAI_API_KEY is not set.\n"
            "Export it first:\n"
            "  export OPENAI_API_KEY=sk-...\n"
        )
        sys.exit(1)
    return OpenAIChatModel(
        model_name="gpt-4o",
        api_key=api_key,
        stream=stream,
        generate_kwargs={"temperature": 0.8},
    )


# ── agent factory ─────────────────────────────────────────────────────────────

def build_agents(topic: str):
    """Create Pro debater, Con debater, and Judge."""

    pro = ReActAgent(
        name="Pro",
        sys_prompt=(
            f"You are a sharp, persuasive debater arguing STRONGLY IN FAVOUR of "
            f"the following motion:\n\n'{topic}'\n\n"
            "Your job is to make the most compelling case FOR this position. "
            "Be confident, use evidence and logic, and directly counter the "
            "opposing side's arguments. Keep each response focused — 3 to 5 "
            "sentences max. Do NOT agree with the opposition."
        ),
        model=get_model(stream=True),
        formatter=OpenAIMultiAgentFormatter(),
        memory=InMemoryMemory(),
    )

    con = ReActAgent(
        name="Con",
        sys_prompt=(
            f"You are a sharp, persuasive debater arguing STRONGLY AGAINST "
            f"the following motion:\n\n'{topic}'\n\n"
            "Your job is to make the most compelling case AGAINST this position. "
            "Be confident, use evidence and logic, and directly counter the "
            "opposing side's arguments. Keep each response focused — 3 to 5 "
            "sentences max. Do NOT agree with the opposition."
        ),
        model=get_model(stream=True),
        formatter=OpenAIMultiAgentFormatter(),
        memory=InMemoryMemory(),
    )

    judge = ReActAgent(
        name="Judge",
        sys_prompt=(
            f"You are an impartial debate judge evaluating the following motion:\n\n"
            f"'{topic}'\n\n"
            "You have watched a full debate between Pro (arguing FOR) and Con "
            "(arguing AGAINST). At the end, you will:\n"
            "1. Briefly summarise the strongest argument from each side (1-2 sentences each)\n"
            "2. Declare a winner based purely on argument quality and logic — NOT your personal views\n"
            "3. Give a short reason for your decision\n"
            "Be fair, concise, and decisive."
        ),
        model=get_model(stream=False),
        formatter=OpenAIChatFormatter(),
        memory=InMemoryMemory(),
    )

    return pro, con, judge


# ── debate runner ─────────────────────────────────────────────────────────────

async def run_debate(topic: str, rounds: int = 3) -> None:
    """Run a full debate between Pro and Con, then get the Judge's verdict."""

    pro, con, judge = build_agents(topic)

    divider("MOTION")
    print(f'  "{topic}"')
    divider()
    print(f"  Rounds: {rounds}   |   Pro vs Con   |   Judge delivers final verdict\n")

    # ── opening statements ────────────────────────────────────────────────────
    divider("OPENING STATEMENTS")

    async with MsgHub(participants=[pro, con]):
        await pro(Msg(
            "user",
            "Make your opening statement arguing FOR the motion. Be concise and punchy.",
            "user",
        ))
        await con(Msg(
            "user",
            "Make your opening statement arguing AGAINST the motion. Be concise and punchy.",
            "user",
        ))

    # ── debate rounds ─────────────────────────────────────────────────────────
    for r in range(1, rounds + 1):
        divider(f"ROUND {r}")

        async with MsgHub(participants=[pro, con]):
            await pro(Msg(
                "user",
                f"Round {r}: Respond to Con's last argument and reinforce your position.",
                "user",
            ))
            await con(Msg(
                "user",
                f"Round {r}: Respond to Pro's last argument and reinforce your position.",
                "user",
            ))

    # ── closing statements ────────────────────────────────────────────────────
    divider("CLOSING STATEMENTS")

    async with MsgHub(participants=[pro, con]):
        await pro(Msg(
            "user",
            "Give your closing statement. Summarise why your side wins this debate.",
            "user",
        ))
        await con(Msg(
            "user",
            "Give your closing statement. Summarise why your side wins this debate.",
            "user",
        ))

    # ── judge's verdict (outside MsgHub — judge speaks alone) ────────────────
    divider("JUDGE'S VERDICT")

    # Build a summary of the debate for the judge
    debate_summary = (
        f"The debate motion was: '{topic}'\n"
        "Pro argued FOR the motion, Con argued AGAINST it.\n"
        "You have observed all rounds. Please deliver your verdict now."
    )

    await judge(Msg("user", debate_summary, "user"))

    divider("DEBATE COMPLETE")


# ── topic selection ──────────────────────────────────────────────────────────

def pick_topic() -> tuple[str, int]:
    """Ask the user to pick or type a debate topic and choose round count."""
    print(BANNER)
    print("Choose a debate topic:\n")
    for i, t in enumerate(PRESET_TOPICS, 1):
        print(f"  {i}. {t}")
    print("\n  Or type your own topic and press Enter.")
    print()

    raw = input("Your choice: ").strip()

    if raw.isdigit() and 1 <= int(raw) <= len(PRESET_TOPICS):
        topic = PRESET_TOPICS[int(raw) - 1]
    elif raw:
        topic = raw
    else:
        topic = PRESET_TOPICS[0]
        print(f"No input — using default topic: {topic}")

    print()
    rounds_raw = input("How many debate rounds? (default: 3, max: 5): ").strip()
    rounds = int(rounds_raw) if rounds_raw.isdigit() else 3
    rounds = max(1, min(rounds, 5))

    return topic, rounds


# ── entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    topic, rounds = pick_topic()
    asyncio.run(run_debate(topic, rounds))


if __name__ == "__main__":
    main()