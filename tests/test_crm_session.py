from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from web_lead_automation.config import get_settings
from web_lead_automation.pages.CRM import filter_records
from web_lead_automation.storage.crm import LeadRepository, LeadStatus


PAGES = Path(__file__).resolve().parents[1] / "src/web_lead_automation/pages"


@pytest.fixture
def saved_crm(tmp_path, monkeypatch):
    db = tmp_path / "leads.sqlite3"
    monkeypatch.setenv("LEAD_DB_PATH", str(db))
    get_settings.cache_clear()
    repo = LeadRepository(db)
    repo.initialize()
    repo.track("sample-1", display_name="Örnek Kuaför")
    repo.track("sample-2", display_name="Other Business")
    repo.update_demo_url("sample-1", "https://example.com/demo/")
    yield repo
    get_settings.cache_clear()


def test_crm_filters_by_name_and_status(saved_crm):
    saved_crm.update_status("sample-1", LeadStatus.INTERESTED)
    assert [r.external_place_id for r in filter_records(saved_crm.list(), "  ÖRNEK ", [LeadStatus.INTERESTED])] == ["sample-1"]
    assert not filter_records(saved_crm.list(), "örnek", [LeadStatus.NEW])


def test_crm_new_session_lists_and_edits_persisted_records(saved_crm):
    app = AppTest.from_file(str(PAGES / "CRM.py")).run()
    assert not app.exception
    app.text_input[0].set_value("Örnek").run()
    assert not app.exception
    app.selectbox[1].select(LeadStatus.INTERESTED)
    app.text_area[0].set_value("CRM note")
    next(button for button in app.button if button.label == "CRM Kaydını Güncelle").click().run()
    assert not app.exception
    saved = saved_crm.get_by_place_id("sample-1")
    assert saved.status is LeadStatus.INTERESTED
    assert saved.note == "CRM note"
    assert saved.demo_url == "https://example.com/demo/"
    fresh = AppTest.from_file(str(PAGES / "CRM.py")).run()
    assert not fresh.exception
    assert any("INTERESTED" in str(row.value) for row in fresh.dataframe)


def test_outreach_without_search_can_record_and_reload_contact(saved_crm):
    app = AppTest.from_file(str(PAGES / "Outreach_Assistant.py")).run()
    assert not app.exception
    app.selectbox[0].select("sample-1").run()
    assert not app.exception
    assert any("https://example.com/demo/" in item.value for item in app.code)
    app.text_area[0].set_value("Test contact")
    app.selectbox[1].select("Yarın")
    next(button for button in app.button if button.label == "CONTACTED + İletişimi Kaydet").click().run()
    assert not app.exception
    saved = saved_crm.get_by_place_id("sample-1")
    assert saved.status is LeadStatus.CONTACTED
    assert saved.contact_note == "Test contact"
    assert saved.last_contact_at is not None
    assert saved.follow_up_at > saved.last_contact_at
    fresh = AppTest.from_file(str(PAGES / "Outreach_Assistant.py")).run()
    assert not fresh.exception
    fresh.selectbox[0].select("sample-1").run()
    assert fresh.text_area[0].value == "Test contact"
    assert any("https://example.com/demo/" in item.value for item in fresh.code)
