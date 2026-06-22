"""Tests for model tier configuration."""

from pathlib import Path

import pytest

from app.ai.tiers import ModelTier, load_tier_config, mock_tier_config


def test_load_tier_config_has_three_tiers() -> None:
    """models.toml should define all three tiers."""
    config = load_tier_config()
    assert set(config.tiers.keys()) == {ModelTier.WEAK, ModelTier.POWERFUL, ModelTier.THINKING}
    assert config.tiers[ModelTier.WEAK].model == "gpt-4o-mini"
    assert config.tiers[ModelTier.POWERFUL].model == "gpt-4o"
    assert config.tiers[ModelTier.THINKING].provider == "anthropic"


def test_env_override_changes_model(monkeypatch: pytest.MonkeyPatch) -> None:
    """APPLYLENS_TIER_* env vars should override models.toml."""
    monkeypatch.setenv("APPLYLENS_TIER_POWERFUL_MODEL", "gpt-4o-custom")
    config = load_tier_config()
    assert config.tiers[ModelTier.POWERFUL].model == "gpt-4o-custom"


def test_mock_tier_config_routes_to_mock() -> None:
    """Mock tier config should route all tiers to the mock provider."""
    config = mock_tier_config()
    for tier in ModelTier:
        assert config.tiers[tier].provider == "mock"
        assert config.tiers[tier].model == "mock"


def test_load_tier_config_custom_path(tmp_path: Path) -> None:
    """load_tier_config should accept a custom path."""
    config_file = tmp_path / "models.toml"
    config_file.write_text(
        """
[tiers.weak]
provider = "openai"
model = "custom-weak"

[tiers.powerful]
provider = "openai"
model = "custom-powerful"

[tiers.thinking]
provider = "anthropic"
model = "custom-thinking"
""",
        encoding="utf-8",
    )
    config = load_tier_config(config_file)
    assert config.tiers[ModelTier.WEAK].model == "custom-weak"
