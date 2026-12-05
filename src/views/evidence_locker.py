"""Additional Feature: Evidence Locker view with deletion controls."""

from __future__ import annotations

from pathlib import Path
import streamlit as st

from src.db import delete_evidence, list_evidence, save_evidence


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("Evidence Locker", icon=":material/folder_managed:", anchor=False)
    st.markdown(
        "Securely store screenshots, voice recordings, call notes, and UPI/Bank Transaction IDs (UTRs) "
        "with SHA-256 integrity hashes for cybercrime reporting (**1930** / **cybercrime.gov.in**). "
        "You have full control to delete any item at any time."
    )

    with st.expander("➕ Add New Evidence Record", expanded=False):
        with st.form("evidence_add_form"):
            c1, c2 = st.columns(2)
            with c1:
                title = st.text_input("Title*", placeholder="e.g., Fake CBI WhatsApp Notice")
                category = st.selectbox("Category", ["screenshot", "audio", "transaction_record", "transcript"])
                platform = st.text_input("Platform / App", placeholder="WhatsApp, PhonePe, SMS, Email")
            with c2:
                tx_id = st.text_input("Transaction ID / UTR (optional)")
                amount = st.text_input("Amount in INR (optional)")
                ev_file = st.file_uploader("Upload Evidence File (optional)", type=["png", "jpg", "jpeg", "webp", "wav", "mp3", "m4a", "txt", "pdf"])
            notes = st.text_area("Notes / Caller Phone Number / Suspect UPI ID (Never store PINs or OTPs)")
            submit = st.form_submit_button("Save to Evidence Locker", icon=":material/save:", type="primary", width="stretch")

        if submit:
            if not title.strip():
                st.error("Title is required.")
            else:
                fbytes = ev_file.read() if ev_file else None
                ev_id = save_evidence(
                    title=title,
                    category=category,
                    platform=platform,
                    transaction_id=tx_id,
                    amount_inr=amount,
                    notes=notes,
                    file_bytes=fbytes,
                    original_filename=ev_file.name if ev_file else "",
                    mime_type=ev_file.type if ev_file else "",
                )
                st.success(f"Evidence Record #{ev_id} saved.")
                st.rerun()

    st.markdown("---")
    items = list_evidence()
    if not items:
        st.info("Your Evidence Locker is currently empty. Saved screenshots, audio clips, and UTR logs will appear here.")
        return

    st.markdown(f"### Stored Evidence Records ({len(items)})")
    for item in items:
        with st.container():
            st.markdown(
                f"""
                <div class="ss-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <strong style="color:#67E8F9;">#{item['id']} · {item['title']}</strong>
                        <span style="color:#94A3B8;font-size:0.85rem;">{item['category'].upper()} · {item['created_at']}</span>
                    </div>
                    <div style="margin-top:0.4rem;color:#CBD5E1;font-size:0.9rem;">
                        <strong>Platform:</strong> {item['platform'] or '—'} |
                        <strong>UTR / Tx ID:</strong> <code>{item['transaction_id'] or '—'}</code> |
                        <strong>Amount:</strong> {item['amount_inr'] or '—'}
                    </div>
                    <div style="margin-top:0.25rem;color:#94A3B8;font-size:0.8rem;">
                        <strong>SHA-256:</strong> <code>{item['sha256_hash'][:32]}...</code>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if item["notes"]:
                st.caption(f"Notes: {item['notes']}")

            c_dl, c_del = st.columns([2, 1])
            file_path = Path(item["file_path"]) if item.get("file_path") else None
            with c_dl:
                if file_path and file_path.exists():
                    mime = item.get("mime_type") or ""
                    if mime.startswith("image/"):
                        with st.expander("Preview Image"):
                            st.image(
                                str(file_path),
                                width="stretch",
                                alt=f"Preserved evidence image for record {item['title']}",
                            )
                    elif mime.startswith("audio/"):
                        st.audio(str(file_path))
                    st.download_button(
                        "⬇️ Download Original File",
                        data=file_path.read_bytes(),
                        file_name=item.get("original_filename") or file_path.name,
                        mime=mime or "application/octet-stream",
                        key=f"ev_dl_{item['id']}",
                    )
            with c_del:
                if st.button("Delete Permanently", icon=":material/delete:", key=f"ev_del_{item['id']}", width="stretch"):
                    delete_evidence(item["id"])
                    st.success(f"Evidence #{item['id']} and its stored file were permanently deleted.")
                    st.rerun()
