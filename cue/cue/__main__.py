import uvicorn

from cue.config import get_settings


def main() -> None:
    settings = get_settings()
    uvicorn.run("cue.server:app", host=settings.host, port=settings.port, log_level="info")


if __name__ == "__main__":
    main()
