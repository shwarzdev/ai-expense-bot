import json
import logging
from openai import AsyncOpenAI
from config import OPENAI_API_KEY

client = AsyncOpenAI(api_key=OPENAI_API_KEY)

logger = logging.getLogger(__name__)

# categories I actually use - feel free to change these
CATEGORIES = [
    "food", "groceries", "transport", "entertainment",
    "health", "shopping", "utilities", "housing", "other"
]

SYSTEM_PROMPT = """You are a personal expense parser. Extract expense information from natural language messages.

Return a JSON object with these fields:
- amount: number (required, must be positive)
- category: one of {categories}
- description: short string describing what was bought/spent on

If you can't figure out the amount, return null for amount.
Only return the JSON, nothing else.""".format(categories=", ".join(CATEGORIES))


async def parse_expense(text: str) -> dict | None:
    """
    Takes a natural language string like "spent 500 on groceries at Whole Foods"
    and returns parsed expense data.

    Returns None if parsing fails or no valid amount found.
    """
    try:
        res = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text}
            ],
            temperature=0,
            max_tokens=150,
            response_format={"type": "json_object"}
        )

        raw = res.choices[0].message.content
        data = json.loads(raw)

        # basic validation
        if not data.get("amount") or data["amount"] <= 0:
            return None

        if data.get("category") not in CATEGORIES:
            data["category"] = "other"

        if not data.get("description"):
            data["description"] = text[:100]  # fallback to original message

        return data

    except json.JSONDecodeError:
        logger.warning("GPT returned invalid JSON for input: %s", text)
        return None
    except Exception as e:
        logger.error("OpenAI API error: %s", e)
        return None
