"""
app.fetchers — External data source integrations.

All fetchers:
  - Return Pydantic models from app.models
  - Use disk cache (TTL-based) to minimize API calls
  - Degrade gracefully: API → cache → fixture → fallback text
  - Respect AVIATIONSTACK_USE_FIXTURE=1 for dev/test mode
"""
