"""
app.core — Business rule modules.

Each module encapsulates one domain of transit decision-making:
  - mct: Minimum Connection Time quantification
  - baggage: 3-level baggage re-check judgment
  - visa: White-list based visa / immigration rules
  - delay: Mode B delay emergency logic
  - compose: Assembles all modules into a TransitPlan / DelayPlan
"""
