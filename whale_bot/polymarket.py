"""Polymarket: public trade stream (Data API) + Gamma tags for filtering."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Optional

import requests

import config

logger = logging.getLogger(__name__)


class PolymarketClient:
    def __init__(self, session: Optional[requests.Session] = None) -> None:
        self.session = session or requests.Session()
        self.session.headers.setdefault("User-Agent", "whale-bot/1.0")
        self._event_tags_cache: dict[str, frozenset[str]] = {}

    def fetch_recent_trades(self, limit: int = 500) -> list[dict[str, Any]]:
        r = self.session.get(
            config.POLYMARKET_DATA_TRADES_URL,
            params={"limit": min(limit, 500)},
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()
        if not isinstance(data, list):
            return []
        return data

    def get_event_tag_slugs(self, event_slug: str) -> frozenset[str]:
        if not event_slug:
            return frozenset()
        if event_slug in self._event_tags_cache:
            return self._event_tags_cache[event_slug]
        url = f"{config.GAMMA_API_BASE.rstrip('/')}/events"
        r = self.session.get(url, params={"slug": event_slug}, timeout=30)
        if r.status_code != 200:
            self._event_tags_cache[event_slug] = frozenset()
            return frozenset()
        rows = r.json()
        if not isinstance(rows, list) or not rows:
            self._event_tags_cache[event_slug] = frozenset()
            return frozenset()
        tags = rows[0].get("tags") or []
        slugs: set[str] = set()
        for t in tags:
            if isinstance(t, dict) and t.get("slug"):
                slugs.add(str(t["slug"]).lower())
        fs = frozenset(slugs)
        self._event_tags_cache[event_slug] = fs
        return fs


def trade_notional_usd(trade: dict[str, Any]) -> float:
    size = float(trade.get("size") or 0)
    price = float(trade.get("price") or 0)
    return size * price


def _title_keywords_match(trade: dict[str, Any]) -> bool:
    text = (
        f"{trade.get('title') or ''} {trade.get('slug') or ''} {trade.get('eventSlug') or ''}"
    ).lower()
    for w in config.POLITICAL_KEYWORDS:
        if w.lower() in text:
            return True
    for w in config.WAR_KEYWORDS:
        if w.lower() in text:
            return True
    return False


def is_target_polymarket_trade(client: PolymarketClient, trade: dict[str, Any]) -> bool:
    if _title_keywords_match(trade):
        return True
    slug = trade.get("eventSlug") or ""
    tags = client.get_event_tag_slugs(slug)
    return bool(tags & config.POLY_TAG_SLUGS)


def outcome_to_side(outcome: Optional[str]) -> str:
    if not outcome:
        return "—"
    o = outcome.strip().lower()
    if o == "yes":
        return "YES"
    if o == "no":
        return "NO"
    return outcome


def market_url(trade: dict[str, Any]) -> str:
    from urllib.parse import quote

    slug = trade.get("slug") or trade.get("eventSlug") or ""
    if slug:
        return f"https://polymarket.com/market/{quote(slug, safe='')}"
    return "https://polymarket.com/"


def poly_dedup_id(trade: dict[str, Any]) -> str:
    tx = trade.get("transactionHash") or ""
    asset = trade.get("asset") or ""
    if tx:
        return f"{tx}:{asset}"
    return str(
        hash(
            (
                trade.get("conditionId"),
                trade.get("timestamp"),
                trade.get("size"),
                trade.get("price"),
                trade.get("outcome"),
            )
        )
    )


def _format_trade_time(trade: dict[str, Any]) -> str:
    raw = trade.get("timestamp")
    if raw is None:
        return ""
    try:
        sec = int(raw)
    except (TypeError, ValueError):
        return str(raw)
    return datetime.fromtimestamp(sec, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def evaluate_polymarket_trade(
    client: PolymarketClient,
    trade: dict[str, Any],
    min_usd: float,
) -> Optional[dict[str, Any]]:
    usd = trade_notional_usd(trade)
    if usd < min_usd:
        return None
    if not is_target_polymarket_trade(client, trade):
        return None
    title = trade.get("title") or trade.get("slug") or "Unknown market"
    return {
        "platform": "Polymarket",
        "market_title": title,
        "side": outcome_to_side(trade.get("outcome")),
        "contracts": trade.get("size"),
        "price": trade.get("price"),
        "usd_value": usd,
        "timestamp": _format_trade_time(trade),
        "url": market_url(trade),
        "trade_id": poly_dedup_id(trade),
    }
