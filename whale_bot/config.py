"""User-configurable settings. Environment variables override defaults."""

import os

# --- Timing ---
POLL_INTERVAL_SECONDS = int(os.getenv("POLL_INTERVAL_SECONDS", "60"))

# --- Thresholds (notional / cash deployed: contracts × price in USD) ---
KALSHI_MIN_TRADE_VALUE_USD = float(os.getenv("KALSHI_MIN_TRADE_VALUE_USD", "5000"))
POLY_MIN_TRADE_VALUE_USD = float(os.getenv("POLY_MIN_TRADE_VALUE_USD", "5000"))

# --- Email (Gmail App Password, not your normal password) ---
EMAIL_SENDER = os.getenv("EMAIL_SENDER", "you@gmail.com")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "your-app-password")
EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT", "you@gmail.com")

# --- Kalshi API (legacy trading-api host redirects; elections host is current) ---
KALSHI_API_BASE = os.getenv(
    "KALSHI_API_BASE",
    "https://api.elections.kalshi.com/trade-api/v2",
)

# --- Polymarket ---
# CLOB GET /trades requires API credentials; public recent fills use the Data API.
POLYMARKET_CLOB_BASE = os.getenv("POLYMARKET_CLOB_BASE", "https://clob.polymarket.com")
POLYMARKET_DATA_TRADES_URL = os.getenv(
    "POLYMARKET_DATA_TRADES_URL",
    "https://data-api.polymarket.com/trades",
)
GAMMA_API_BASE = os.getenv("GAMMA_API_BASE", "https://gamma-api.polymarket.com")

# Event tag slugs from Gamma (politics, elections, world, conflict)
POLY_TAG_SLUGS = frozenset(
    s.strip().lower()
    for s in os.getenv("POLY_TAG_SLUGS", "politics,elections,world,conflict").split(",")
    if s.strip()
)

# Kalshi event categories treated as “politics-tagged”
KALSHI_POLITICS_CATEGORIES = frozenset(
    s.strip().lower()
    for s in os.getenv("KALSHI_POLITICS_CATEGORIES", "Politics,Elections").split(",")
    if s.strip()
)

POLITICAL_KEYWORDS = [
    "election",
    "president",
    "congress",
    "senate",
    "trump",
    "biden",
    "harris",
    "vote",
    "poll",
    "party",
    "democrat",
    "republican",
    "geopolit",
]

WAR_KEYWORDS = [
    "war",
    "ukraine",
    "russia",
    "israel",
    "gaza",
    "iran",
    "nato",
    "military",
    "attack",
    "invasion",
    "conflict",
    "ceasefire",
    "missile",
]

# --- Persistence ---
SEEN_IDS_MAX = int(os.getenv("SEEN_IDS_MAX", "10000"))
TRADES_PAGE_LIMIT = int(os.getenv("TRADES_PAGE_LIMIT", "500"))
