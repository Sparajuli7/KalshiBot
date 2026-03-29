#!/usr/bin/env python3
"""Poll Kalshi and Polymarket for large political / conflict-related trades; email alerts."""

from __future__ import annotations

import json
import logging
import os
import sys
import time
from pathlib import Path

import requests

import alerter
import config
import kalshi
import polymarket

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger("whale_bot")

_ROOT = Path(__file__).resolve().parent
_SEEN_PATH = _ROOT / "seen.json"


def _seen_path() -> Path:
    return _SEEN_PATH


def load_seen_ids() -> list[str]:
    path = _seen_path()
    if not path.is_file():
        return []
    try:
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        ids = raw.get("ids") if isinstance(raw, dict) else raw
        if not isinstance(ids, list):
            return []
        return [str(x) for x in ids]
    except (json.JSONDecodeError, OSError) as e:
        logger.warning("Could not read seen.json (%s); starting fresh.", e)
        return []


def save_seen_ids(ids: list[str]) -> None:
    path = _seen_path()
    cap = config.SEEN_IDS_MAX
    if len(ids) > cap:
        ids = ids[-cap:]
    tmp = path.with_suffix(".tmp")
    payload = {"ids": ids}
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    os.replace(tmp, path)


def stable_id_for_alert(alert: dict) -> str:
    tid = alert.get("trade_id")
    if tid:
        prefix = "kalshi" if alert.get("platform") == "Kalshi" else "poly"
        return f"{prefix}:{tid}"
    return f"unknown:{hash(json.dumps(alert, sort_keys=True, default=str))}"


def run_kalshi_cycle(
    client: kalshi.KalshiClient,
    seen: set[str],
    seen_list: list[str],
) -> tuple[int, int]:
    checked = 0
    alerts = 0
    try:
        trades = client.fetch_recent_trades(config.TRADES_PAGE_LIMIT)
    except Exception:
        logger.exception("Kalshi: failed to fetch trades")
        return 0, 0
    for tr in trades:
        checked += 1
        try:
            alert = kalshi.evaluate_kalshi_trade(
                client, tr, config.KALSHI_MIN_TRADE_VALUE_USD
            )
        except Exception:
            logger.exception("Kalshi: error evaluating trade %s", tr.get("trade_id"))
            continue
        if not alert:
            continue
        sid = stable_id_for_alert(alert)
        if sid in seen:
            continue
        try:
            alerter.send_whale_alert(alert)
        except Exception:
            logger.exception("Kalshi: failed to send email for %s", sid)
            continue
        seen.add(sid)
        seen_list.append(sid)
        alerts += 1
    return checked, alerts


def run_polymarket_cycle(
    client: polymarket.PolymarketClient,
    seen: set[str],
    seen_list: list[str],
) -> tuple[int, int]:
    checked = 0
    alerts = 0
    try:
        trades = client.fetch_recent_trades(config.TRADES_PAGE_LIMIT)
    except Exception:
        logger.exception("Polymarket: failed to fetch trades")
        return 0, 0
    for tr in trades:
        checked += 1
        try:
            alert = polymarket.evaluate_polymarket_trade(
                client, tr, config.POLY_MIN_TRADE_VALUE_USD
            )
        except Exception:
            logger.exception("Polymarket: error evaluating trade")
            continue
        if not alert:
            continue
        sid = stable_id_for_alert(alert)
        if sid in seen:
            continue
        try:
            alerter.send_whale_alert(alert)
        except Exception:
            logger.exception("Polymarket: failed to send email for %s", sid)
            continue
        seen.add(sid)
        seen_list.append(sid)
        alerts += 1
    return checked, alerts


def main() -> None:
    os.chdir(_ROOT)
    session = requests.Session()
    k_client = kalshi.KalshiClient(session)
    p_client = polymarket.PolymarketClient(session)

    seen_list = load_seen_ids()
    if len(seen_list) > config.SEEN_IDS_MAX:
        seen_list = seen_list[-config.SEEN_IDS_MAX :]
        save_seen_ids(seen_list)
    seen: set[str] = set(seen_list)

    logger.info(
        "Whale bot started (poll every %ss, Kalshi floor $%s, Polymarket floor $%s)",
        config.POLL_INTERVAL_SECONDS,
        config.KALSHI_MIN_TRADE_VALUE_USD,
        config.POLY_MIN_TRADE_VALUE_USD,
    )

    try:
        while True:
            k_checked, k_alerts = run_kalshi_cycle(k_client, seen, seen_list)
            p_checked, p_alerts = run_polymarket_cycle(p_client, seen, seen_list)
            if len(seen_list) > config.SEEN_IDS_MAX:
                seen_list[:] = seen_list[-config.SEEN_IDS_MAX :]
                seen.clear()
                seen.update(seen_list)
            save_seen_ids(seen_list)

            logger.info(
                "Poll done: Kalshi checked=%s alerts=%s | Polymarket checked=%s alerts=%s",
                k_checked,
                k_alerts,
                p_checked,
                p_alerts,
            )
            time.sleep(config.POLL_INTERVAL_SECONDS)
    except KeyboardInterrupt:
        logger.info("Shutdown requested (KeyboardInterrupt). Saving seen ids.")
        save_seen_ids(seen_list)
        sys.exit(0)


if __name__ == "__main__":
    main()
