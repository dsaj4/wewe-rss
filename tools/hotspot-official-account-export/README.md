# Hotspot Official Account Export

This tool exports group-scoped official account article data from a local WeWe RSS instance.

It is intentionally separate from WeWe RSS Prisma schema and migrations. It reads the existing feed endpoints and writes JSON/CSV files for downstream Hotspot Collector use.

## Config

Copy `config.example.json` and edit `groups`:

```json
{
  "base_url": "http://127.0.0.1:4000",
  "groups": [
    {
      "group": "AI research",
      "feeds": [
        {
          "feed_id": "MP_WXS_123456789",
          "account_name": "Example Official Account",
          "limit": 20
        }
      ]
    }
  ]
}
```

The old `companies/company` config shape is accepted for migration, but new configs should use `groups/group`.

## Commands

List feeds:

```text
python tools/hotspot-official-account-export/official_account_export.py list-feeds
```

Export articles:

```text
python tools/hotspot-official-account-export/official_account_export.py export-official-account-data --config tools/hotspot-official-account-export/config.example.json --output-root E:\Project\hotspot-collector-data\official-accounts
```

## Outputs

Each run writes:

```text
official_account_articles.json
official_account_articles.csv
feed_catalog.json
export_manifest.json
```

Runtime exports should stay outside Git.
