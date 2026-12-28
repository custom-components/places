"""Schema helpers used by the Places config flow."""

from __future__ import annotations

from typing import Any

from homeassistant import data_entry_flow
from homeassistant.helpers import selector
import voluptuous as vol

from .const import (
    CONF_API_KEY,
    CONF_DATE_FORMAT,
    CONF_DEVICETRACKER_ID,
    CONF_DISPLAY_OPTIONS,
    CONF_EXTENDED_ATTR,
    CONF_HOME_ZONE,
    CONF_LANGUAGE,
    CONF_MAP_PROVIDER,
    CONF_MAP_ZOOM,
    CONF_NAME,
    CONF_SHOW_TIME,
    CONF_USE_GPS,
    DEFAULT_DISPLAY_OPTIONS,
    DEFAULT_EXTENDED_ATTR,
    DEFAULT_HOME_ZONE,
    DEFAULT_MAP_PROVIDER,
    DEFAULT_MAP_ZOOM,
    DEFAULT_SHOW_TIME,
    DEFAULT_USE_GPS,
    MONTH_FIRST_COUNTRIES,
    MONTH_FIRST_LANGUAGES,
)

MAP_PROVIDER_OPTIONS: list[str] = ["apple", "google", "osm"]
"""Available map provider values for the config flow selector."""

STATE_OPTIONS: list[str] = ["zone, place", "formatted_place", "zone_name, place"]
"""Display options supported by the Places integration."""

DATE_FORMAT_OPTIONS: list[str] = ["mm/dd", "dd/mm"]
"""Date-format dropdown values for the config flow selector."""

MAP_ZOOM_MIN: int = 1
"""Minimum map zoom level allowed by the number selector."""

MAP_ZOOM_MAX: int = 20
"""Maximum map zoom level allowed by the number selector."""


def select_schema(
    options: list[str] | list[selector.SelectOptionDict], *, custom_value: bool
) -> selector.SelectSelector:
    """Create a dropdown select selector for Places config flows.

    Args:
        options (list[str] | list[selector.SelectOptionDict]):
            Selector option values or option dictionaries.
        custom_value (bool):
            Whether users can enter values not listed in ``options``.

    Returns:
        selector.SelectSelector:
            A dropdown-style select selector configured for single selection.
    """
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=options,
            multiple=False,
            custom_value=custom_value,
            mode=selector.SelectSelectorMode.DROPDOWN,
        )
    )


def regional_date_format(country: str | None, language: str) -> str:
    """Choose the date format to preselect for a new Places entry.

    Args:
        country (str | None):
            Home Assistant country code, or ``None`` when it is not configured.
        language (str):
            Home Assistant server language, used when there is no country.

    Returns:
        str:
            One of ``DATE_FORMAT_OPTIONS``.
    """
    month_first = country in MONTH_FIRST_COUNTRIES if country else language in MONTH_FIRST_LANGUAGES
    return "mm/dd" if month_first else "dd/mm"


def date_format_marker(**kwargs: Any) -> vol.Optional:
    """Build the date format field key, shown only while ``show_time`` is on.

    Home Assistant omits a hidden field from the submitted data, without its default.

    Args:
        kwargs (Any):
            Marker arguments, such as ``default`` and ``description``.

    Returns:
        vol.Optional:
            Schema key for the date format field.
    """
    # Home Assistant added conditional fields in 2026.11. Older versions always show
    # the field. Once hacs.json requires 2026.11, delete this function and use
    # data_entry_flow.Optional(CONF_DATE_FORMAT, visible=...) in both forms.
    conditional_optional = getattr(data_entry_flow, "Optional", None)
    if conditional_optional is None:
        return vol.Optional(CONF_DATE_FORMAT, **kwargs)
    return conditional_optional(
        CONF_DATE_FORMAT, visible={"field": CONF_SHOW_TIME, "value": True}, **kwargs
    )


def user_schema(
    devicetracker_options: list[selector.SelectOptionDict],
    zone_options: list[selector.SelectOptionDict],
    date_format: str,
) -> vol.Schema:
    """Build the schema used by ``PlacesConfigFlow.async_step_user``.

    Args:
        devicetracker_options (list[selector.SelectOptionDict]):
            Selectable devicetracker entities.
        zone_options (list[selector.SelectOptionDict]):
            Selectable zone entities.
        date_format (str):
            Date format to preselect.

    Returns:
        vol.Schema:
            The user config flow schema with matching defaults and selectors.
    """
    return vol.Schema(
        {
            vol.Required(CONF_NAME): str,
            vol.Required(CONF_DEVICETRACKER_ID): select_schema(
                devicetracker_options, custom_value=False
            ),
            vol.Optional(CONF_API_KEY): str,
            vol.Optional(CONF_DISPLAY_OPTIONS, default=DEFAULT_DISPLAY_OPTIONS): select_schema(
                STATE_OPTIONS, custom_value=True
            ),
            vol.Optional(CONF_HOME_ZONE, default=DEFAULT_HOME_ZONE): select_schema(
                zone_options, custom_value=False
            ),
            vol.Optional(CONF_MAP_PROVIDER, default=DEFAULT_MAP_PROVIDER): select_schema(
                MAP_PROVIDER_OPTIONS, custom_value=False
            ),
            vol.Optional(CONF_MAP_ZOOM, default=int(DEFAULT_MAP_ZOOM)): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MAP_ZOOM_MIN,
                    max=MAP_ZOOM_MAX,
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
            vol.Optional(CONF_LANGUAGE): str,
            vol.Optional(CONF_USE_GPS, default=DEFAULT_USE_GPS): selector.BooleanSelector(
                selector.BooleanSelectorConfig()
            ),
            vol.Optional(
                CONF_EXTENDED_ATTR, default=DEFAULT_EXTENDED_ATTR
            ): selector.BooleanSelector(selector.BooleanSelectorConfig()),
            vol.Optional(CONF_SHOW_TIME, default=DEFAULT_SHOW_TIME): selector.BooleanSelector(
                selector.BooleanSelectorConfig()
            ),
            date_format_marker(default=date_format): select_schema(
                DATE_FORMAT_OPTIONS, custom_value=False
            ),
        }
    )
