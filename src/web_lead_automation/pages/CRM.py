"""Work with persisted leads without a Places request or search session."""

from __future__ import annotations

from datetime import datetime
from typing import Iterable

import streamlit as st

from web_lead_automation.config import get_settings
from web_lead_automation.dashboard import SELECTED_PLACE_SESSION_KEY
from web_lead_automation.storage.crm import LeadRepository, LeadStatus, TrackedLead


def filter_records(
    records: Iterable[TrackedLead], query: str, statuses: Iterable[LeadStatus]
) -> tuple[TrackedLead, ...]:
    needle = query.strip().casefold().replace("i\u0307", "i")
    allowed = set(statuses)
    return tuple(
        lead for lead in records
        if lead.status in allowed
        and needle in (lead.display_name or lead.external_place_id).casefold().replace("i\u0307", "i")
    )


def format_time(value: datetime | None) -> str:
    return value.strftime("%Y-%m-%d %H:%M UTC") if value else "—"


def main() -> None:
    st.set_page_config(page_title="Müşteri Yönetimi", layout="wide")
    st.title("Müşteri Yönetimi")
    st.caption("Kayıtlı müşterileri Google Places sorgusu yapmadan yönet.")
    if st.session_state.pop("crm_saved", False):
        st.success("CRM kaydı güncellendi.")

    repository = LeadRepository(get_settings().lead_db_path)
    repository.initialize()
    records = repository.list()
    query = st.text_input("İşletme adıyla ara")
    statuses = st.multiselect("CRM durumu", list(LeadStatus), default=list(LeadStatus))
    visible = filter_records(records, query, statuses)
    st.caption(f"{len(visible)} / {len(records)} kayıt")
    if not visible:
        st.info("Eşleşen kayıt yok. Yeni adaylar için Dashboard üzerinden arama yap.")
        return

    st.dataframe([
        {"İşletme": lead.display_name or lead.external_place_id,
         "Durum": lead.status.value, "Demo": bool(lead.demo_url),
         "Son iletişim": format_time(lead.last_contact_at),
         "Takip": format_time(lead.follow_up_at)}
        for lead in visible
    ], hide_index=True, use_container_width=True)

    by_id = {lead.external_place_id: lead for lead in visible}
    ids = list(by_id)
    preferred = st.session_state.get(SELECTED_PLACE_SESSION_KEY)
    selected_id = st.selectbox(
        "Kayıt seç", ids, index=ids.index(preferred) if preferred in by_id else 0,
        format_func=lambda key: f"{by_id[key].display_name or key} - {by_id[key].status.value}",
    )
    lead = by_id[selected_id]
    st.session_state[SELECTED_PLACE_SESSION_KEY] = selected_id
    st.subheader(lead.display_name or selected_id)
    st.write(f"**Son iletişim:** {format_time(lead.last_contact_at)}")
    st.write(f"**Planlı takip:** {format_time(lead.follow_up_at)}")
    st.write("**Son görüşme notu:**", lead.contact_note or "—")
    if lead.demo_url:
        st.link_button("Paylaşılabilir Demoyu Aç", lead.demo_url)
    if st.button("Satış asistanında aç"):
        st.switch_page("pages/Outreach_Assistant.py")

    with st.form(f"crm_edit_{selected_id}"):
        status = st.selectbox("Durum", list(LeadStatus), index=list(LeadStatus).index(lead.status))
        note = st.text_area("CRM notu", value=lead.note)
        submitted = st.form_submit_button("CRM Kaydını Güncelle")
    if submitted:
        repository.update(selected_id, status=status, note=note)
        st.session_state["crm_saved"] = True
        st.rerun()


if __name__ == "__main__":
    main()
