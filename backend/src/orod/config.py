from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

GuideMode = Literal["off", "rule", "model"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="OROD_",
        env_file=("../.env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: str = "development"
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    frontend_origin: str = "http://localhost:5173"
    # Host headers the API answers to. Anything else is refused, which is what stops a
    # web page from reaching the API through DNS rebinding.
    allowed_hosts: list[str] = Field(default_factory=lambda: ["localhost", "127.0.0.1"])
    # Bearer token every API request must carry. Left empty, one is generated on first
    # start into `api_token_path` (mode 0600) and reused; the dashboard's dev proxy reads it.
    api_token: SecretStr = SecretStr("")
    api_token_path: Path = Path("../data/api-token")

    database_path: Path = Path("../data/orod.sqlite3")
    checkpoint_path: Path = Path("../data/checkpoints.sqlite3")
    chroma_path: Path = Path("../data/chroma")
    workspace_root: Path = Path("../workspaces")
    fixture_root: Path = Field(
        default_factory=lambda: Path(__file__).parents[2] / "tests" / "fixtures"
    )

    ollama_base_url: str = "http://localhost:11434"
    chat_model: str = "qwen2.5-coder:14b"
    embedding_model: str = "nomic-embed-text"
    # Ollama picks its own window when none is sent - 4k tokens on many machines - and
    # silently drops whatever does not fit, so the size is always stated.
    ollama_num_ctx: int = Field(default=16_384, ge=2_048)
    # A small model can repeat itself without end. The limit ends such an answer long before
    # the timeout, and leaves room for about ten ordinary edits.
    ollama_max_output_tokens: int = Field(default=2_048, ge=256)
    anthropic_api_key: str = ""
    llm_max_output_tokens: int = 16_000
    llm_timeout_seconds: int = 180
    # Asked when the run's own model cannot answer. Empty means no fallback. A `claude-*`
    # model here sends source code to Anthropic, so it is never chosen by default.
    fallback_model: str = ""
    # Calls to one model before moving on, and the first pause between them (it doubles).
    llm_max_calls: int = Field(default=3, ge=1, le=10)
    llm_retry_delay_seconds: float = Field(default=1.0, ge=0)
    # How fix guides are found for the prompt: "off", by the scanner rule alone ("rule"), or
    # by rule and then by the run's own model, which picks the fitting one ("model").
    guide_retrieval: GuideMode = "model"
    # Patches written for one run before a person has to look: the first and its repairs. A
    # third one solved nothing on the corpus: the local model repeated its second answer.
    max_patch_attempts: int = Field(default=2, ge=1, le=5)
    use_llm: bool = True
    # When true the graph pauses before publishing and waits for a human decision.
    # Headless callers (test suite, evaluation harness) turn this off explicitly.
    require_human_approval: bool = True
    enable_github_publish: bool = False
    enable_external_scanners: bool = True

    max_file_bytes: int = 1_000_000
    max_diff_lines: int = 800
    command_timeout_seconds: int = 120
    # Runs beyond this limit wait in `queued`; resumed reviews take a slot too.
    max_concurrent_runs: int = Field(default=2, ge=1)
    # How long a cancel waits for the run's subprocesses and containers to be cleaned up.
    cancel_grace_seconds: float = Field(default=15.0, gt=0)
    validation_image: str = Field(
        default="orod-validation:local", pattern=r"^[a-zA-Z0-9][a-zA-Z0-9._/@:-]*$"
    )
    event_poll_interval_seconds: float = 0.2

    def ensure_directories(self) -> None:
        for path in (
            self.database_path.parent,
            self.checkpoint_path.parent,
            self.chroma_path,
            self.workspace_root,
        ):
            path.expanduser().resolve().mkdir(parents=True, exist_ok=True)
