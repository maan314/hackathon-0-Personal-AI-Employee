---
name: ceo-briefing
description: Generate weekly business and accounting audit with CEO briefing
trigger: When user wants to generate CEO briefing or weekly report
---

# CEO Briefing Generator Skill

Generates comprehensive weekly business and accounting audit with CEO briefing.

## Usage

```
/ceo-briefing
```

## Features

- Social media performance summary (LinkedIn, Facebook, Instagram, Twitter)
- Communication summary (Gmail, WhatsApp)
- Odoo accounting integration (revenue, expenses, profit)
- System health metrics
- Success rate tracking
- Automated recommendations
- Weekly date range calculation

## Returns

- Comprehensive CEO briefing report
- Saved to `audit/reports/weekly_ceo_briefing/`
- Console output with full report

## Report Sections

1. **Executive Summary** - System health and overall performance
2. **Social Media Performance** - Posts, success rates per platform
3. **Communication Summary** - Email and messaging activity
4. **Accounting Summary** - Odoo financial data (if configured)
5. **Recommendations** - Automated action items based on performance

## Examples

```
/ceo-briefing
```

## Notes

- Analyzes last 7 days of activity
- Requires audit logs to be present
- Odoo integration optional (shows error if not configured)
- Report saved with timestamp
- All metrics calculated automatically
