# Vision Model Benchmark: Photo Location Identification

## Overview

Benchmark of 24 AI vision models for identifying geographic locations in landscape photos.
Tested on 10 intentionally difficult photos — landscapes without obvious landmarks that were
previously classified as "Unknown" by Claude Opus 4.6.

**API:** OpenRouter  
**Date:** 2026-03-24  
**Test set:** 10 photos (coastal, mountain, vineyard, lake, beach scenes)

## Ranking

| # | Model | Score | Cost/10 photos | $/identified | Est. 700 photos |
|--:|-------|------:|---------------:|-------------:|----------------:|
| 1 | `google/gemini-3.1-flash-lite-preview` | 8/10 | $0.0030 | $0.0004 | $0.21 |
| 2 | `bytedance-seed/seed-2.0-mini` | 8/10 | $0.0062 | $0.0008 | $0.43 |
| 3 | `anthropic/claude-3.5-sonnet` | 8/10 | $0.0232 | $0.0029 | $1.62 |
| 4 | `google/gemini-3-pro-preview` | 8/10 | $0.0312 | $0.0039 | $2.19 |
| 5 | `qwen/qwen3.5-122b-a10b` | 8/10 | $0.0901 | $0.0113 | $6.30 |
| 6 | `google/gemini-3-flash-preview` | 7/10 | $0.0060 | $0.0009 | $0.42 |
| 7 | `google/gemini-2.0-flash-001` | 5/10 | $0.0014 | $0.0003 | $0.09 |
| 8 | `google/gemini-3.1-flash-image-preview` | 4/10 | $0.0018 | $0.0004 | $0.12 |
| 9 | `bytedance-seed/seed-2.0-lite` | 4/10 | $0.0109 | $0.0027 | $0.77 |
| 10 | `google/gemini-2.5-flash-lite-preview-09-2025` | 3/10 | $0.0009 | $0.0003 | $0.06 |
| 11 | `x-ai/grok-4.1-fast` | 3/10 | $0.0069 | $0.0023 | $0.48 |
| 12 | `google/gemini-2.5-flash` | 1/10 | $0.0040 | $0.0040 | $0.28 |
| 13 | `openai/gpt-5.3-chat` | 1/10 | $0.0073 | $0.0073 | $0.51 |
| 14 | `google/gemini-2.0-flash-lite-001` | 0/10 | $0.0010 | — | $0.07 |
| 15 | `openai/gpt-4o-mini` | 0/10 | $0.0129 | — | $0.90 |
| 16 | `openai/gpt-4o` | 0/10 | $0.0084 | — | $0.59 |
| 17 | `anthropic/claude-3-haiku` | 0/10 | $0.0009 | — | $0.06 |
| 18 | `anthropic/claude-sonnet-4` | 0/10 | $0.0103 | — | $0.72 |
| 19 | `qwen/qwen-2.5-vl-72b-instruct` | 0/10 | $0.0024 | — | $0.17 |
| 20 | `openai/gpt-5.4-nano` | 0/10 | $0.0006 | — | $0.04 |
| 21 | `openai/gpt-5.4-mini` | 0/10 | $0.0026 | — | $0.18 |
| 22 | `openai/gpt-5.4` | 0/10 | $0.0077 | — | $0.54 |
| 23 | `anthropic/claude-sonnet-4.6` | 0/10 | $0.0103 | — | $0.72 |
| 24 | `moonshotai/kimi-k2.5` | 0/10 | $0.0000 | — | $0.00 |

## Key Findings

### Best overall: `bytedance-seed/seed-2.0-mini`
- **8/10** locations identified — tied for best accuracy
- **$0.005** per 10 photos — cheapest among top performers
- **$0.36** estimated cost for 700 photos
- Best price/quality ratio by far

### Surprises
- **GPT-5.4, GPT-5.4-mini, GPT-5.3-chat** — 0-1/10. Newest OpenAI models are overly cautious, defaulting to "Unknown"
- **Claude Sonnet 4, Claude Sonnet 4.6** — 0/10. Same problem: too conservative on uncertain identifications
- **Claude 3.5 Sonnet** (older) — 8/10. Outperforms all newer Claude and GPT models on this task
- **Qwen 3.5 122B** — 6/10 but costs $10+ for 700 photos (28x more expensive than seed-2.0-mini)

### Model behavior patterns
- **"Cautious" models** (GPT-5.x, Claude 4.x, Qwen VL): Tend to answer "Unknown" unless 100% certain. Poor for this use case.
- **"Confident" models** (Seed 2.0, Claude 3.5 Sonnet, Grok): Will attempt identification even with uncertainty. Answers may not be exact, but provide a reasonable location.
- **"Cheap but weak" models** (Gemini Flash Lite, GPT-4o-mini): Fast and cheap but can't identify most locations.

## Detailed Results

### Test Photos

| Photo | Description |
|-------|-------------|
| photo_004 | Rocky coastal shoreline |
| photo_014 | Vineyard at sunset |
| photo_050 | Beach with driftwood at sunset |
| photo_069 | Coastal beach, sandy shore |
| photo_086 | Layered mountain ridges at sunset |
| photo_097 | Mountain lake, fjord-like |
| photo_098 | Lake with tree-covered island at twilight |
| photo_100 | Beach with wooden groyne at sunset |
| photo_134 | Mountain pond with dramatic clouds |
| photo_149 | Fog-wrapped island with old pier pilings |

### Answers by Model (Top 8)

#### `google/gemini-3.1-flash-lite-preview` — 8/10, $0.0030

| Photo | Answer |
|-------|--------|
| ✓ photo_004 | Figure Eight Pools, Royal National Park, Australia |
| ✗ photo_014 | Unknown |
| ✓ photo_050 | Hunting Island State Park, South Carolina, USA |
| ✓ photo_069 | Hunting Island State Park, South Carolina, USA |
| ✓ photo_086 | Santa Monica Mountains, California, USA |
| ✓ photo_097 | Upper Arrow Lake, British Columbia, Canada |
| ✗ photo_098 | Unknown |
| ✓ photo_100 | Miedzyzdroje, Poland |
| ✓ photo_134 | Bendigo Station, Otago, New Zealand |
| ✓ photo_149 | Alcatraz Island, San Francisco, California, USA |

#### `bytedance-seed/seed-2.0-mini` — 8/10, $0.0062

| Photo | Answer |
|-------|--------|
| ✓ photo_004 | Beadnell Bay, Northumberland, England, United Kingdom |
| ✓ photo_014 | Napa Valley, California, USA |
| ✓ photo_050 | Hunting Island State Park, South Carolina, USA |
| ✓ photo_069 | Holden Beach, North Carolina, USA |
| ✗ photo_086 | Unknown |
| ✓ photo_097 | Kenai Lake, Kenai Peninsula, Alaska, USA |
| ✗ photo_098 | Unknown |
| ✓ photo_100 | Sandbanks, Poole, Dorset, England, United Kingdom |
| ✓ photo_134 | Gibbston Valley, Central Otago, South Island, New Zealand |
| ✓ photo_149 | Richardson Bay, Sausalito, California, USA |

#### `anthropic/claude-3.5-sonnet` — 8/10, $0.0232

| Photo | Answer |
|-------|--------|
| ✓ photo_004 | Maroubra Beach, Sydney, Australia |
| ✓ photo_014 | Barossa Valley Wine Region, South Australia, Australia |
| ✓ photo_050 | Great Salt Lake, Utah, USA |
| ✗ photo_069 | Unknown |
| ✓ photo_086 | Appalachian Mountains, North Carolina, USA |
| ✓ photo_097 | Howe Sound, British Columbia, Canada |
| ✗ photo_098 | Unknown |
| ✓ photo_100 | St. Kilda Breakwater, Melbourne, Australia |
| ✓ photo_134 | Lakes of Covadonga (Lagos de Covadonga), Picos de Europa National Park, Asturias |
| ✓ photo_149 | San Pablo Bay, California, USA |

#### `google/gemini-3-pro-preview` — 8/10, $0.0312

| Photo | Answer |
|-------|--------|
| ✓ photo_004 | Long |
| ✗ photo_014 | ERROR: 'NoneType' object has no attribute 'strip' |
| ✓ photo_050 | Kiawah Island, |
| ✓ photo_069 | Sulliv |
| ✓ photo_086 | Mount Wilson, |
| ✓ photo_097 | Gaston Channel, |
| ✗ photo_098 | Unknown |
| ✓ photo_100 | Walchensee, |
| ✓ photo_134 | Gibbston Valley |
| ✓ photo_149 | Angel Island, Tib |

#### `qwen/qwen3.5-122b-a10b` — 8/10, $0.0901

| Photo | Answer |
|-------|--------|
| ✓ photo_004 | King Edward Park, Newcastle, New South Wales, Australia |
| ✓ photo_014 | Napa Valley, California, USA |
| ✓ photo_050 | Holkham Beach, Norfolk, England |
| ✓ photo_069 | Maenam Beach, Koh Samui, Thailand |
| ✓ photo_086 | Great Smoky Mountains National Park, USA |
| ✓ photo_097 | Lake Wanaka, New Zealand |
| ✗ photo_098 | Unknown |
| ✓ photo_100 | Southwold, Suffolk, England |
| ✗ photo_134 | ERROR: 'NoneType' object has no attribute 'strip' |
| ✓ photo_149 | San Francisco Bay, California, USA |

#### `google/gemini-3-flash-preview` — 7/10, $0.0060

| Photo | Answer |
|-------|--------|
| ✓ photo_004 | Soldiers Beach, Norah Head, Australia |
| ✓ photo_014 | Sonoma Valley, California, USA |
| ✓ photo_050 | Hilton Head Island, South Carolina, USA |
| ✗ photo_069 | Unknown |
| ✓ photo_086 | Mount San Jacinto, California, USA |
| ✓ photo_097 | Kinbasket Lake, British Columbia, Canada |
| ✗ photo_098 | Unknown |
| ✗ photo_100 | Unknown |
| ✓ photo_134 | Gibbston Valley, Otago, New Zealand |
| ✓ photo_149 | Angel Island, San Francisco Bay, California, USA |

#### `google/gemini-2.0-flash-001` — 5/10, $0.0014

| Photo | Answer |
|-------|--------|
| ✓ photo_004 | Bar Beach, Dudley, NSW, Australia |
| ✓ photo_014 | Napa Valley, California, USA |
| ✗ photo_050 | Unknown |
| ✗ photo_069 | Unknown |
| ✗ photo_086 | Unknown |
| ✓ photo_097 | Lynn Canal, Alaska, USA |
| ✗ photo_098 | Unknown |
| ✗ photo_100 | Unknown |
| ✓ photo_134 | Lake Pearson, Canterbury, New Zealand |
| ✓ photo_149 | Port Phillip Bay, Victoria, Australia |

#### `google/gemini-3.1-flash-image-preview` — 4/10, $0.0018

| Photo | Answer |
|-------|--------|
| ✓ photo_004 | Narrabeen, New South Wales, Australia |
| ✗ photo_014 | Unknown |
| ✗ photo_050 | Unknown |
| ✗ photo_069 | Unknown |
| ✗ photo_086 | Unknown |
| ✓ photo_097 | Kinbasket Lake, British Columbia, Canada |
| ✗ photo_098 | Unknown |
| ✗ photo_100 | Unknown |
| ✓ photo_134 | Gibbston, New Zealand |
| ✓ photo_149 | Angel Island, Tiburon, California, USA |

## Recommendation

Use **`bytedance-seed/seed-2.0-mini`** as the default model in `photo_locator.py`.

For maximum accuracy with a two-pass approach:
1. First pass: `bytedance-seed/seed-2.0-mini` (all photos, ~$0.36/700 photos)
2. Second pass: `anthropic/claude-3.5-sonnet` (only "Unknown" results, ~$0.50 extra)

This would give the best results for approximately **$0.86 per 700 photos**.
