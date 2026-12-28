"""Constants for places."""

from collections.abc import MutableMapping
from enum import Enum, auto

from homeassistant.const import (
    ATTR_ATTRIBUTION,
    ATTR_GPS_ACCURACY,
    CONF_API_KEY,
    CONF_ICON,
    CONF_NAME,
    CONF_UNIQUE_ID,
    CONF_ZONE,
    Platform,
)

DOMAIN = "places"
VERSION = "3.1.1"  # x-release-please-version
EVENT_TYPE = DOMAIN + "_state_update"
PERSON_DOMAIN = "person"
PLATFORMS: list[Platform] = [
    Platform.BUTTON,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TEXT,
]

# Defaults
DEFAULT_EXTENDED_ATTR = False
DEFAULT_HOME_ZONE = "zone.home"
DEFAULT_ICON = "mdi:map-search-outline"
DEFAULT_MAP_PROVIDER = "apple"
DEFAULT_MAP_ZOOM = 18
DEFAULT_DISPLAY_OPTIONS = "zone_name, place"
DEFAULT_SHOW_TIME = False
DEFAULT_DATE_FORMAT = "mm/dd"
# Countries, and the Home Assistant languages in MONTH_FIRST_LANGUAGES, that write the
# month before the day. This is a selection based on the Unicode CLDR month-day pattern of
# each country's main language. Year-first formats are included. Countries whose pattern is
# only a generic default, or whose co-official language differs, are left out.
MONTH_FIRST_COUNTRIES = frozenset(
    {
        "AF",
        "AS",
        "BT",
        "CA",
        "CN",
        "GU",
        "HU",
        "IR",
        "JP",
        "KP",
        "KR",
        "LT",
        "MH",
        "MN",
        "MP",
        "PA",
        "PH",
        "PR",
        "TW",
        "UM",
        "US",
        "VI",
        "ZA",
    }
)
MONTH_FIRST_LANGUAGES = frozenset(
    {"en", "eo", "eu", "fa", "hu", "ja", "ko", "lt", "zh-Hans", "zh-Hant"}
)
DEFAULT_USE_GPS = True

OSM_CACHE = "osm_cache"
OSM_THROTTLE = "osm_throttle"
OSM_CACHE_MAX_AGE_HOURS = 4
OSM_CACHE_MAX_SIZE = 500
OSM_THROTTLE_INTERVAL_SECONDS = 1.0

# Distance a reading must move from the accepted Place to count as movement.
MOVEMENT_THRESHOLD_M = 10
# Consecutive moving 0 GPS accuracy readings after which a source tracker is forgotten.
GPS_ACCURACY_FORGET_COUNT = 5

# Settings

TRACKING_DOMAINS: list[str] = [
    Platform.DEVICE_TRACKER,
    "person",
    Platform.SENSOR,
    CONF_ZONE,
    "variable",
]
TRACKING_DOMAINS_NEED_LATLONG: list[str] = [
    Platform.SENSOR,
    "variable",
]
HOME_LOCATION_DOMAINS: list[str] = [CONF_ZONE]

# Config
CONF_DEVICETRACKER_ID = "devicetracker_id"
CONF_EXTENDED_ATTR = "extended_attr"
CONF_HOME_ZONE = "home_zone"
CONF_LANGUAGE = "language"
CONF_MAP_PROVIDER = "map_provider"
CONF_MAP_ZOOM = "map_zoom"
CONF_NATIVE_VALUE = "native_value"
CONF_DISPLAY_OPTIONS = "options"
CONF_SHOW_TIME = "show_time"
CONF_DATE_FORMAT = "date_format"
CONF_USE_GPS = "use_gps_accuracy"

# Attributes
ATTR_ATTRIBUTES = "attributes"
ATTR_CITY = "city"
ATTR_CITY_CLEAN = "city_clean"
ATTR_COUNTRY = "country"
ATTR_COUNTRY_CODE = "country_code"
ATTR_COUNTY = "county"
ATTR_DEVICETRACKER_ID = "devicetracker_entityid"
ATTR_DEVICETRACKER_ZONE = "zone"
ATTR_DEVICETRACKER_ZONE_ID = "devicetracker_zone_id"
ATTR_DEVICETRACKER_ZONE_NAME = "zone_name"
ATTR_GPS_ACCURACY_SOURCES = "gps_accuracy_sources"
ATTR_GPS_ACCURACY_TRACKED_ENTITY = "gps_accuracy_tracked_entity"
ATTR_DIRECTION_OF_TRAVEL = "direction_of_travel"
ATTR_DISTANCE_FROM_HOME = "distance_from_home"
ATTR_DISPLAY_OPTIONS_LIST = "display_options_list"
ATTR_DISTANCE_TRAVELED = "distance_traveled"
ATTR_DRIVING = "driving"
ATTR_FORMATTED_ADDRESS = "formatted_address"
ATTR_FORMATTED_PLACE = "formatted_place"
ATTR_HOME_LATITUDE = "home_latitude"
ATTR_HOME_LOCATION = "home_location"
ATTR_HOME_LONGITUDE = "home_longitude"
ATTR_HOME_ZONE = "home_zone"
ATTR_INITIAL_UPDATE = "initial_update"
# Optional Home Assistant state attribute; older versions may not expose it.
ATTR_IN_ZONES = "in_zones"
ATTR_LAST_CHANGED = "last_changed"
ATTR_LAST_PLACE_NAME = "last_place_name"
ATTR_LAST_RESOLVED_ZONE = "last_resolved_zone"
ATTR_LAST_RESOLVED_ZONE_ID = "last_resolved_zone_id"
ATTR_LAST_UPDATED = "last_updated"
ATTR_LATITUDE = "latitude"
ATTR_LATITUDE_OLD = "previous_latitude"
ATTR_LOCATION_CURRENT = "current_location"
ATTR_LOCATION_PREVIOUS = "previous_location"
ATTR_LONGITUDE = "longitude"
ATTR_LONGITUDE_OLD = "previous_longitude"
ATTR_MAP_LINK = "map_link"
ATTR_NATIVE_VALUE = "native_value"
ATTR_NATIVE_VALUE_WITHOUT_SINCE = "native_value_without_since"
ATTR_DISPLAY_OPTIONS = "display_options"
ATTR_OSM_DETAILS_DICT = "osm_details_dict"
ATTR_OSM_DICT = "osm_dict"
ATTR_OSM_ID = "osm_id"
ATTR_OSM_TYPE = "osm_type"
ATTR_PICTURE = "entity_picture"
ATTR_PLACE_CATEGORY = "place_category"
ATTR_PLACE_NAME = "place_name"
ATTR_PLACE_NAME_NO_DUPE = "place_name_no_dupe"
ATTR_PLACE_NEIGHBOURHOOD = "neighborhood"
ATTR_PLACE_TYPE = "place_type"
ATTR_POSTAL_CODE = "postal_code"
ATTR_POSTAL_TOWN = "postal_town"
ATTR_PREVIOUS_STATE = "previous_state"
ATTR_REGION = "state"
ATTR_SHOW_DATE = "show_date"
ATTR_STATE_ABBR = "state_abbr"
ATTR_STREET = "street"
ATTR_ROUTE_NUMBER = "route_number"
ATTR_STREET_NUMBER = "street_number"
ATTR_WIKIDATA_DICT = "wikidata_dict"
ATTR_WIKIDATA_ID = "wikidata_id"


class UpdateStatus(Enum):
    """Status codes for update operations.

    SKIP: Do not proceed with update.
    PROCEED: Proceed with update.
    SKIP_SET_STATIONARY: Do not proceed, but set direction of travel to stationary.
    """

    SKIP = auto()
    PROCEED = auto()
    SKIP_SET_STATIONARY = auto()


# Attribute Lists
CONFIG_ATTRIBUTES_LIST: list[str] = [
    CONF_API_KEY,
    CONF_DEVICETRACKER_ID,
    CONF_EXTENDED_ATTR,
    CONF_HOME_ZONE,
    CONF_ICON,
    CONF_LANGUAGE,
    CONF_MAP_PROVIDER,
    CONF_MAP_ZOOM,
    CONF_NAME,
    CONF_DISPLAY_OPTIONS,
    CONF_SHOW_TIME,
    CONF_DATE_FORMAT,
    CONF_USE_GPS,
    CONF_UNIQUE_ID,
]
RESET_ATTRIBUTE_LIST: list[str] = [
    ATTR_CITY,
    ATTR_CITY_CLEAN,
    ATTR_COUNTRY,
    ATTR_COUNTRY_CODE,
    ATTR_COUNTY,
    ATTR_DRIVING,
    ATTR_FORMATTED_ADDRESS,
    ATTR_FORMATTED_PLACE,
    ATTR_MAP_LINK,
    ATTR_OSM_DETAILS_DICT,
    ATTR_OSM_DICT,
    ATTR_OSM_ID,
    ATTR_OSM_TYPE,
    ATTR_PLACE_CATEGORY,
    ATTR_PLACE_NAME,
    ATTR_PLACE_NAME_NO_DUPE,
    ATTR_PLACE_NEIGHBOURHOOD,
    ATTR_PLACE_TYPE,
    ATTR_POSTAL_CODE,
    ATTR_POSTAL_TOWN,
    ATTR_REGION,
    ATTR_STATE_ABBR,
    ATTR_STREET_NUMBER,
    ATTR_STREET,
    ATTR_ROUTE_NUMBER,
    ATTR_WIKIDATA_DICT,
    ATTR_WIKIDATA_ID,
]
MAIN_STATE_ATTRIBUTE_LIST: list[str] = [
    ATTR_LATITUDE,
    ATTR_LONGITUDE,
    ATTR_GPS_ACCURACY,
    ATTR_PICTURE,
    ATTR_ATTRIBUTION,
]
PERSISTENCE_IGNORE_ATTRIBUTE_LIST: list[str] = [
    ATTR_ATTRIBUTES,
    ATTR_DEVICETRACKER_ID,
    ATTR_DISPLAY_OPTIONS,
    ATTR_DISPLAY_OPTIONS_LIST,
    ATTR_HOME_LATITUDE,
    ATTR_HOME_LOCATION,
    ATTR_HOME_LONGITUDE,
    ATTR_INITIAL_UPDATE,
    ATTR_DRIVING,
    ATTR_LOCATION_CURRENT,
    ATTR_LOCATION_PREVIOUS,
    ATTR_PREVIOUS_STATE,
]
GPS_ACCURACY_RECORD_ATTRIBUTES = (ATTR_GPS_ACCURACY_SOURCES, ATTR_GPS_ACCURACY_TRACKED_ENTITY)

PERSISTED_ATTRIBUTE_LIST: list[str] = [
    ATTR_CITY,
    ATTR_CITY_CLEAN,
    ATTR_COUNTRY,
    ATTR_COUNTY,
    ATTR_COUNTRY_CODE,
    ATTR_DEVICETRACKER_ZONE_NAME,
    ATTR_DEVICETRACKER_ZONE,
    ATTR_DEVICETRACKER_ZONE_ID,
    ATTR_DIRECTION_OF_TRAVEL,
    ATTR_DISTANCE_FROM_HOME,
    ATTR_DISTANCE_TRAVELED,
    ATTR_FORMATTED_ADDRESS,
    ATTR_FORMATTED_PLACE,
    ATTR_GPS_ACCURACY,
    *GPS_ACCURACY_RECORD_ATTRIBUTES,
    ATTR_LAST_CHANGED,
    ATTR_LAST_PLACE_NAME,
    ATTR_LAST_RESOLVED_ZONE,
    ATTR_LAST_RESOLVED_ZONE_ID,
    ATTR_LAST_UPDATED,
    ATTR_LATITUDE_OLD,
    ATTR_LATITUDE,
    ATTR_LONGITUDE_OLD,
    ATTR_LONGITUDE,
    ATTR_MAP_LINK,
    ATTR_NATIVE_VALUE,
    ATTR_OSM_DETAILS_DICT,
    ATTR_OSM_DICT,
    ATTR_OSM_ID,
    ATTR_OSM_TYPE,
    ATTR_PLACE_CATEGORY,
    ATTR_PLACE_NAME,
    ATTR_PLACE_NAME_NO_DUPE,
    ATTR_PLACE_NEIGHBOURHOOD,
    ATTR_PLACE_TYPE,
    ATTR_POSTAL_CODE,
    ATTR_POSTAL_TOWN,
    ATTR_REGION,
    ATTR_STATE_ABBR,
    ATTR_STREET_NUMBER,
    ATTR_STREET,
    ATTR_ROUTE_NUMBER,
    ATTR_WIKIDATA_DICT,
    ATTR_WIKIDATA_ID,
    ATTR_SHOW_DATE,
    ATTR_ATTRIBUTION,
]
EVENT_ATTRIBUTE_MAP: dict[str, str] = {
    "driving": ATTR_DRIVING,
    "place_name": ATTR_PLACE_NAME,
    "place_name_no_dupe": ATTR_PLACE_NAME_NO_DUPE,
    "place_type": ATTR_PLACE_TYPE,
    "place_category": ATTR_PLACE_CATEGORY,
    "street_number": ATTR_STREET_NUMBER,
    "street": ATTR_STREET,
    "route_number": ATTR_ROUTE_NUMBER,
    "neighborhood": ATTR_PLACE_NEIGHBOURHOOD,
    "city": ATTR_CITY,
    "city_clean": ATTR_CITY_CLEAN,
    "postal_town": ATTR_POSTAL_TOWN,
    "state": ATTR_REGION,
    "state_abbr": ATTR_STATE_ABBR,
    "county": ATTR_COUNTY,
    "country": ATTR_COUNTRY,
    "country_code": ATTR_COUNTRY_CODE,
    "postal_code": ATTR_POSTAL_CODE,
    "latitude": ATTR_LATITUDE,
    "longitude": ATTR_LONGITUDE,
    "zone": ATTR_DEVICETRACKER_ZONE,
    "zone_name": ATTR_DEVICETRACKER_ZONE_NAME,
    "last_changed": ATTR_LAST_CHANGED,
    "distance_from_home": ATTR_DISTANCE_FROM_HOME,
    "distance_traveled": ATTR_DISTANCE_TRAVELED,
    "direction_of_travel": ATTR_DIRECTION_OF_TRAVEL,
    "previous_latitude": ATTR_LATITUDE_OLD,
    "previous_longitude": ATTR_LONGITUDE_OLD,
    "map_link": ATTR_MAP_LINK,
    "osm_id": ATTR_OSM_ID,
    "osm_type": ATTR_OSM_TYPE,
}
EXTENDED_ATTRIBUTE_LIST: list[str] = [
    ATTR_WIKIDATA_ID,
    ATTR_OSM_DICT,
    ATTR_OSM_DETAILS_DICT,
    ATTR_WIKIDATA_DICT,
]
PLACE_NAME_DUPLICATE_LIST: list[str] = [
    ATTR_STREET,
    ATTR_ROUTE_NUMBER,
    ATTR_PLACE_NEIGHBOURHOOD,
    ATTR_CITY,
    ATTR_POSTAL_TOWN,
    ATTR_POSTAL_CODE,
    ATTR_COUNTY,
    ATTR_REGION,
    ATTR_COUNTRY,
    ATTR_PLACE_TYPE,
    ATTR_PLACE_CATEGORY,
    ATTR_DEVICETRACKER_ZONE,
    ATTR_DEVICETRACKER_ZONE_NAME,
]

DISPLAY_OPTIONS_MAP: MutableMapping[str, str] = {
    "driving": ATTR_DRIVING,
    "place_name": ATTR_PLACE_NAME,
    "name": ATTR_PLACE_NAME,
    "place_name_no_dupe": ATTR_PLACE_NAME_NO_DUPE,
    "name_no_dupe": ATTR_PLACE_NAME_NO_DUPE,
    "place_type": ATTR_PLACE_TYPE,
    "place_category": ATTR_PLACE_CATEGORY,
    "type": ATTR_PLACE_TYPE,
    "category": ATTR_PLACE_CATEGORY,
    "street_number": ATTR_STREET_NUMBER,
    "house_number": ATTR_STREET_NUMBER,
    "street": ATTR_STREET,
    "street_ref": ATTR_ROUTE_NUMBER,
    "route_number": ATTR_ROUTE_NUMBER,
    "neighborhood": ATTR_PLACE_NEIGHBOURHOOD,
    "neighbourhood": ATTR_PLACE_NEIGHBOURHOOD,
    "place_neighborhood": ATTR_PLACE_NEIGHBOURHOOD,
    "place_neighbourhood": ATTR_PLACE_NEIGHBOURHOOD,
    "osm_formatted_address": ATTR_FORMATTED_ADDRESS,
    "city": ATTR_CITY,
    "city_clean": ATTR_CITY_CLEAN,
    "postal_town": ATTR_POSTAL_TOWN,
    "suburb": ATTR_POSTAL_TOWN,
    "borough": ATTR_POSTAL_TOWN,
    "region": ATTR_REGION,
    "state": ATTR_REGION,
    "province": ATTR_REGION,
    "state_abbr": ATTR_STATE_ABBR,
    "county": ATTR_COUNTY,
    "country": ATTR_COUNTRY,
    "country_code": ATTR_COUNTRY_CODE,
    "postal_code": ATTR_POSTAL_CODE,
    "zip_code": ATTR_POSTAL_CODE,
    "latitude": ATTR_LATITUDE,
    "longitude": ATTR_LONGITUDE,
    "zone": ATTR_DEVICETRACKER_ZONE,
    "zone_name": ATTR_DEVICETRACKER_ZONE_NAME,
}

# Place type classification lists
# Note: These lists have intentional overlaps. The parsing order in parse_osm.py is:
# 1. CITY_LIST (highest priority)
# 2. POSTAL_TOWN_LIST (items already matched in CITY_LIST are skipped)
# 3. NEIGHBOURHOOD_LIST (items already matched in previous lists are skipped)
# Rationale and exact skip rules: docs/adr/0002-address-field-precedence.md
CITY_LIST = [
    "city",
    "town",
    "village",
    "township",
    "hamlet",
    "city_district",
    "municipality",
]

POSTAL_TOWN_LIST = [
    "city",
    "town",
    "village",
    "township",
    "hamlet",
    "borough",
    "suburb",
]

NEIGHBOURHOOD_LIST = [
    "village",
    "township",
    "hamlet",
    "borough",
    "suburb",
    "quarter",
    "neighbourhood",
]
