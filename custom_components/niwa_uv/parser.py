"""Pure-Python parser and analytics for NIWA UV API responses."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone, tzinfo
from typing import Any

from .const import (
    DEFAULT_PROTECTION_THRESHOLD,
    UV_RISK_EXTREME,
    UV_RISK_HIGH,
    UV_RISK_LOW,
    UV_RISK_MODERATE,
    UV_RISK_VERY_HIGH,
)


@dataclass(frozen=True)
class UvDataPoint:
    """Single timestamped UVI forecast point."""

    time: datetime
    value: float


def parse_iso_datetime(raw: str) -> datetime:
    """Parse an ISO 8601 timestamp into a timezone-aware UTC datetime."""
    cleaned = raw.strip()
    if cleaned.endswith("Z"):
        cleaned = f"{cleaned[:-1]}+00:00"
    parsed = datetime.fromisoformat(cleaned)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _extract_series_points(raw_values: Any) -> list[UvDataPoint]:
    """Convert a list of raw NIWA value dicts into sorted UvDataPoint objects."""
    if not isinstance(raw_values, list):
        return []

    by_time: dict[datetime, float] = {}
    for item in raw_values:
        if not isinstance(item, dict):
            continue
        raw_time = item.get("time") or item.get("timestamp") or item.get("datetime")
        raw_value = item.get("value")
        if raw_value is None:
            raw_value = item.get("uvi")
        if not isinstance(raw_time, str) or raw_value is None:
            continue
        try:
            dt = parse_iso_datetime(raw_time)
            val = max(0.0, float(raw_value))
        except (ValueError, TypeError):
            continue
        by_time[dt] = val

    return [UvDataPoint(time=dt, value=by_time[dt]) for dt in sorted(by_time)]


def parse_uv_response(
    payload: Any,
    default_sky: str | None = None,
) -> tuple[list[UvDataPoint], list[UvDataPoint]]:
    """Parse NIWA /uv/data JSON payload into (cloudy_series, clear_series).

    Supports NIWA's multi-product payload ({"products": [...]}), single-series
    object payload ({"values": [...]}), and bare list payloads.
    """
    cloudy: list[UvDataPoint] = []
    clear: list[UvDataPoint] = []

    if isinstance(payload, dict):
        products = payload.get("products")
        if isinstance(products, list):
            for product in products:
                if not isinstance(product, dict):
                    continue
                name = str(product.get("name", "")).lower()
                points = _extract_series_points(product.get("values"))
                if "cloud" in name:
                    cloudy = points
                elif "clear" in name:
                    clear = points
            return cloudy, clear

        if "values" in payload:
            points = _extract_series_points(payload.get("values"))
            sky = str(payload.get("sky") or default_sky or "clear").lower()
            if "cloud" in sky:
                return points, []
            return [], points

    if isinstance(payload, list):
        points = _extract_series_points(payload)
        sky = (default_sky or "clear").lower()
        if "cloud" in sky:
            return points, []
        return [], points

    return cloudy, clear


def interpolate_uv(
    series: list[UvDataPoint],
    target_time: datetime,
    max_edge_gap: timedelta = timedelta(minutes=60),
) -> float | None:
    """Return linearly interpolated UVI at target_time, or None if out of range."""
    if not series:
        return None

    target_utc = (
        target_time.replace(tzinfo=timezone.utc)
        if target_time.tzinfo is None
        else target_time.astimezone(timezone.utc)
    )

    if target_utc <= series[0].time:
        if series[0].time - target_utc <= max_edge_gap:
            return round(series[0].value, 2)
        return None

    if target_utc >= series[-1].time:
        if target_utc - series[-1].time <= max_edge_gap:
            return round(series[-1].value, 2)
        return None

    for idx in range(len(series) - 1):
        p0 = series[idx]
        p1 = series[idx + 1]
        if p0.time <= target_utc <= p1.time:
            span = (p1.time - p0.time).total_seconds()
            if span <= 0:
                return round(p0.value, 2)
            ratio = (target_utc - p0.time).total_seconds() / span
            interpolated = p0.value + (p1.value - p0.value) * ratio
            return round(interpolated, 2)

    return None


def classify_uv_risk(uvi: float | None) -> str | None:
    """Classify numeric UVI into WHO / SunSmart NZ risk categories."""
    if uvi is None:
        return None
    if uvi < 3.0:
        return UV_RISK_LOW
    if uvi < 6.0:
        return UV_RISK_MODERATE
    if uvi < 8.0:
        return UV_RISK_HIGH
    if uvi < 11.0:
        return UV_RISK_VERY_HIGH
    return UV_RISK_EXTREME


def _daily_peak(
    series: list[UvDataPoint],
    local_tz: tzinfo,
    target_date: Any,
) -> tuple[float | None, datetime | None]:
    """Find peak UVI value and timestamp for target_date in local_tz."""
    today_points = [
        pt for pt in series if pt.time.astimezone(local_tz).date() == target_date
    ]
    if not today_points:
        return None, None
    peak = max(today_points, key=lambda pt: pt.value)
    return round(peak.value, 2), peak.time.astimezone(local_tz)


def _protection_window(
    series: list[UvDataPoint],
    local_tz: tzinfo,
    target_date: Any,
    threshold: float,
) -> tuple[datetime | None, datetime | None]:
    """Compute interpolated start and end datetimes when series >= threshold today."""
    today_points = [
        pt for pt in series if pt.time.astimezone(local_tz).date() == target_date
    ]
    if not today_points:
        return None, None

    if max(pt.value for pt in today_points) < threshold:
        return None, None

    start_dt: datetime | None = None
    end_dt: datetime | None = None

    if today_points[0].value >= threshold:
        start_dt = today_points[0].time

    for idx in range(len(today_points) - 1):
        p0 = today_points[idx]
        p1 = today_points[idx + 1]
        if start_dt is None and p0.value < threshold <= p1.value:
            denom = p1.value - p0.value
            ratio = (threshold - p0.value) / denom if denom > 0 else 0.0
            start_dt = p0.time + (p1.time - p0.time) * ratio
        if p0.value >= threshold > p1.value:
            denom = p0.value - p1.value
            ratio = (p0.value - threshold) / denom if denom > 0 else 0.0
            end_dt = p0.time + (p1.time - p0.time) * ratio

    if end_dt is None and today_points[-1].value >= threshold:
        end_dt = today_points[-1].time

    if start_dt is None or end_dt is None:
        return None, None

    return start_dt.astimezone(local_tz), end_dt.astimezone(local_tz)


def _serialize_forecast(
    series: list[UvDataPoint],
    local_tz: tzinfo,
    now: datetime,
    limit: int = 48,
) -> list[dict[str, Any]]:
    """Serialize upcoming forecast points (from 1h ago forward) for attributes."""
    cutoff = now.astimezone(timezone.utc) - timedelta(hours=1)
    upcoming = [pt for pt in series if pt.time >= cutoff][:limit]
    return [
        {
            "time": pt.time.astimezone(local_tz).isoformat(),
            "uvi": round(pt.value, 2),
        }
        for pt in upcoming
    ]


def build_uv_snapshot(
    cloudy_series: list[UvDataPoint],
    clear_series: list[UvDataPoint],
    now: datetime,
    local_tz: tzinfo,
    protection_threshold: float = DEFAULT_PROTECTION_THRESHOLD,
) -> dict[str, Any]:
    """Build coordinator data snapshot from NIWA cloudy and clear UV series."""
    local_now = (
        now.replace(tzinfo=local_tz) if now.tzinfo is None else now.astimezone(local_tz)
    )
    today_date = local_now.date()

    current_cloudy = interpolate_uv(cloudy_series, local_now)
    current_clear = interpolate_uv(clear_series, local_now)

    active_uv = current_cloudy if current_cloudy is not None else current_clear
    risk_level = classify_uv_risk(active_uv)

    peak_cloudy, peak_cloudy_time = _daily_peak(cloudy_series, local_tz, today_date)
    peak_clear, peak_clear_time = _daily_peak(clear_series, local_tz, today_date)

    # SunSmart NZ protection alerts are anchored to clear-sky UV forecasts
    # because broken cloud cover can rapidly expose skin to peak radiation.
    window_series = clear_series if clear_series else cloudy_series
    window_basis = "clear_sky" if clear_series else "cloudy_sky"
    protection_start, protection_end = _protection_window(
        window_series,
        local_tz,
        today_date,
        protection_threshold,
    )

    cloud_attenuation: float | None = None
    if current_cloudy is not None and current_clear is not None and current_clear >= 0.1:
        cloud_attenuation = max(
            0.0,
            round((1.0 - (current_cloudy / current_clear)) * 100.0, 1),
        )

    protection_required: bool | None = (
        active_uv >= protection_threshold if active_uv is not None else None
    )

    return {
        "uv_index": current_cloudy,
        "uv_index_clear_sky": current_clear,
        "uv_risk_level": risk_level,
        "uv_peak_today": peak_cloudy,
        "uv_peak_today_time": peak_cloudy_time.isoformat() if peak_cloudy_time else None,
        "uv_peak_clear_sky_today": peak_clear,
        "uv_peak_clear_sky_today_time": (
            peak_clear_time.isoformat() if peak_clear_time else None
        ),
        "uv_protection_start": protection_start,
        "uv_protection_end": protection_end,
        "uv_cloud_attenuation": cloud_attenuation,
        "sun_protection_required": protection_required,
        "protection_threshold": protection_threshold,
        "protection_window_basis": window_basis,
        "cloudy_forecast": _serialize_forecast(cloudy_series, local_tz, local_now),
        "clear_sky_forecast": _serialize_forecast(clear_series, local_tz, local_now),
        "last_updated": local_now.isoformat(),
    }
