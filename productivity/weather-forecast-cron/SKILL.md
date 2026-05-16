---
name: weather-forecast-cron
description: "Set up scheduled weather forecast notifications via cron jobs — supports Chinese cities, multiple locations per job, and customizable info (temp, wind, air quality, clothing tips)."
triggers:
  - "weather forecast schedule"
  - "天气预报 定时"
  - "每天播报天气"
  - "scheduled weather"
  - "天气 cron"
  - "定时天气"
---

# Weather Forecast Cron Jobs

Set up recurring weather notifications delivered via messaging platforms.

## Quick Setup

Create a cron job with `cronjob(action='create')`:

```python
cronjob(
    action='create',
    name='早间天气预报-太原榆次',
    schedule='0 7 * * *',           # cron expression
    prompt='查询并播报山西太原和山西榆次今天的天气预报，包括：温度、天气状况、风向风速、空气质量、穿衣建议等。用中文回复，格式清晰易读。',
)
```

## Key Patterns

### Schedule Examples
| Cron Expression | Description |
|---|---|
| `0 7 * * *` | Every day at 7:00 AM |
| `0 17 * * *` | Every day at 5:00 PM |
| `0 7,17 * * *` | Twice daily (7 AM + 5 PM) |
| `0 7 * * 1-5` | Weekdays only at 7 AM |
| `30 6 * * *` | 6:30 AM daily |

### Multi-City Prompt Template
```
查询并播报{省}{城市1}和{省}{城市2}{今天/明天}的天气预报，包括：
温度、天气状况、风向风速、空气质量、穿衣建议等。
用中文回复，格式清晰易读。
```

### Two-Job Pattern (Morning + Evening)
- **Morning job**: Reports today's forecast → user plans the day
- **Evening job**: Reports tomorrow's forecast → user plans ahead

Always create as **two separate cron jobs** (not one combined) so they're independently manageable (pause/resume/remove).

## Recommended Info to Include

| Category | Details |
|---|---|
| Temperature | High/low, feels-like |
| Conditions | Sunny/cloudy/rain/snow |
| Wind | Direction + speed |
| Air Quality | AQI index, level (优/良/轻度污染) |
| Clothing | Dress suggestions based on temp range |
| Alerts | Severe weather warnings if any |

## See Also

- `references/active-jobs.md` — Currently active weather forecast jobs and their configurations

## Pitfalls

1. **Prompt must be self-contained** — cron jobs run in fresh sessions with no conversation context. Include all cities and requirements in the prompt itself.
2. **Use Chinese city full names** — "山西太原" not just "太原" to avoid ambiguity.
3. **Morning = today, Evening = tomorrow** — Evening reports should forecast tomorrow so the user can plan ahead.
4. **Don't combine cities into one prompt string** — list them naturally (e.g., "太原和榆次"), the agent will search both.
5. **⚠️ NEVER use Markdown tables in Feishu messages** — Feishu does not support markdown tables. When content contains tables, the entire message is forced to plain text mode, losing ALL formatting (headers, bold, lists). Always use list format with bold labels instead.

### Correct Feishu Format (NO tables)

```markdown
## 🌅 早间天气预报 | 2026-05-16

### 🏙️ 太原

**今日天气**
- 天气：晴
- 温度：15℃ ~ 29℃
- 风向：东南风 | 风速：<3级
- 空气质量：良

**穿衣建议**
- 早晚偏凉，建议薄外套；中午可穿短袖
```

### Wrong Format (causes plain text)

```markdown
| 城市 | 天气 | 温度 |
|------|------|------|
| 太原 | 晴 | 15-29℃ |
```

## Managing Jobs

```python
cronjob(action='list')                                    # see all jobs
cronjob(action='pause', job_id='xxx')                     # temporarily disable
cronjob(action='resume', job_id='xxx')                    # re-enable
cronjob(action='remove', job_id='xxx')                    # delete
cronjob(action='update', job_id='xxx', schedule='0 8 * * *')  # change time
```
