"""Command-line entry point for the AI Project Planner."""

import asyncio

from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.supervisor import build_supervisor
from config import load_settings
from utils.run_logging import create_run_logger, log_adk_event

APP_NAME = "ai_project_planner"
USER_ID = "local_user"


async def run_planner(prompt: str) -> None:
    settings = load_settings()
    logger, run_id, log_path = create_run_logger()
    seen_agents: set[str] = set()

    logger.info("========== PLANNING RUN %s STARTED ==========", run_id)
    logger.info("[RUN] User submitted a project description")

    try:
        # ADK's Python LiteLLM connector uses the Chat Completions interface.
        model = LiteLlm(
            model=f"openai/{settings.lehmus_model}",
            api_base=settings.lehmus_base_url,
            api_key=settings.lehmus_api_key,
        )

        agent = build_supervisor(model)
        session_service = InMemorySessionService()
        session = await session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
        )

        runner = Runner(
            agent=agent,
            app_name=APP_NAME,
            session_service=session_service,
        )

        message = types.Content(
            role="user",
            parts=[types.Part(text=prompt)],
        )

        print("\nGenerating project plan...\n")
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=session.id,
            new_message=message,
        ):
            log_adk_event(logger, event, seen_agents)

            if event.is_final_response() and event.content:
                for part in event.content.parts or []:
                    if part.text:
                        print(part.text)

        logger.info("[RUN] Agent events observed: %s", ", ".join(sorted(seen_agents)) or "none")
        logger.info("========== PLANNING RUN %s FINISHED ==========", run_id)
        print(f"\nRun log saved to: {log_path}")

    except Exception:
        logger.exception("[ERROR] Planning run failed")
        logger.info("========== PLANNING RUN %s FAILED ==========", run_id)
        raise


def main() -> None:
    print("=== AI Project Planner ===")
    print("Describe the project and include deadline and available hours.")
    print("Type 'exit' to quit.\n")

    try:
        load_settings()
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from exc

    while True:
        try:
            prompt = input("Project description> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if prompt.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break
        if not prompt:
            continue

        try:
            asyncio.run(run_planner(prompt))
        except Exception as exc:
            print(f"\nThe planning run failed: {type(exc).__name__}: {exc}")
            print("Check the run log, model configuration and VPN connection.\n")


if __name__ == "__main__":
    main()
