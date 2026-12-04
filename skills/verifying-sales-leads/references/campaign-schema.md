# Campaign schema

Use this structure when campaign settings need to be saved or reused.

```json
{
  "id": "campaign-id",
  "research_mode": "standard",
  "product": {
    "name": "",
    "description": "",
    "keywords": []
  },
  "market": {
    "name": "",
    "keywords": [],
    "activity_evidence": "sales_shipping_customers_warehouse_or_office"
  },
  "product_evidence": {
    "rule": "can_use",
    "summary_ja": "",
    "by_buyer_type": {},
    "prescreen_keywords": []
  },
  "objective": "find_distributors",
  "buyer_types": [
    {
      "name": "",
      "keywords": []
    }
  ],
  "secondary_buyer_types": [],
  "excluded_types": [],
  "excluded_companies": [],
  "contact_preference": "public_email_then_optional_form",
  "target_accepted": 50,
  "max_candidates": 100,
  "batch_size": 50,
  "max_pages_per_company": 5
}
```

Suggested `objective` values include `find_importers`, `find_distributors`, `find_wholesalers`, `find_retailers`, `find_hospitality_buyers`, `find_manufacturing_partners`, `find_sales_agents`, `find_strategic_partners`, and `market_landscape`.

Suggested `market.activity_evidence` values are:

- `sales_shipping_customers_warehouse_or_office`: sales, shipping, customers, warehouse, or office in the target market
- `office_required`: a target-market address or office is mandatory
- `explicit_sales_or_distribution`: explicit sales or distribution in the market; an English-language site alone is insufficient

`product_evidence` is required and is decided with the user in every intake (see references/intake-interview.md, 第3回). It defines what the `product` claim must show:

- `already_handles`: the company already sells, serves or distributes the product (or its category). Prescreen uses `product.keywords` only.
- `can_use`: the company is a type of business that can use the product (for example a cafe's drink menu for matcha). The product itself need not appear. Prescreen also accepts `prescreen_keywords`, and `by_buyer_type` records what counts for each buyer type.

`judgment_rules` (array of short Japanese sentences) records the per-campaign answers to the intake's judgment-definition checklist (business scope, chains, market-evidence granularity, competitors, operating status, third-party sources, industry-specific issues). Pass them verbatim to every assessor; add new rules only after asking the user.

`summary_ja` is the one-paragraph Japanese definition shown to assessors. Scripts refuse a campaign without this block, so an assessor can never silently choose the strictest reading.

`secondary_buyer_types` are allowed only when the user accepts adjacent roles. `contact_preference` guides collection but never replaces the three-evidence acceptance gate.

`excluded_types` は単なる検索メモではなく、各候補で明示確認する合否条件である。評価JSONには、ここにある全項目と同じ文字列の `exclusion_checks` を作る。確認漏れや `unclear` が1つでもあれば `accepted` にしない。特に卸・販売会社を探す場合は、自社製造会社を除外するのか、製造と販売を兼ねる会社を許容するのかをヒアリングで分けて記録する。

`research_mode` controls only how work is divided and persisted:

- `standard`: up to 50 accepted companies and 100 checked candidates.
- `batch`: up to 1,000 accepted companies and 5,000 checked candidates. `batch_size` defaults to 50 and may be 1–100.

`max_candidates` must be at least `target_accepted`. For a large campaign, use five times the accepted target as a starting ceiling when the likely acceptance rate is unknown. `max_pages_per_company` must not exceed 5 in either mode. Campaign fields guide discovery and evaluation; they never lower the three-evidence acceptance gate.

## 海外展開パートナーを探す場合

`find_expansion_partners` は商材未定でも使える。調査の目的と対象国を先に決め、1キャンペーンを1カ国にする。既存の `market.name` と `market.keywords` は必要。商品名・商品検索語と `buyer_types` は任意で、特定商材があれば通常どおり検索に使う。次の設定をキャンペーンに追加する。

```json
{
  "objective": "find_expansion_partners",
  "market": {"name": "ドイツ", "keywords": ["Germany", "Deutschland"]},
  "partner_requirements": {
    "scope": "業界横断。食品を扱う流通会社と、表示などに対応する進出支援会社を調べる",
    "roles": ["import_wholesale", "sales_representation", "regulatory_support", "market_entry_support"],
    "market_terms": ["Germany", "Deutschland", "German", "ドイツ", "Frankfurt am Main"],
    "local_required_roles": []
  }
}
```

- `scope` は依頼者と合意した商材・業界の範囲や任せたい仕事。商材や業界を限定しない場合も、任せたい仕事を具体的に書く。
- `roles` は採用できる役割。コードは `import_wholesale`（輸入・卸）、`sales_representation`（販売代理・販路開拓）、`regulatory_support`（規制対応支援）、`market_entry_support`（進出支援）。
- `market_terms` は対象国を特定できる原語・表記・明確な都市名。対象国の証拠原文にいずれかが必要。EUや欧州全般のように対象国を特定できない語は入れない。
- `local_required_roles` は、依頼者が現地拠点を必須とした役割だけを入れる。現地優先と現地必須を区別する。事例や日本からの調達実績を必須にする合意がある場合は、`scope` と `judgment_rules` に記録する。
