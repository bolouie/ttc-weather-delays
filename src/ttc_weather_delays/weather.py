"""The site's one rule for what kind of weather a day had, shared by the Home and Explore pages."""


def weather_type(day):
    """Give one day (a row of the daily table) exactly one weather type: snow first, then cold, then heavy precipitation."""
    if day["total_snow_cm"] >= 2:
        return "Snowy"
    elif day["mean_temp_c"] <= -10:
        return "Very cold"
    elif day["total_precip_mm"] >= 10:
        return "Heavy precipitation"
    else:
        return "Normal"
