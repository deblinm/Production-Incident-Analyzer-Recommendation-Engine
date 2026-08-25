import os
from loguru import logger
from groq import  AsyncGroq
from groq.types.chat import ChatCompletionMessageParam
from dotenv import load_dotenv,find_dotenv

# Load the .env file from the current directory
load_dotenv(find_dotenv(),override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    logger.warning("GROQ_API_KEY environment variable is missing!")

groq_client = AsyncGroq(api_key=GROQ_API_KEY)

async def generate_incident_mitigation (
        active_summary : str,
        active_description : str,
        historical_tickets : list
) -> str:
    """
    Formats matched past tickets into a RAG prompt and queries Groq LLM.
    """
    history_text = ""
    for idx, ticket in enumerate(historical_tickets,1):
        history_text += (
            f"\n--- Past Ticket #{idx} ---\n"
            f"Summary: {ticket.summary}\n"
            f"Resolution: {ticket.resolution_steps}\n"
        )

    if not history_text:
        history_text = "No matching historical tickets found."

    user_prompt = f"""
    Here are similar past resolved incidents:
    {history_text}

    --------------------------------------------------
    Here is today's active incident needing resolution:
    Summary: {active_summary}
    Description: {active_description}

    Based on the past incidents, provide 2-3 quick, actionable mitigation steps to fix this active issue.
    """

    messages:list[ChatCompletionMessageParam] = [{"role": "user", "content": user_prompt}]

    logger.info("Querying Groq LLM for mitigation advice...")

    response = await groq_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=messages,
        temperature=0.2
    )

    logger.success("Groq response received successfully.")
    return response.choices[0].message.content



