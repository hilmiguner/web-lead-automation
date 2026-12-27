from datetime import datetime, timezone

from web_lead_automation.dashboard import (
    ai_content_session_key,
    apply_tracked_state,
    demo_path_session_key,
    demo_preview_session_key,
    filter_leads,
    find_lead_by_place_id,
    lead_detail_label,
    lead_rows,
    parse_known_services,
    replace_result_lead,
    resolve_location_query,
    resolve_sector_query,
)
from web_lead_automation.services.lead_history import (
    LeadSearchWithHistoryResult,
    LeadWithHistory,
)
from web_lead_automation.services.places import Place
from web_lead_automation.services.scoring import LeadScore, ScoreReason
from web_lead_automation.services.website_filter import WebsiteStatus
from web_lead_automation.storage.crm import LeadStatus, TrackedLead


def _lead(
    *,
    place_id: str = "place-1",
    name: str = "Örnek Kuaför",
    status: LeadStatus = LeadStatus.NEW,
    seen_before: bool = False,
    note: str = "",
    score: int = 100,
    phone: str | None = "0224 000 00 00",
    website_status: WebsiteStatus = WebsiteStatus.NO_WEBSITE_LISTED,
) -> LeadWithHistory:
    now = datetime.now(timezone.utc)
    return LeadWithHistory(
        lead=LeadScore(
            place=Place(
                place_id=place_id,
                display_name=name,
                formatted_address="Gemlik, Bursa",
                national_phone_number=phone,
                rating=4.7,
                user_rating_count=120,
                types=("hair_salon",),
                google_maps_uri="https://maps.google.com/example",
            ),
            score=score,
            website_status=website_status,
            reasons=(ScoreReason("website", 40, "No website (+40)."),),
        ),
        seen_before=seen_before,
        status=status,
        note=note,
        first_seen_at=now,
        updated_at=now,
        was_contacted=status is not LeadStatus.NEW,
        is_closed=status in {LeadStatus.WON, LeadStatus.LOST},
    )


def test_resolve_sector_query_uses_preset_mapping() -> None:
    assert resolve_sector_query("Kuaför / Berber", "") == "kuaför berber"


def test_resolve_sector_query_uses_custom_value() -> None:
    assert resolve_sector_query("Özel sektör yaz", " veteriner ") == "veteriner"


def test_resolve_location_query_uses_custom_value() -> None:
    assert resolve_location_query("Özel bölge yaz", " Mudanya Bursa ") == "Mudanya Bursa"


def test_parse_known_services_normalizes_and_deduplicates() -> None:
    assert parse_known_services(
        " Saç kesimi, Sakal tıraşı\nsaç kesimi; Fön "
    ) == ("Saç kesimi", "Sakal tıraşı", "Fön")


def test_ai_content_session_key_is_scoped_to_place() -> None:
    assert ai_content_session_key("place-123") == "ai_content:place-123"


def test_demo_path_session_key_is_scoped_to_place() -> None:
    assert demo_path_session_key("place-123") == "demo_path:place-123"


def test_demo_preview_session_key_is_scoped_to_place() -> None:
    assert demo_preview_session_key("place-123") == "demo_preview_open:place-123"


def test_lead_rows_exposes_sales_columns_without_persisting_place_data() -> None:
    row = lead_rows((_lead(),))[0]

    assert row["Skor"] == 100
    assert row["İşletme"] == "Örnek Kuaför"
    assert row["Website"] == "Listelenmiyor"
    assert row["CRM"] == "NEW"
    assert row["Daha Önce Görüldü"] == "Hayır"
    assert row["Place ID"] == "place-1"


def test_lead_rows_marks_previously_seen_leads() -> None:
    row = lead_rows((_lead(seen_before=True),))[0]
    assert row["Daha Önce Görüldü"] == "Evet"


def test_filter_leads_applies_minimum_score() -> None:
    strong = _lead(place_id="strong", score=90)
    weak = _lead(place_id="weak", score=55)

    filtered = filter_leads((strong, weak), min_score=70)

    assert [item.lead.place.place_id for item in filtered] == ["strong"]


def test_filter_leads_can_require_phone_number() -> None:
    with_phone = _lead(place_id="with-phone")
    without_phone = _lead(place_id="without-phone", phone=None)

    filtered = filter_leads((with_phone, without_phone), phone_only=True)

    assert [item.lead.place.place_id for item in filtered] == ["with-phone"]


def test_filter_leads_can_filter_crm_statuses() -> None:
    new = _lead(place_id="new", status=LeadStatus.NEW)
    interested = _lead(place_id="interested", status=LeadStatus.INTERESTED)
    won = _lead(place_id="won", status=LeadStatus.WON)

    filtered = filter_leads(
        (new, interested, won),
        statuses=(LeadStatus.INTERESTED, LeadStatus.WON),
    )

    assert [item.lead.place.place_id for item in filtered] == ["interested", "won"]


def test_filter_leads_can_require_no_website_status() -> None:
    no_website = _lead(place_id="no-site")
    has_website = _lead(
        place_id="has-site",
        website_status=WebsiteStatus.HAS_WEBSITE,
    )

    filtered = filter_leads((no_website, has_website), website_only=True)

    assert [item.lead.place.place_id for item in filtered] == ["no-site"]
    assert len(filter_leads((no_website, has_website), website_only=False)) == 2


def test_filter_leads_preserves_existing_ranking_order() -> None:
    first = _lead(place_id="first", score=95)
    second = _lead(place_id="second", score=85)
    third = _lead(place_id="third", score=75)

    filtered = filter_leads((first, second, third), min_score=80)

    assert [item.lead.place.place_id for item in filtered] == ["first", "second"]


def test_lead_detail_label_includes_name_score_and_status() -> None:
    label = lead_detail_label(_lead(status=LeadStatus.INTERESTED))
    assert label == "Örnek Kuaför — 100/100 — INTERESTED"


def test_find_lead_by_place_id_returns_matching_item() -> None:
    first = _lead(place_id="place-1")
    second = _lead(place_id="place-2", name="İkinci İşletme")

    assert find_lead_by_place_id((first, second), "place-2") is second
    assert find_lead_by_place_id((first, second), "missing") is None


def test_apply_tracked_state_refreshes_crm_flags_and_note() -> None:
    item = _lead()
    now = datetime.now(timezone.utc)
    tracked = TrackedLead(
        id=1,
        external_place_id="place-1",
        status=LeadStatus.WON,
        note="Site sold",
        created_at=now,
        updated_at=now,
    )

    updated = apply_tracked_state(item, tracked)

    assert updated.status is LeadStatus.WON
    assert updated.note == "Site sold"
    assert updated.was_contacted is True
    assert updated.is_closed is True
    assert updated.updated_at == now


def test_replace_result_lead_preserves_order_and_pagination() -> None:
    first = _lead(place_id="place-1")
    second = _lead(place_id="place-2", name="İkinci İşletme")
    result = LeadSearchWithHistoryResult(
        leads=(first, second),
        next_page_token="next-token",
    )
    updated_second = _lead(
        place_id="place-2",
        name="İkinci İşletme",
        status=LeadStatus.CONTACTED,
        note="Called",
    )

    updated_result = replace_result_lead(result, updated_second)

    assert [item.lead.place.place_id for item in updated_result.leads] == [
        "place-1",
        "place-2",
    ]
    assert updated_result.leads[1].status is LeadStatus.CONTACTED
    assert updated_result.leads[1].note == "Called"
    assert updated_result.next_page_token == "next-token"


def test_v24_dashboard_verified_services_reopen_clear_and_regenerate(tmp_path):
    import json
    from streamlit.testing.v1 import AppTest
    from web_lead_automation.demo import DemoGenerationRequest, DemoGenerator
    from web_lead_automation.services.ai_content import DemoAIContent, GeneratedService

    content = DemoAIContent(
        tone="Sade", hero_title="Saç kesimi hakkında bilgi alın",
        hero_text="Gemlik'te seçenekleri inceleyin.",
        about_text="Saç kesimi seçenekleri hakkında doğrudan bilgi alın.",
        services=(
            GeneratedService(title="Saç kesimi", description="Saç kesimi hakkında bilgi alın."),
            GeneratedService(title="Sakal bakımı", description="Sakal bakımı hakkında bilgi alın."),
            GeneratedService(title="Fön", description="Fön hakkında doğrudan bilgi alın."),
        ),
        primary_cta_text="İletişime geçin", secondary_cta_text="Telefonla görüşün",
        seo_title="Örnek Kuaför", seo_description="Sentetik site önizlemesi.", content_notes=(),
    )
    demos = tmp_path / "demos"
    verified = ("Saç kesimi", "Sakal tıraşı", "Fön")
    generated = DemoGenerator(demos).generate(DemoGenerationRequest(
        external_place_id="place-1", business_name="Örnek Kuaför", sector="kuaför berber",
        content=content, phone_number="0224 000 00 00", layout="hair_editorial",
        known_services=verified,
    ))
    app = f"""
from pathlib import Path
from test_dashboard import _lead
from web_lead_automation.dashboard import _render_ai_content_draft
from web_lead_automation.config import Settings
from web_lead_automation.storage.crm import LeadRepository
settings = Settings(_env_file=None, app_env="test", lead_db_path=Path({str(tmp_path / 'crm.sqlite3')!r}),
                    demo_output_path=Path({str(demos)!r}), google_places_api_key=None, openai_api_key=None,
                    netlify_auth_token=None, netlify_site_id=None)
repository = LeadRepository(settings.lead_db_path)
repository.initialize()
_render_ai_content_draft(_lead(), settings, repository)
"""
    key = "ai_known_services_place-1"
    expected = ", ".join(verified)
    at = AppTest.from_string(app, default_timeout=15).run()
    assert not at.exception
    assert at.text_area(key=key).value == expected
    at.text_area(key=key).set_value("").run()
    at.button(key="generate_demo_place-1").click().run()
    assert not at.exception and not at.error
    assert 'class="service-figure"' not in generated.index_path.read_text(encoding="utf-8")
    assert json.loads(generated.manifest_path.read_text(encoding="utf-8"))["known_services"] == []
    at = AppTest.from_string(app, default_timeout=15).run()
    assert at.text_area(key=key).value == ""
    at.text_area(key=key).set_value(expected).run()
    at.button(key="generate_demo_place-1").click().run()
    assert not at.exception and not at.error
    assert generated.index_path.read_text(encoding="utf-8").count('class="service-figure"') == 3
    assert AppTest.from_string(app, default_timeout=15).run().text_area(key=key).value == expected


def test_v25_gallery_and_visual_set_controls_roundtrip(tmp_path):
    import json
    from streamlit.testing.v1 import AppTest
    from web_lead_automation.demo import DemoGenerationRequest, DemoGenerator
    from web_lead_automation.demo.layout import DemoLayout, HairVisualSet
    from web_lead_automation.services.ai_content import DemoAIContent, GeneratedService
    content=DemoAIContent(
        tone="Sade", hero_title="Saç kesimi hakkında bilgi alın",
        hero_text="Gemlik'te seçenekleri inceleyin.",
        about_text="Seçenekler hakkında doğrudan bilgi alın.",
        services=(
            GeneratedService(title="Saç kesimi",description="Saç kesimi hakkında bilgi alın."),
            GeneratedService(title="Sakal bakımı",description="Sakal bakımı hakkında bilgi alın."),
            GeneratedService(title="Fön",description="Fön hakkında bilgi alın."),
        ),
        primary_cta_text="İletişime geçin", secondary_cta_text="Telefonla görüşün",
        seo_title="Örnek Kuaför", seo_description="Sentetik site önizlemesi.", content_notes=(),
    )
    demos=tmp_path/"demos"
    generated=DemoGenerator(demos).generate(DemoGenerationRequest(
        external_place_id="place-1", business_name="Örnek Kuaför", sector="kuaför berber",
        content=content, phone_number="0224 000 00 00", layout="hair_studio",
        visual_set="warm", gallery_enabled=False,
    ))
    app=f"""
from pathlib import Path
from test_dashboard import _lead
from web_lead_automation.dashboard import _render_ai_content_draft
from web_lead_automation.config import Settings
from web_lead_automation.storage.crm import LeadRepository
s=Settings(_env_file=None, app_env="test", lead_db_path=Path({str(tmp_path/'crm.sqlite3')!r}),
           demo_output_path=Path({str(demos)!r}), google_places_api_key=None, openai_api_key=None,
           netlify_auth_token=None, netlify_site_id=None)
r=LeadRepository(s.lead_db_path); r.initialize()
_render_ai_content_draft(_lead(),s,r)
"""
    def fresh():
        return AppTest.from_string(app,default_timeout=15).run()
    at=fresh()
    assert not at.exception
    vk="demo_visual_set_place-1"; gk="demo_gallery_place-1"
    assert at.selectbox(key=vk).value is HairVisualSet.WARM
    assert at.checkbox(key=gk).value is False
    at.selectbox(key=vk).select(HairVisualSet.ATELIER).run()
    at.checkbox(key=gk).check().run()
    at.button(key="generate_demo_place-1").click().run()
    assert not at.exception and not at.error
    assert 'id="gallery"' in generated.index_path.read_text(encoding="utf-8")
    at=fresh()
    assert at.selectbox(key=vk).value is HairVisualSet.ATELIER
    assert at.checkbox(key=gk).value is True
    at.checkbox(key=gk).uncheck().run()
    at.button(key="generate_demo_place-1").click().run()
    assert 'id="gallery"' not in generated.index_path.read_text(encoding="utf-8")
    at=fresh()
    assert at.checkbox(key=gk).value is False
    at.selectbox(key="demo_layout_place-1").select(DemoLayout.CLASSIC).run()
    at.button(key="generate_demo_place-1").click().run()
    payload=json.loads(generated.manifest_path.read_text(encoding="utf-8"))
    assert payload["visual_set"]=="warm" and payload["gallery_enabled"] is False
    assert 'data-visual-set' not in generated.index_path.read_text(encoding="utf-8")
