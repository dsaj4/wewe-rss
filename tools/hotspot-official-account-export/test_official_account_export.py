import importlib.util
import json
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("official_account_export.py")
SPEC = importlib.util.spec_from_file_location("official_account_export", MODULE_PATH)
assert SPEC and SPEC.loader
exporter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(exporter)


class FakeClient:
    def fetch_feed_catalog(self):
        return [{"id": "feed-1", "name": "Catalog Account"}]


def test_collect_official_account_articles_uses_groups():
    config = {
        "default_limit": 10,
        "groups": [
            {
                "group": "AI research",
                "feeds": [{"feed_id": "feed-1", "account_name": "Named Account", "limit": 2}],
            }
        ],
    }

    def fetcher(group_feed, limit, page, update):
        assert group_feed.group == "AI research"
        assert limit == 2
        assert page == exporter.DEFAULT_PAGE
        assert update is False
        return {
            "title": "Feed Title",
            "feed_url": "http://127.0.0.1:4000/feeds/feed-1.json",
            "home_page_url": "https://example.com",
            "items": [
                {
                    "id": "article-1",
                    "title": "Article title",
                    "url": "https://mp.weixin.qq.com/s/example",
                    "date_published": "2026-06-15T00:00:00Z",
                    "image": "https://example.com/cover.jpg",
                    "summary": "<p>summary</p>",
                    "content_html": "<p>content</p>",
                }
            ],
        }

    records, catalog = exporter.collect_official_account_articles(
        config,
        FakeClient(),
        exported_at="2026-06-15T12:00:00+00:00",
        feed_fetcher=fetcher,
    )

    assert catalog == [{"id": "feed-1", "name": "Catalog Account"}]
    assert records == [
        {
            "group": "AI research",
            "feed_id": "feed-1",
            "official_account": "Named Account",
            "article_id": "article-1",
            "title": "Article title",
            "article_url": "https://mp.weixin.qq.com/s/example",
            "published_at": "2026-06-15T00:00:00Z",
            "image_url": "https://example.com/cover.jpg",
            "summary_html": "<p>summary</p>",
            "content_html": "<p>content</p>",
            "source_feed_url": "http://127.0.0.1:4000/feeds/feed-1.json",
            "source_home_page_url": "https://example.com",
            "exported_at": "2026-06-15T12:00:00+00:00",
        }
    ]


def test_load_official_account_config_accepts_legacy_company_shape(tmp_path):
    config_path = tmp_path / "legacy.json"
    config_path.write_text(
        json.dumps(
            {
                "companies": [
                    {
                        "company": "Legacy Group",
                        "feed_ids": ["feed-1"],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    config = exporter.load_official_account_config(config_path)

    assert config["groups"] == [
        {
            "group": "Legacy Group",
            "feed_ids": ["feed-1"],
            "feeds": [],
        }
    ]


def test_export_official_account_data_writes_generic_output_names(tmp_path, monkeypatch):
    config_path = tmp_path / "config.json"
    config_path.write_text(
        json.dumps(
            {
                "groups": [
                    {
                        "group": "AI research",
                        "feed_ids": ["feed-1"],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    class ExportClient(FakeClient):
        def fetch_json_feed(self, feed_id, *, limit, page, update):
            return {
                "title": "Official Account",
                "items": [{"id": "article-1", "title": "Article", "url": "https://example.com"}],
            }

    monkeypatch.setattr(exporter, "WeWeRssClient", lambda base_url, timeout: ExportClient())
    paths = exporter.export_official_account_data(
        config_path=config_path,
        output_root=tmp_path / "out",
        run_label="fixed-run",
    )

    assert paths["json_path"].name == "official_account_articles.json"
    assert paths["csv_path"].name == "official_account_articles.csv"
    assert paths["manifest_path"].exists()
    assert "official_account_articles_json" in paths["manifest_path"].read_text(encoding="utf-8")
