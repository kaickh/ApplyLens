"""Model tier configuration loaded from models.toml."""

from __future__ import annotations

import os
import tomllib
from enum import StrEnum
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.ai.schemas import ModelParams

ProviderName = Literal["openai", "anthropic", "gemini", "mock"]


class ModelTier(StrEnum):
    """Named model capability tiers for task routing."""

    WEAK = "weak"
    POWERFUL = "powerful"
    THINKING = "thinking"


class TierSpec(BaseModel):
    """Provider and model binding for a single tier."""

    model_config = ConfigDict(extra="forbid")

    provider: ProviderName
    model: str
    params: ModelParams = Field(default_factory=ModelParams)


class TierConfig(BaseModel):
    """Full tier configuration mapping tiers to provider specs."""

    model_config = ConfigDict(extra="forbid")

    tiers: dict[ModelTier, TierSpec]

    @model_validator(mode="after")
    def require_all_tiers(self) -> TierConfig:
        """Ensure every defined tier has a configuration entry."""
        required = {ModelTier.WEAK, ModelTier.POWERFUL, ModelTier.THINKING}
        missing = required - set(self.tiers.keys())
        if missing:
            msg = f"Missing tier configuration for: {', '.join(sorted(t.value for t in missing))}"
            raise ValueError(msg)
        return self


def _default_config_path() -> Path:
    """Return the default models.toml path at the repository root."""
    return Path(__file__).resolve().parent.parent.parent / "models.toml"


def _apply_env_overrides(tiers: dict[ModelTier, TierSpec]) -> dict[ModelTier, TierSpec]:
    """Apply APPLYLENS_TIER_* environment variable overrides."""
    updated: dict[ModelTier, TierSpec] = {}
    for tier, spec in tiers.items():
        tier_key = tier.value.upper()
        provider_override = os.environ.get(f"APPLYLENS_TIER_{tier_key}_PROVIDER")
        model_override = os.environ.get(f"APPLYLENS_TIER_{tier_key}_MODEL")
        updated[tier] = TierSpec.model_validate(
            {
                "provider": provider_override or spec.provider,
                "model": model_override or spec.model,
                "params": spec.params.model_dump(),
            }
        )
    return updated


def _parse_tier_config(data: dict[str, object]) -> TierConfig:
    """Parse raw TOML data into a validated TierConfig."""
    raw_tiers = data.get("tiers", {})
    if not isinstance(raw_tiers, dict):
        raise ValueError("models.toml must contain a [tiers] table")

    tiers: dict[ModelTier, TierSpec] = {}
    for tier_name, tier_data in raw_tiers.items():
        if not isinstance(tier_data, dict):
            raise ValueError(f"Invalid tier entry for {tier_name}")
        tier = ModelTier(tier_name)
        params_data = tier_data.get("params", {})
        if isinstance(params_data, dict):
            params = ModelParams.model_validate(params_data)
        else:
            params = ModelParams()
        tiers[tier] = TierSpec.model_validate(
            {
                "provider": tier_data["provider"],
                "model": str(tier_data["model"]),
                "params": params.model_dump(),
            }
        )
    return TierConfig(tiers=tiers)


def load_tier_config(path: Path | str | None = None) -> TierConfig:
    """Load tier configuration from models.toml with optional env overrides."""
    config_path = Path(path) if path is not None else _default_config_path()
    with config_path.open("rb") as handle:
        data = tomllib.load(handle)
    config = _parse_tier_config(data)
    config.tiers = _apply_env_overrides(config.tiers)
    return config


def mock_tier_config() -> TierConfig:
    """Return a tier config that routes all tiers to the mock provider."""
    mock_spec = TierSpec(provider="mock", model="mock")
    return TierConfig(
        tiers={
            ModelTier.WEAK: mock_spec,
            ModelTier.POWERFUL: mock_spec,
            ModelTier.THINKING: mock_spec,
        }
    )
