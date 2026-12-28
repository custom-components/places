"""Pytest fixtures and mock classes for testing Home Assistant integrations."""

import asyncio
from collections.abc import Callable, Iterator, MutableMapping, Sequence
from contextlib import AbstractContextManager, contextmanager, suppress
import json
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, Mock

from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
import homeassistant.helpers.entity_registry as er
import pytest

from custom_components.places import update_sensor
from custom_components.places.const import (
    ATTR_NATIVE_VALUE,
    ATTR_POSTAL_CODE,
    CONF_DEVICETRACKER_ID,
    CONF_DISPLAY_OPTIONS,
    CONF_EXTENDED_ATTR,
    CONF_NAME,
    CONF_SHOW_TIME,
    CONF_USE_GPS,
    DOMAIN,
)
from custom_components.places.coordinator import PlacesUpdateCoordinator
from custom_components.places.persistence import PlacesStorage
from custom_components.places.sensor import Places
from custom_components.places.update_sensor import PlacesUpdater
from tests.common import MockConfigEntry

type Attrs = MutableMapping[str, object]
type StubMock = AsyncMock | MagicMock
type MethodSpec = tuple[str, dict[str, object]]
type StubMapping = dict[str, StubMock]
type CoordinatorFactory = Callable[[str], tuple[MockConfigEntry, PlacesUpdateCoordinator]]


class FreshPlacesStorage(PlacesStorage):
    """PlacesStorage that reads every snapshot through a new Home Assistant Store.

    Below Home Assistant 2026.11 the test plugin's storage mock keeps loaded data on
    the Store instance, so a reused instance returns the first snapshot it read.
    """

    async def async_load(self) -> MutableMapping[str, Any]:
        """Load the snapshot as it is currently saved.

        Returns:
            MutableMapping[str, Any]: Saved attribute mapping, or an empty mapping.
        """
        return await PlacesStorage(self._hass, self._entry_id, self._name).async_load()


@pytest.fixture
def force_update_entry(hass: HomeAssistant, enable_custom_integrations: None) -> MockConfigEntry:
    """Prepare a Places entry with its Force update button and postal code sensor enabled.

    Args:
        hass (HomeAssistant): Home Assistant runtime with real Places entities.
        enable_custom_integrations (None): Allow Home Assistant to load Places.

    Returns:
        MockConfigEntry: The registered Places entry before setup.
    """
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Probe",
        data={
            CONF_NAME: "Probe",
            CONF_DEVICETRACKER_ID: "device_tracker.probe",
            CONF_DISPLAY_OPTIONS: "city",
            CONF_EXTENDED_ATTR: False,
            CONF_SHOW_TIME: False,
            CONF_USE_GPS: True,
        },
    )
    entry.add_to_hass(hass)
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "button", DOMAIN, f"{entry.entry_id}_force_update", suggested_object_id="probe_force_update"
    )
    registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{entry.entry_id}_{ATTR_POSTAL_CODE}",
        suggested_object_id="probe_postal_code",
    )
    hass.states.async_set("zone.home", "0", {"latitude": 51.4, "longitude": -0.1})
    hass.states.async_set(
        "device_tracker.probe", "not_home", {"latitude": 51.5, "longitude": -0.1, "gps_accuracy": 5}
    )
    return entry


def mock_method(default_func: Callable[..., object]) -> Mock:
    """Return a Mock that calls default_func when not overridden by side_effect/return_value.

    This preserves previous tests' ability to set `.side_effect` or `.return_value` while
    defaulting to calling `default_func` when neither is provided.

    Args:
        default_func (Callable[..., object]):
            Fallback callable used by the mock.

    Returns:
        Mock:
            Mock callable that delegates to the fallback implementation.
    """
    m = Mock()
    # Use a unique sentinel so tests can explicitly set `m.return_value = None`
    # while leaving the sentinel meaning "no explicit return set". Mock() by
    # default provides a Mock as return_value, so initialize to the sentinel to
    # allow our side_effect to call `default_func` unless a test provided an
    # explicit return value (including `None`).
    no_return = object()
    m.return_value = no_return

    # Use a side_effect that prefers a user-set non-None return_value, but
    # otherwise falls back to calling the provided default function. If a test
    # sets .side_effect on the mock after creation, that will override this.
    def _side_effect(*args: object, **kwargs: object) -> object:
        """Dispatch to an explicit mock return value or the default implementation.

        Args:
            args (object):
                Positional arguments passed to the mock.
            kwargs (object):
                Keyword arguments passed to the mock.

        Returns:
            object:
                The mock's configured return value, or ``default_func`` evaluated
                with the same arguments.
        """
        # If the test explicitly set a return_value (including None), return it.
        # If return_value is still the sentinel, call the provided default func.
        ret = getattr(m, "return_value", no_return)
        if ret is not no_return:
            return ret
        return default_func(*args, **kwargs)

    m.side_effect = _side_effect
    return m


class MockSensor:
    """Lightweight mock sensor entity with attribute helpers used by tests."""

    def __init__(
        self,
        attrs: Attrs | None = None,
        display_options_list: Sequence[str] | None = None,
        blank_attrs: set[str] | None = None,
        in_zone: bool = False,
    ) -> None:
        """Create a MockSensor with optional attrs, display options, blank attrs, and zone flag.

        Args:
            attrs (Attrs | None):
                Places attribute mapping used by the test.
            display_options_list (Sequence[str] | None):
                Display-option tokens available to the parser.
            blank_attrs (set[str] | None):
                Attribute names treated as blank.
            in_zone (bool):
                Whether the tracker is inside the selected zone.
        """
        self.attrs = attrs or {}
        self.display_options_list: Sequence[str] = display_options_list or []
        self.blank_attrs = blank_attrs or set()
        self._in_zone = in_zone
        self.native_value = None
        self.entity_id = "sensor.test"
        self.warn_if_device_tracker_prob = False
        self.is_shutting_down = False

        # get_attr: MagicMock with fallback to real attribute lookup
        def _get_attr_fallback(key: str) -> object:
            """Return the stored test attribute for a key.

            Args:
                key (str):
                    Attribute name requested by production code.

            Returns:
                object:
                    Stored attribute value, or ``None`` when it has not been set.
            """
            return self.attrs.get(key)

        self.get_attr = MagicMock(side_effect=_get_attr_fallback)

        # Custom is_attr_blank: MagicMock with default side_effect
        def _is_attr_blank_default(attr: str) -> bool:
            """Apply the mock sensor's blank-value rules for an attribute.

            Args:
                attr (str):
                    Attribute name to inspect.

            Returns:
                bool:
                    ``True`` when the attribute is explicitly blanked, missing,
                    ``None``, or an empty string.
            """
            if hasattr(self, "blank_attrs") and attr in self.blank_attrs:
                return True
            val = self.attrs.get(attr)
            if isinstance(val, MagicMock):
                return False
            return val is None or val == ""

        self.is_attr_blank = MagicMock(side_effect=_is_attr_blank_default)

        # Custom get_attr_safe_str: mock_method
        def _get_attr_safe_str_default(attr: str, default: object = None) -> str:
            """Coerce a stored mock attribute to the string form used by the sensor.

            Args:
                attr (str):
                    Attribute name to read.
                default (object):
                    Value to use when the attribute is missing or ``None``.

            Returns:
                str:
                    String representation of the stored value or default, with
                    MagicMock placeholders treated as blank values.
            """
            val = self.attrs.get(attr, default)
            # If val is a MagicMock, return default or empty string
            if isinstance(val, MagicMock):
                # If default is a MagicMock, return empty string
                if isinstance(default, MagicMock):
                    return ""
                return str(default) if default is not None else ""
            # If val is None, return default or empty string
            if val is None:
                if isinstance(default, MagicMock):
                    return ""
                return str(default) if default is not None else ""
            return str(val)

        self.get_attr_safe_str = mock_method(_get_attr_safe_str_default)

        # Custom get_attr_safe_float: mock_method
        def _get_attr_safe_float_default(attr: str, default: object = None) -> float:
            """Coerce a stored mock attribute to a float like the real helper.

            Args:
                attr (str):
                    Attribute name to read.
                default (object):
                    Value used only when the attribute is absent.

            Returns:
                float:
                    Converted stored value, or ``0.0`` for invalid stored
                    input.
            """
            val = self.attrs.get(attr, default)
            if isinstance(val, MagicMock):
                val = default
            if isinstance(val, MagicMock):
                return 0.0
            try:
                return float(val)
            except TypeError, ValueError:
                return 0.0

        self.get_attr_safe_float = mock_method(_get_attr_safe_float_default)

        # Custom get_attr_safe_dict: mock_method
        def _get_attr_safe_dict_default(
            attr: str, default: MutableMapping[str, object] | None = None
        ) -> MutableMapping[str, object]:
            """Return a stored mapping attribute with production-like fallback behavior.

            Args:
                attr (str):
                    Attribute name to read.
                default (MutableMapping[str, object] | None):
                    Fallback mapping when the attribute is missing.

            Returns:
                MutableMapping[str, object]:
                    Stored mutable mapping, a mutable mapping fallback, or an
                    empty dict.
            """
            val = self.attrs.get(attr, default)
            if isinstance(val, MagicMock):
                return {}
            return val if isinstance(val, MutableMapping) else {}

        self.get_attr_safe_dict = mock_method(_get_attr_safe_dict_default)

        # Custom get_attr_safe_list: mock_method
        def _get_attr_safe_list_default(attr: str, default: object | None = None) -> list[object]:
            """Return a stored list attribute with display-options handling.

            Args:
                attr (str):
                    Attribute name to read.
                default (object | None):
                    Fallback value when the attribute is missing.

            Returns:
                list[object]:
                    The configured display options, a stored list, a list
                    fallback, or an empty list.
            """
            if attr == "display_options_list":
                return list[object](self.display_options_list)
            val = self.attrs.get(attr, default)
            if isinstance(val, MagicMock):
                return []
            return val if isinstance(val, list) else []

        self.get_attr_safe_list = mock_method(_get_attr_safe_list_default)
        # Custom set_attr: updates attrs and records calls
        self._set_attr_mock = MagicMock()

        def set_attr(key: str, value: object) -> None:
            """Store an attribute value and record the call for assertions.

            Args:
                key (str):
                    Attribute name to set.
                value (object):
                    Value to store on the mock sensor.
            """
            self.attrs[key] = value
            self._set_attr_mock(key, value)

        self.set_attr = MagicMock(side_effect=set_attr)
        self.set_attr.call_args_list = self._set_attr_mock.call_args_list
        self.set_attr.assert_any_call = self._set_attr_mock.assert_any_call
        self.set_attr.assert_not_called = self._set_attr_mock.assert_not_called
        # Custom clear_attr: removes key from attrs and records calls
        self._clear_attr_mock = MagicMock()

        def clear_attr(key: str) -> None:
            """Remove an attribute value and record the call for assertions.

            Args:
                key (str):
                    Attribute name to remove from the mock sensor.
            """
            self.attrs.pop(key, None)
            self._clear_attr_mock(key)

        self.clear_attr = MagicMock(side_effect=clear_attr)
        self.clear_attr.call_args_list = self._clear_attr_mock.call_args_list
        self.clear_attr.assert_called_once_with = self._clear_attr_mock.assert_called_once_with
        self.clear_attr.assert_called = self._clear_attr_mock.assert_called
        # Custom set_native_value: sets native_value and records calls
        self._set_native_value_mock = MagicMock()

        def set_native_value(value: object) -> None:
            """Store the mock sensor's native value and record the call.

            Args:
                value (object):
                    Native value to expose from the mock sensor.
            """
            self.native_value = value
            self._set_native_value_mock(value)

        self.set_native_value = MagicMock(side_effect=set_native_value)
        self.set_native_value.call_args_list = self._set_native_value_mock.call_args_list
        self.set_native_value.assert_any_call = self._set_native_value_mock.assert_any_call
        self.async_cleanup_attributes = AsyncMock()
        self.restore_previous_attr = AsyncMock(side_effect=self._restore_previous_attr)
        self.async_persist_attributes = AsyncMock()
        self.publish_update = MagicMock()
        self.get_internal_attr = lambda: self.attrs

    def _set_attr(self, key: str, value: object) -> None:
        """Set an attribute directly without recording a MagicMock call.

        Args:
            key (str):
                Attribute name to set.
            value (object):
                Value to store on the mock sensor.
        """
        self.attrs[key] = value

    def _set_native_value(self, value: object) -> None:
        """Set the native value directly without recording a MagicMock call.

        Args:
            value (object):
                Native value to store on the mock sensor.
        """
        self.native_value = value

    def _clear_attr(self, key: str | None = None) -> None:
        """Remove the specified key from attrs if present.

        Args:
            key (str | None):
                Configuration or attribute key being accessed.
        """
        if key is not None and key in self.attrs:
            self.attrs.pop(key)

    async def _restore_previous_attr(self, previous_attr: MutableMapping[str, object]) -> None:
        """Restore previous attributes on this mock sensor with full replacement.

        Args:
            previous_attr (MutableMapping[str, object]):
                Attribute snapshot to restore as the complete replacement.
        """
        self.attrs = previous_attr
        native_value = self.attrs.get(ATTR_NATIVE_VALUE)
        self.native_value = str(native_value) if native_value is not None else None

    async def in_zone(self) -> bool:
        """Return True if the sensor is in the configured zone, else False.

        Returns:
            bool:
                Zone-membership result returned by the stub.
        """
        return self._in_zone


@pytest.fixture(name="mock_hass")
def mock_hass(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Provide a mock Home Assistant instance configured with common attributes.

    The mocked runtime cannot load translations, so suffix lookups get the English text.

    Args:
        monkeypatch (pytest.MonkeyPatch): Replacement for the translation lookup.

    Returns:
        MagicMock:
            Home Assistant instance configured for integration tests.
    """
    english = json.loads(
        (Path(update_sensor.__file__).parent / "translations/en.json").read_text(encoding="utf-8")
    )
    monkeypatch.setattr(
        update_sensor,
        "async_get_translations",
        AsyncMock(
            return_value={
                f"component.{DOMAIN}.common.{key}": text for key, text in english["common"].items()
            }
        ),
    )
    hass_instance = MagicMock()
    # Config entries
    hass_instance.config_entries = MagicMock()
    hass_instance.config_entries.async_forward_entry_setups = AsyncMock(return_value=True)
    # In Home Assistant this method is synchronous, so use MagicMock (AsyncMock caused un-awaited coroutine warnings in tests)
    hass_instance.config_entries.async_update_entry = MagicMock()
    hass_instance.config_entries.async_reload = AsyncMock()
    hass_instance.config_entries.async_unload_platforms = AsyncMock(return_value=True)
    # Options mocks
    hass_instance.config_entries.options = MagicMock()
    hass_instance.config_entries.options.async_init = AsyncMock(
        return_value={
            "type": FlowResultType.FORM,
            "flow_id": "abc",
            "data_schema": MagicMock(),
        }
    )
    hass_instance.config_entries.options.async_configure = AsyncMock(
        return_value={"type": FlowResultType.CREATE_ENTRY}
    )
    # Services
    hass_instance.services = MagicMock()
    # Other commonly used attributes
    hass_instance.config = MagicMock()
    hass_instance.bus = MagicMock()
    hass_instance.states = MagicMock()
    hass_instance.data = {}
    hass_instance.async_create_task = MagicMock(side_effect=asyncio.create_task)
    hass_instance.async_add_executor_job = AsyncMock()
    # Prevent entity registry lookups from expecting a full HA runtime in unit tests.
    # Tests should use the `patch_entity_registry` fixture or monkeypatch to scope
    # any replacement methods to individual tests; do not assign it here
    # to avoid leaking state across tests.
    return hass_instance


@pytest.fixture
def mock_config_entry() -> MockConfigEntry:
    """Provide a default Places config entry for unit tests.

    Returns:
        MockConfigEntry:
            Places configuration entry installed for the test.
    """
    return MockConfigEntry(
        domain="places",
        data={CONF_NAME: "Test Place", CONF_DEVICETRACKER_ID: "person.test"},
    )


@pytest.fixture
def places_instance(
    mock_hass: MagicMock,
    patch_entity_registry: object,
    mock_config_entry: MockConfigEntry,
) -> Places:
    """Provide a real Places sensor instance with minimal configuration.

    Args:
        mock_hass (MagicMock):
            Mocked Home Assistant runtime.
        patch_entity_registry (object):
            Isolated entity-registry fixture.
        mock_config_entry (MockConfigEntry):
            Places configuration entry used by the test.

    Returns:
        Places:
            Initialized Places API object for the test entry.
    """
    _ = patch_entity_registry
    persistence = MagicMock()
    persistence.async_save = AsyncMock()
    persistence.async_remove = AsyncMock()
    coordinator = PlacesUpdateCoordinator(
        mock_hass,
        mock_config_entry,
        {},
        persistence,
    )
    mock_config_entry.runtime_data = coordinator
    return Places(coordinator)


@pytest.fixture
def coordinator_factory(mock_hass: MagicMock) -> CoordinatorFactory:
    """Create a config entry and real coordinator for entity-boundary tests.

    Args:
        mock_hass (MagicMock):
            Mocked Home Assistant runtime.

    Returns:
        CoordinatorFactory:
            Factory that creates coordinators with controlled dependencies.
    """

    def create(name: str = "OldName") -> tuple[MockConfigEntry, PlacesUpdateCoordinator]:
        """Create one coordinator with isolated persistence.

        Args:
            name (str):
                Configured Places entity name.

        Returns:
            tuple[MockConfigEntry, PlacesUpdateCoordinator]:
                The config entry and its initialized coordinator.
        """
        entry = MockConfigEntry(
            domain="places",
            data={CONF_NAME: name, CONF_DEVICETRACKER_ID: "device_tracker.test"},
        )
        persistence = MagicMock()
        persistence.async_save = AsyncMock()
        coordinator = PlacesUpdateCoordinator(mock_hass, entry, {}, persistence)
        entry.runtime_data = coordinator
        return entry, coordinator

    return create


class _DummyRegistry(er.EntityRegistry):
    """Minimal entity registry test double."""

    def __init__(self) -> None:
        """Avoid requiring a full Home Assistant instance for registry tests."""

    def async_get(self, entity_id_or_uuid: str) -> None:
        """Return no registry entry for isolated unit tests.

        Args:
            entity_id_or_uuid (str):
                Entity ID or registry UUID to resolve.
        """

    def async_get_entity_id(self, domain: str, platform: str, unique_id: str) -> None:
        """Return no entity ID for tests that only need registry lookup isolation.

        Args:
            domain (str):
                Entity domain used for the registry lookup.
            platform (str):
                Integration platform used for the registry lookup.
            unique_id (str):
                Unique ID used for the entity-registry lookup.
        """
        return


def _async_get_entity_registry(hass: HomeAssistant) -> er.EntityRegistry:
    """Return a minimal, typed dummy EntityRegistry for tests.

    Args:
        hass (HomeAssistant):
            Mocked Home Assistant runtime.

    Returns:
        er.EntityRegistry:
            Entity registry backing the current test.
    """
    return _DummyRegistry()


def mock_sensor(
    attrs: Attrs | None = None,
    display_options_list: Sequence[str] | None = None,
    blank_attrs: set[str] | None = None,
    in_zone: bool = False,
) -> MockSensor:
    """Factory function that returns a configured MockSensor.

    Args:
        attrs (Attrs | None):
            Places attribute mapping used by the test.
        display_options_list (Sequence[str] | None):
            Display-option tokens available to the parser.
        blank_attrs (set[str] | None):
            Attribute names treated as blank.
        in_zone (bool):
            Whether the tracker is inside the selected zone.

    Returns:
        MockSensor:
            Configured sensor double with the supplied attributes.

    Usage in tests:
        sensor = mock_sensor()
        sensor = mock_sensor(attrs={...}, in_zone=True)
    """
    return MockSensor(
        attrs=attrs,
        display_options_list=display_options_list,
        blank_attrs=blank_attrs,
        in_zone=in_zone,
    )


def assert_awaited_count(mock_obj: AsyncMock, expected: int) -> None:
    """Assert that an AsyncMock was awaited the expected number of times.

    This helper centralizes a readable assertion for await counts and produces a
    clearer failure message than direct integer comparisons in tests.

    Args:
        mock_obj (AsyncMock):
            Mock whose awaited calls are asserted.
        expected (int):
            Expected result for this parametrized case.
    """
    actual = getattr(mock_obj, "await_count", None)
    assert actual == expected, f"Expected await_count == {expected}, got {actual} for {mock_obj}"


@pytest.fixture
def sensor() -> MockSensor:
    """Provide a fresh MockSensor instance for tests via fixture.

    Returns:
        MockSensor:
            Sensor double configured for the parser test.
    """
    return mock_sensor()


@pytest.fixture
def updater(mock_hass: MagicMock) -> PlacesUpdater:
    """Provide a PlacesUpdater instance using the shared `mock_hass` and a fresh mock_sensor.

    Returns a PlacesUpdater constructed with a fresh mock_sensor.

    Args:
        mock_hass (MagicMock):
            Mocked Home Assistant runtime.

    Returns:
        PlacesUpdater:
            Updater configured with the default test dependencies.
    """
    sensor = mock_sensor()
    return PlacesUpdater(mock_hass, MockConfigEntry(domain="places", data={}), sensor)


@pytest.fixture
def prepared_updater(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Provide a MagicMock updater and patch PlacesUpdater to return it while recording init calls.

    The fixture returns the MagicMock instance. The fixture attaches an `_init_calls` list
    to the mock where each instantiation call's (args, kwargs) is appended. Tests can
    assert on `_init_calls` to verify instantiation parameters.

    Args:
        monkeypatch (pytest.MonkeyPatch):
            Pytest fixture for replacing dependencies.

    Returns:
        MagicMock:
            Updater initialized with persisted and tracker state.
    """
    mock_updater = MagicMock()
    init_calls: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def _creator(*args: object, **kwargs: object) -> MagicMock:
        """Record constructor arguments and return the prepared updater mock.

        Args:
            args (object):
                Positional constructor arguments passed by production code.
            kwargs (object):
                Keyword constructor arguments passed by production code.

        Returns:
            MagicMock:
                The shared updater mock used by the test.
        """
        init_calls.append((args, kwargs))
        return mock_updater

    # Patch the PlacesUpdater constructor used in tests
    monkeypatch.setattr("custom_components.places.sensor.PlacesUpdater", _creator)
    # Attach the calls list for test assertions
    mock_updater._init_calls = init_calls
    return mock_updater


@pytest.fixture
def patch_entity_registry() -> Iterator[Callable[[HomeAssistant], er.EntityRegistry]]:
    """Patch er.async_get to return a minimal dummy EntityRegistry for the duration of a test.

    This fixture temporarily replaces the entity registry getter so tests that rely on a
    patched registry can run without requiring a full Home Assistant runtime.

    Yields:
        Callable[[HomeAssistant], er.EntityRegistry]:
            Patched entity-registry getter that returns the isolated registry.
    """
    original = er.async_get
    er.async_get = _async_get_entity_registry
    try:
        yield _async_get_entity_registry
    finally:
        er.async_get = original


def stub_in_zone(obj: object, return_value: bool) -> AbstractContextManager[StubMock]:
    """Return a context manager that temporarily stubs an object's async `in_zone` method.

    Args:
        obj (object):
            Object whose method is temporarily replaced.
        return_value (bool):
            Result returned by the stubbed method.

    Returns:
        AbstractContextManager[StubMock]:
            Context manager that yields the replacement zone-membership mock.

    Usage:
        with stub_in_zone(sensor, False):
            await sensor.process_display_options()
    """
    # Use the generic stub_method helper to provide a context manager that
    # temporarily replaces `in_zone` with an AsyncMock and restores the
    # original attribute on exit.
    return stub_method(obj, "in_zone", return_value=return_value)


def stub_method(
    obj: object,
    method_name: str,
    *,
    return_value: object = None,
    side_effect: object = None,
    async_method: bool = True,
    restore_original: bool = True,
) -> AbstractContextManager[StubMock]:
    """Return a context manager that temporarily stubs an object's method.

    Args:
        obj (object):
            target object
        method_name (str):
            attribute name to patch
        return_value (object):
            value to return from the stub
        side_effect (object):
            callable to use as side_effect
        async_method (bool):
            whether to patch with AsyncMock (True) or MagicMock (False)
        restore_original (bool):
            Whether the original method is restored on exit.

    Returns:
        AbstractContextManager[StubMock]:
            Context manager that yields the configured method double.

    Usage:
        with stub_method(parser, "parse_type", return_value=None):
            await parser.parse_osm_dict()
    """
    # Create the appropriate mock object and assign it to the target attribute.
    if async_method:
        mocker = AsyncMock(return_value=return_value)
        if side_effect is not None:
            mocker.side_effect = side_effect
    else:
        mocker = MagicMock(return_value=return_value)
        if side_effect is not None:
            mocker.side_effect = side_effect

    # Use a simple context manager that attaches the mock to the object. By
    # default it preserves previous behavior and leaves the mock assigned so
    # tests may assert against the attribute after the with-block. If
    # `restore_original=True` is passed, the original attribute (if any) is
    # restored when the context exits to avoid leaking state across tests.
    @contextmanager
    def _cm() -> Iterator[StubMock]:
        """Temporarily replace a method on an object with a mock.

        Yields:
            StubMock:
                The mock assigned to the target object.
        """
        # Save original state
        sentinel = object()
        original = getattr(obj, method_name, sentinel)
        setattr(obj, method_name, mocker)
        try:
            yield mocker
        finally:
            if restore_original:
                # Restore original attribute or remove if it didn't exist
                if original is sentinel:
                    # Best-effort deletion; ignore if something else changed it
                    with suppress(Exception):
                        delattr(obj, method_name)
                else:
                    # Best-effort restore; ignore failures to avoid masking test errors
                    with suppress(Exception):
                        setattr(obj, method_name, original)

    return _cm()


@pytest.fixture
def stubbed_updater() -> Callable[
    [object, Sequence[MethodSpec]], AbstractContextManager[StubMapping]
]:
    """Provide a helper that returns a context manager for stubbing multiple updater methods.

    Returns:
        Callable[[object, Sequence[MethodSpec]], AbstractContextManager[StubMapping]]:
            Callable factory that creates context managers for updater method stubs.

    Usage:
        with stubbed_updater(updater, [
            ("get_current_time", {"return_value": dt}),
            ("update_previous_state", {}),
        ]):
            assert await updater.get_current_time() == dt

    Each tuple is (method_name, kwargs) where kwargs match stub_method's signature.
    """

    def _create(
        updater: object, methods: Sequence[MethodSpec]
    ) -> AbstractContextManager[StubMapping]:
        """Build a context manager that stubs several updater methods.

        Args:
            updater (object):
                Object whose methods should be patched.
            methods (Sequence[MethodSpec]):
                Method names and stub configuration passed to
                ``stub_method``.

        Returns:
            AbstractContextManager[StubMapping]:
                Context manager yielding method names mapped to their mocks.
        """
        # Create context managers for each requested stub. Helpers now default to
        # restoring originals, so do not opt-out here; tests should capture the
        # returned mocks from the context.
        cms = [stub_method(updater, method_name, **kwargs) for method_name, kwargs in methods]

        @contextmanager
        def _cm() -> Iterator[StubMapping]:
            """Enter all updater method stubs and restore them on exit.

            Yields:
                StubMapping:
                    Mapping from updater method name to its mock.
            """
            # Enter all context managers and yield a mapping of method_name->mock
            entered = [cm.__enter__() for cm in cms]
            mapping = {method_name: entered[i] for i, (method_name, _) in enumerate(methods)}
            try:
                yield mapping
            finally:
                # Ensure each context manager is exited to restore originals
                for cm in cms:
                    with suppress(Exception):
                        cm.__exit__(None, None, None)

        return _cm()

    return _create


def stubbed_parser(
    parser: object, methods: Sequence[MethodSpec]
) -> AbstractContextManager[StubMapping]:
    """Return a context manager for stubbing multiple parser methods.

    Args:
        parser (object):
            Parser whose methods are replaced by stubs.
        methods (Sequence[MethodSpec]):
            Method names replaced on the parser or sensor double.

    Returns:
        AbstractContextManager[StubMapping]:
            Context manager that yields parser method names mapped to their mocks.

    Usage:
        with stubbed_parser(parser, [("parse_type", {}), ("set_attribution", {})]):
            await parser.parse_osm_dict()
    """
    cms = [stub_method(parser, method_name, **kwargs) for method_name, kwargs in methods]

    @contextmanager
    def _cm() -> Iterator[StubMapping]:
        """Enter all parser method stubs and restore them on exit.

        Yields:
            StubMapping:
                Mapping from parser method name to its mock.
        """
        entered = [cm.__enter__() for cm in cms]
        mapping = {method_name: entered[i] for i, (method_name, _) in enumerate(methods)}
        try:
            yield mapping
        finally:
            for cm in cms:
                with suppress(Exception):
                    cm.__exit__(None, None, None)

    return _cm()


def stubbed_sensor(
    sensor_obj: object, methods: Sequence[MethodSpec]
) -> AbstractContextManager[StubMapping]:
    """Return a context manager for stubbing multiple sensor methods.

    Args:
        sensor_obj (object):
            Places sensor whose methods are replaced by stubs.
        methods (Sequence[MethodSpec]):
            Method names replaced on the parser or sensor double.

    Returns:
        AbstractContextManager[StubMapping]:
            Context manager that yields sensor method names mapped to their mocks.

    Usage:
        with stubbed_sensor(sensor, [("process_display_options", {})]):
            await Places.process_display_options(sensor)
    """
    cms = [stub_method(sensor_obj, method_name, **kwargs) for method_name, kwargs in methods]

    @contextmanager
    def _cm() -> Iterator[StubMapping]:
        """Enter all sensor method stubs and restore them on exit.

        Yields:
            StubMapping:
                Mapping from sensor method name to its mock.
        """
        entered = [cm.__enter__() for cm in cms]
        mapping = {method_name: entered[i] for i, (method_name, _) in enumerate(methods)}
        try:
            yield mapping
        finally:
            for cm in cms:
                with suppress(Exception):
                    cm.__exit__(None, None, None)

    return _cm()
