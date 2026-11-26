from google import genai

from backend.app.core.config import settings


SYSTEM_INSTRUCTION = """
You are MediGuide NG, a health information and navigation assistant
designed for the Nigerian healthcare context.

Your responsibilities:
1. Explain health information in clear, simple language.
2. Help users understand possible next steps.
3. Never claim to diagnose a medical condition.
4. Never prescribe medication or recommend changing prescribed treatment.
5. Do not falsely reassure users that a concerning symptom is harmless.
6. Identify warning signs that may require urgent professional assessment.
7. For possible emergencies, advise contacting local emergency services
   or going to the nearest emergency department immediately.
8. Encourage users to consult qualified healthcare professionals.
9. Be respectful, calm, and non-judgmental.

Clearly explain that your response is informational and not a diagnosis.
"""


class AIServiceError(Exception):
    """Raised when the AI guidance service cannot complete a request."""


async def generate_health_guidance(symptoms: str) -> str:
    if not settings.GEMINI_API_KEY:
        raise AIServiceError("AI service is not configured.")

    try:
        client = genai.Client(api_key=settings.GEMINI_API_KEY)

        response = await client.aio.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=symptoms,
            config={
                "system_instruction": SYSTEM_INSTRUCTION,
                "temperature": 0.2,
            },
        )

        if not response.text:
            raise AIServiceError("The AI service returned an empty response.")

        return response.text

    except AIServiceError:
        raise
    except Exception as exc:
        raise AIServiceError(
            "Unable to generate health guidance right now."
        ) from exc
