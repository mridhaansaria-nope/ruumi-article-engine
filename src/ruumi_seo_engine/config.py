from dataclasses import dataclass


@dataclass
class EngineConfig:
    locales: tuple = ("en", "bm", "zh")
    body_format: str = "markdown"
    category_allowlist: tuple = ()
    max_retries: int = 2
    max_articles: int = 100
    max_cost_usd: float = 0.0
    humanizer_enabled: bool = False
    humanizer_authorized: bool = False
    anti_ai_style: bool = True
    strict_humanizer: bool = False
    auto_publish: bool = False

    def __post_init__(self):
        if self.auto_publish or (self.humanizer_enabled and not self.humanizer_authorized):
            raise PermissionError("Humanizer and publishing are disabled")
        if len(self.locales) != 3 or len(set(self.locales)) != 3 or not all(self.locales):
            raise ValueError("exactly three distinct locales required")
        if self.body_format not in {"markdown", "plain", "html"}:
            raise ValueError("invalid body format")
        if self.max_retries < 0 or self.max_articles < 0 or self.max_cost_usd < 0:
            raise ValueError("limits must be non-negative")
