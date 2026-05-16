# Active Weather Forecast Jobs

Updated: 2026-05-16

## Current Jobs

| Job ID | Name | Schedule | Status |
|--------|------|----------|--------|
| `e0575c137a05` | 早间天气预报-太原榆次 | `0 7 * * *` | ✅ Active |
| `b1d759a28034` | 晚间天气预报-太原榆次 | `0 17 * * *` | ✅ Active |

## Configuration

- **Cities:** 山西太原, 山西榆次
- **Format:** List format (NO markdown tables)
- **Info:** Temperature, weather, wind, air quality, clothing tips

## Prompt Templates

### Morning (Today's forecast)
```
查询并播报山西太原和山西榆次今天的天气预报，包括：温度、天气状况、风向风速、空气质量、穿衣建议等。

用以下格式播报（不要使用Markdown表格）：
[list format template]
```

### Evening (Today + Tomorrow)
```
查询并播报山西太原和山西榆次今天和明天的天气预报，包括：温度、天气状况、风向风速、空气质量、穿衣建议等。

用以下格式播报（不要使用Markdown表格）：
[list format template]
```
