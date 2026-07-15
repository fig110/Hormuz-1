# UN Comtrade share-anchor query log

Query string, fetch timestamp (UTC), HTTP status, response sha256, extracted primaryValue. Full JSON not committed (public API, re-fetchable by query string); sha256 lets a reader verify reproducibility against a fresh fetch.

- `panama_lng_us_to_world`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=842&period=2023&partnerCode=0&cmdCode=271111&flowCode=M` | 2026-07-15T00:40:49Z | HTTP 200 | sha256 10b2b30f8a8fb4ee... | primaryValue=1004379476 netWgt=1533725546
- `panama_lng_us_to_china`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:40:50Z
- `panama_lng_us_to_japan`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=842&period=2023&partnerCode=392&cmdCode=271111&flowCode=M` | 2026-07-15T00:40:51Z | HTTP 200 | sha256 697b3d5cc2a92d2e... | primaryValue=0 netWgt=0
- `panama_lng_us_to_korea`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:40:53Z
- `panama_propane_us_to_world`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=842&period=2023&partnerCode=0&cmdCode=271112&flowCode=M` | 2026-07-15T00:40:53Z | HTTP 200 | sha256 afd413c2e9d154d3... | primaryValue=1785159514 netWgt=2781919992
- `panama_propane_us_to_china`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:40:55Z
- `panama_propane_us_to_japan`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:40:56Z
- `panama_propane_us_to_korea`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=842&period=2023&partnerCode=410&cmdCode=271112&flowCode=M` | 2026-07-15T00:40:56Z | HTTP 200 | sha256 26b093947f504a0a... | primaryValue=0 netWgt=0
- `panama_corn_us_to_world`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:40:59Z
- `panama_corn_us_to_china`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=842&period=2023&partnerCode=156&cmdCode=1005&flowCode=M` | 2026-07-15T00:40:59Z | HTTP 200 | sha256 a78d24e64a2cc87e... | primaryValue=135887 netWgt=77735
- `panama_corn_us_to_japan`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=842&period=2023&partnerCode=392&cmdCode=1005&flowCode=M` | 2026-07-15T00:41:01Z | HTTP 200 | sha256 65a09982fd54f109... | primaryValue=0 netWgt=0
- `panama_corn_us_to_korea`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:41:02Z
- `panama_soybean_us_to_world`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:41:03Z
- `panama_soybean_us_to_china`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=842&period=2023&partnerCode=156&cmdCode=1201&flowCode=M` | 2026-07-15T00:41:04Z | HTTP 200 | sha256 f1259a877d82f5b6... | primaryValue=2490569 netWgt=1277012
- `panama_soybean_us_to_japan`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:41:04Z
- `panama_soybean_us_to_korea`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:41:05Z
- `suez_crude_eu_from_world`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=97&period=2021&partnerCode=0&cmdCode=2709&flowCode=M` | 2026-07-15T00:41:06Z | HTTP 200 | sha256 d69b409ca7080c64... | primaryValue=458210583203 netWgt=59835319767
- `suez_crude_eu_from_saudi`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=97&period=2021&partnerCode=682&cmdCode=2709&flowCode=M` | 2026-07-15T00:41:12Z | HTTP 200 | sha256 225c1042b0792921... | primaryValue=23384564733 netWgt=46649296582
- `suez_crude_eu_from_iraq`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=97&period=2021&partnerCode=368&cmdCode=2709&flowCode=M` | 2026-07-15T00:41:15Z | HTTP 200 | sha256 9cc1e246db51d00d... | primaryValue=30483232641 netWgt=63531066416
- `suez_crude_eu_from_uae`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:41:16Z
- `suez_crude_eu_from_kuwait`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=97&period=2021&partnerCode=414&cmdCode=2709&flowCode=M` | 2026-07-15T00:41:17Z | HTTP 200 | sha256 4a510cfba5d6cf8d... | primaryValue=1729 netWgt=4324
- `suez_products_eu_from_world`: FAILED — HTTP Error 429: Too Many Requests | 2026-07-15T00:41:18Z
- `suez_products_eu_from_saudi`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=97&period=2021&partnerCode=682&cmdCode=2710&flowCode=M` | 2026-07-15T00:41:20Z | HTTP 200 | sha256 2581049e56e21278... | primaryValue=12617145131 netWgt=21447798633
- `suez_products_eu_from_uae`: `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=97&period=2021&partnerCode=784&cmdCode=2710&flowCode=M` | 2026-07-15T00:41:23Z | HTTP 200 | sha256 83fc171243bd735e... | primaryValue=7272565562 netWgt=11358982075
