import streamlit as st
import uuid
from services.supabase_client import fetch_table, insert_row, update_row
from services.bunny_service import upload_file

st.set_page_config(page_title="Exam Template", layout="wide")
st.title("Exam Template Editor")

# --------------------------------------------------------
# Helpers
# --------------------------------------------------------
def get_or_create_template():
    data = fetch_table("MobilityTestTemplate")
    if data and len(data) > 0:
        return data[0]
    new_template = {"pages": []}
    insert_row("MobilityTestTemplate", {"template": new_template})
    data = fetch_table("MobilityTestTemplate")
    return data[0]


def save_template():
    update_row("MobilityTestTemplate", template_id, {"template": st.session_state.template})
    st.success("✅ Template saved successfully!")


def upload_to_bunny(file, subfolder="exam"):
    """Upload file to Bunny CDN under the given subfolder"""
    if not file:
        return None
    return upload_file(file, file.name, f"{subfolder}")


def add_page():
    st.session_state.template["pages"].append({
        "id": len(st.session_state.template["pages"]) + 1,
        "title": "New Page",
        "goal": "",
        "dont": "",
        "category": "",
        "videoUrl": "",
        "scores": {"left_side": []},
        "results": {"type": "slider"},
        "instructions": []
    })


# --------------------------------------------------------
# Load Template
# --------------------------------------------------------
template_data = get_or_create_template()
template_id = template_data["id"]

if "template" not in st.session_state:
    st.session_state.template = template_data["template"]

template = st.session_state.template

# --------------------------------------------------------
# UI - Pages
# --------------------------------------------------------
st.subheader("📋 Exam Pages")

for i, page in enumerate(template["pages"]):
    page_key = f"page_{i}"
    with st.expander(f"📄 {page.get('title', f'Untitled {i+1}')}", expanded=False):

        # -------------------------
        # Title / Delete
        # -------------------------
        c1, c2 = st.columns([3, 1])
        page["title"] = c1.text_input(f"Title {i}", page.get("title", ""))
        if c2.button("🗑️ Delete Page", key=f"del_page_{page_key}"):
            template["pages"].pop(i)
            st.rerun()

        # -------------------------
        # Basic Info
        # -------------------------
        page["goal"] = st.text_input(f"Goal {i}", page.get("goal", ""))
        page["dont"] = st.text_input(f"Don't {i}", page.get("dont", ""))
        page["category"] = st.text_input(f"Category {i}", page.get("category", ""))

        # -------------------------
        # 🎬 Video Upload
        # -------------------------
        st.markdown("#### 🎥 Video Upload")

        if page.get("videoUrl"):
            st.markdown(
                f"""
                <div style='max-width:300px; margin-bottom:10px;'>
                    <video width='300' controls>
                        <source src='{page["videoUrl"]}' type='video/mp4'>
                        Your browser does not support the video tag.
                    </video>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("🗑️ Delete Video", key=f"del_vid_{page_key}"):
                page["videoUrl"] = ""
                st.rerun()

        video_file = st.file_uploader(
            f"Upload or replace video {i}",
            type=["mp4", "mov"],
            key=f"vid_{page_key}"
        )

        if video_file and st.button(f"Upload Video {i}", key=f"upload_vid_{page_key}"):
            url = upload_to_bunny(video_file, "exam")
            if url:
                page["videoUrl"] = url
                st.success("🎥 Video uploaded successfully.")
                st.rerun()

        # -------------------------
        # 📸 Score Images
        # -------------------------
        st.markdown("#### 📸 Score Images")

        # Current Images
        if page["scores"].get("left_side"):
            st.markdown("##### Current Images")
            img_cols = st.columns(6)
            for idx, img_url in enumerate(page["scores"]["left_side"]):
                with img_cols[idx % 6]:
                    st.image(img_url, width=100)
                    if st.button("🗑️", key=f"del_img_{page_key}_{idx}"):
                        page["scores"]["left_side"].pop(idx)
                        st.rerun()

        # Upload Slots (6 independent)
        st.markdown("##### Upload up to 6 New Images (in order)")
        slot_cols = st.columns(6)
        for j in range(6):
            with slot_cols[j]:
                slot_key = f"{page_key}_slot_{j}"
                file = st.file_uploader(
                    f"Image {j+1}",
                    type=["jpg", "png"],
                    key=f"file_{slot_key}"
                )
                if file and st.button(f"Upload {j+1}", key=f"btn_upload_{slot_key}"):
                    url = upload_to_bunny(file, "exam")
                    if url:
                        page["scores"]["left_side"].append(url)
                        st.image(url, width=100)
                        st.success("✅ Uploaded")
                        st.rerun()

        # -------------------------
        # 🧭 Results Type
        # -------------------------
        st.markdown("#### 🧭 Results Type")
        page["results"]["type"] = st.selectbox(
            f"Results Type {i}",
            ["slider", "radio"],
            index=["slider", "radio"].index(page["results"].get("type", "slider")),
            key=f"results_{page_key}"
        )

        # -------------------------
        # 📜 Instructions
        # -------------------------
        st.markdown("#### 📜 Instructions")

        for j, instr in enumerate(page.get("instructions", [])):
            instr_cols = st.columns([6, 1])
            page["instructions"][j] = instr_cols[0].text_input(
                f"Instruction {i}-{j}", instr, key=f"instr_{page_key}_{j}"
            )
            if instr_cols[1].button("🗑️", key=f"del_instr_{page_key}_{j}"):
                page["instructions"].pop(j)
                st.rerun()

        if st.button(f"➕ Add Instruction {i}", key=f"add_instr_{page_key}"):
            page["instructions"].append("")
            st.rerun()


# --------------------------------------------------------
# Add Page / Save
# --------------------------------------------------------
st.divider()

if st.button("➕ Add Page"):
    add_page()
    st.rerun()

st.divider()
st.button("💾 Save Template", on_click=save_template, use_container_width=True)
