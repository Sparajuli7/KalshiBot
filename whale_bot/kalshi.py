"""Kalshi public REST client: trades + market/event metadata."""

from __future__ import annotations

import logging
from typing import Any, Optional

import requests

import config

logger = logging.getLogger(__name__)


class KalshiClient:
    def __init__(self, session: Optional[requests.Session] = None) -> None:
        self.session = session or requests.Session()
        self.session.headers.setdefault("User-Agent", "whale-bot/1.0")
        self.base = config.KALSHI_API_BASE.rstrip("/")
        self._market_cache: dict[str, dict[str, Any]] = {}
        self._event_cache: dict[str, dict[str, Any]] = {}

    def fetch_recent_trades(self, limit: int = 500) -> list[dict[str, Any]]:
        url = f"{self.base}/markets/trades"
        r = self.session.get(url, params={"limit": min(limit, 1000)}, timeout=30)
        r.raise_for_status()
        data = r.json()
        return list(data.get("trades") or [])

    def fetch_market(self, ticker: str) -> Optional[dict[str, Any]]:
        if ticker in self._market_cache:
            return self._market_cache[ticker]
        url = f"{self.base}/markets/{ticker}"
        r = self.session.get(url, timeout=30)
        if r.status_code == 404:
            self._market_cache[ticker] = {}
            return None
        r.raise_for_status()
        m = (r.json() or {}).get("market") or {}
        self._market_cache[ticker] = m
        return m or None

    def fetch_event(self, event_ticker: str) -> Optional[dict[str, Any]]:
        if event_ticker in self._event_cache:
            ev = self._event_cache[event_ticker]
            return ev or None
        url = f"{self.base}/events/{event_ticker}"
        r = self.session.get(url, timeout=30)
        if r.status_code == 404:
            self._event_cache[event_ticker] = {}
            return None
        r.raise_for_status()
        e = (r.json() or {}).get("event") or {}
        self._event_cache[event_ticker] = e
        return e or None


def _text_blob(market: dict[str, Any], event: Optional[dict[str, Any]]) -> str:
    parts = [
        market.get("title") or "",
        market.get("yes_sub_title") or "",
        market.get("no_sub_title") or "",
    ]
    if event:
        parts.extend(
            [
                event.get("title") or "",
                event.get("sub_title") or "",
            ]
        )
    return " ".join(parts).lower()


def _keyword_match(text: str) -> bool:
    for w in config.POLITICAL_KEYWORDS:
        if w.lower() in text:
            return True
    for w in config.WAR_KEYWORDS:
        if w.lower() in text:
            return True
    return False


def trade_notional_usd(trade: dict[str, Any]) -> float:
    count = float(trade.get("count_fp") or trade.get("count") or 0)
    side = (trade.get("taker_side") or "").lower()
    if side == "yes":
        px = float(trade.get("yes_price_dollars") or 0)
    else:
        px = float(trade.get("no_price_dollars") or 0)
    return count * px


def is_target_kalshi_market(market: dict[str, Any], event: Optional[dict[str, Any]]) -> bool:
    cat = ((event or {}).get("category") or "").strip().lower()
    if cat in config.KALSHI_POLITICS_CATEGORIES:
        return True
    blob = _text_blob(market, event)
    return _keyword_match(blob)


def market_url(ticker: str) -> str:
    from urllib.parse import quote

    return f"https://kalshi.com/markets/{quote(ticker, safe='')}"


def evaluate_kalshi_trade(
    client: KalshiClient,
    trade: dict[str, Any],
    min_usd: float,
) -> Optional[dict[str, Any]]:
    ticker = trade.get("ticker") or ""
    if not ticker:
        return None
    usd = trade_notional_usd(trade)
    if usd < min_usd:
        return None
    market = client.fetch_market(ticker)
    if not market:
        logger.debug("Kalshi market not found for ticker %s", ticker)
        return None
    event_ticker = market.get("event_ticker") or ""
    event = client.fetch_event(event_ticker) if event_ticker else None
    if not is_target_kalshi_market(market, event):
        return None
    side = (trade.get("taker_side") or "").upper() or "?"
    if side == "YES":
        price = trade.get("yes_price_dollars")
    else:
        price = trade.get("no_price_dollars")
    title = market.get("title") or ticker
    return {
        "platform": "Kalshi",
        "market_title": title,
        "side": side,
        "contracts": trade.get("count_fp") or trade.get("count"),
        "price": price,
        "usd_value": usd,
        "timestamp": trade.get("created_time") or "",
        "url": market_url(ticker),
        "trade_id": trade.get("trade_id"),
    }
