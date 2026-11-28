"""Réparations de Package Keeper.

Les réparations Git (dépôt non vide, dépôt public) ne se « réparent » pas ici :
elles se règlent dans les options. Seule celle du Hub SDR a un flow.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.repairs import ConfirmRepairFlow, RepairsFlow
from homeassistant.core import HomeAssistant

from . import hub_sdr


async def async_create_fix_flow(
    hass: HomeAssistant, issue_id: str, data: dict[str, Any] | None
) -> RepairsFlow:
    flow = await hub_sdr.async_create_fix_flow(hass, issue_id, data)
    if flow is not None:
        return flow
    return ConfirmRepairFlow()
