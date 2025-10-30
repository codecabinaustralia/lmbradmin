import streamlit as st
import pandas as pd
import io
from services.supabase_client import fetch_table, insert_row, update_row, delete_row
from services.bunny_service import upload_file

st.set_page_config(page_title="Programs", layout="wide")

# ===================================================
# STYLES
# ===================================================
st.markdown("""
    <style>
    body { background-color: #f1f3f6; }
    .program-card {
        background: #fcfcfc;
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid #e2e2e2;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        transition: all 0.25s ease;
        display: flex;
        flex-direction: column;
        height: 100%;
    }
    .program-card:hover {
        box-shadow: 0 4px 18px rgba(0,0,0,0.08);
        transform: translateY(-3px);
    }
    .card-thumb {
        width: 100%;
        height: 200px;
        object-fit: cover;
        display: block;
        border-radius: 14px 14px 0 0;
    }
    .card-body {
        padding: 1rem 1.1rem;
        flex-grow: 1;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .program-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #fff;
        margin-bottom: 0.5rem;
    }
    .program-meta {
        color: #fff;
        font-size: 0.9rem;
        margin-bottom: 0.4rem;
    }
    .pro-badge {
        display: inline-block;
        background: #B9F227;
        color: black;
        padding: 2px 8px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.75rem;
        margin-left: 8px;
    }
    </style>
""", unsafe_allow_html=True)

# ===================================================
# TITLE & SESSION STATE
# ===================================================
st.title("🏁 Program Manager")

if "view" not in st.session_state:
    st.session_state.view = "cards"
if "selected_prog" not in st.session_state:
    st.session_state.selected_prog = None


# ===================================================
# DATA LOADING
# ===================================================
@st.cache_data(show_spinner=False)
def load_programs():
    return fetch_table("Program") or []

@st.cache_data(show_spinner=False)
def load_exercises():
    return fetch_table("Exercise") or []

@st.cache_data(show_spinner=False)
def load_equipment():
    return fetch_table("equipment") or []

def reload_data():
    st.cache_data.clear()
    st.session_state.view = "cards"
    st.session_state.selected_prog = None
    st.rerun()

programs = load_programs()
exercises = load_exercises()
equipment_items = load_equipment()

equipment_titles = [e["title"] for e in equipment_items if e.get("title")]
exercise_titles = [ex["title"] for ex in exercises if ex.get("title")]

df = pd.DataFrame(programs)

# ===================================================
# CARD VIEW
# ===================================================
if st.session_state.view == "cards":
    c1, c2 = st.columns([1, 1])
    with c1:
        st.button("➕ Add New Program", on_click=lambda: st.session_state.update(view="create"))
    with c2:
        st.button("🔄 Refresh", on_click=lambda: st.rerun())

    if df.empty:
        st.info("No programs found yet.")
    else:
        # ===================================================
        # SEARCH & FILTERS
        # ===================================================
        st.markdown("### 🔍 Search & Filter")
        c1, c2, c3, c4 = st.columns([2, 1, 1, 1])

        search = c1.text_input("Search by Title / Description", placeholder="Search programs...")
        featured_filter = c2.selectbox("Featured", ["All", "Yes", "No"])
        paid_filter = c3.selectbox("Paid (PRO)", ["All", "Yes", "No"])
        active_filter = c4.selectbox("Active", ["All", "Yes", "No"])

        filtered_df = df.copy()

        if search:
            filtered_df = filtered_df[
                filtered_df["title"].str.contains(search, case=False, na=False)
                | filtered_df["description"].str.contains(search, case=False, na=False)
            ]

        if featured_filter != "All":
            val = featured_filter == "Yes"
            filtered_df = filtered_df[filtered_df["is_featured"] == val]

        if paid_filter != "All":
            val = paid_filter == "Yes"
            filtered_df = filtered_df[filtered_df.get("paid", False) == val]

        if active_filter != "All":
            val = active_filter == "Yes"
            filtered_df = filtered_df[filtered_df.get("is_active", True) == val]

        # ===================================================
        # PROGRAM CARDS
        # ===================================================
        st.markdown("### 🎯 Programs")
        cols = st.columns(3)

        for idx, (_, prog) in enumerate(filtered_df.iterrows()):
            col = cols[idx % 3]
            with col:
                img_url = prog.get("image_url") or "https://placehold.co/600x400?text=No+Image"
                st.markdown('<div class="program-card">', unsafe_allow_html=True)
                st.markdown(f'<img src="{img_url}" class="card-thumb" />', unsafe_allow_html=True)
                st.markdown('<div class="card-body">', unsafe_allow_html=True)
                
                title_html = f"<div class='program-title'>{prog['title']}"
                if prog.get('paid'):
                    title_html += "<span class='pro-badge'>PRO</span>"
                title_html += "</div>"
                st.markdown(title_html, unsafe_allow_html=True)
                
                st.markdown(f"<div class='program-meta'>{prog.get('description', '')[:120]}...</div>", unsafe_allow_html=True)
                st.markdown(
                    f"<div class='program-meta'><b>Featured:</b> {'✅' if prog.get('is_featured') else '❌'} &nbsp;&nbsp; "
                    f"<b>Active:</b> {'✅' if prog.get('is_active', True) else '❌'}</div>",
                    unsafe_allow_html=True,
                )

                # if prog.get("duration"):
                #     st.markdown(f"<div class='program-meta'><b>Duration:</b> {prog['duration']}</div>", unsafe_allow_html=True)

                c1, c2 = st.columns(2)
                with c1:
                    if st.button("✏️ Edit", key=f"edit_{prog['id']}"):
                        st.session_state.selected_prog = prog.to_dict()
                        st.session_state.view = "edit"
                        st.rerun()
                with c2:
                    if st.button("🗑️ Delete", key=f"del_{prog['id']}"):
                        if st.session_state.get(f"confirm_{prog['id']}", False):
                            delete_row("Program", prog["id"])
                            st.success(f"✅ {prog['title']} deleted.")
                            reload_data()
                        else:
                            st.session_state[f"confirm_{prog['id']}"] = True
                            st.warning("⚠️ Click Delete again to confirm.")
                st.markdown('</div></div>', unsafe_allow_html=True)

# ===================================================
# CREATE VIEW
# ===================================================
if st.session_state.view == "create":
    st.button("⬅ Back", on_click=lambda: st.session_state.update(view="cards"))
    st.subheader("➕ Add New Program")

    title = st.text_input("Title")
    description = st.text_area("Description")
    
    # Image upload section
    st.markdown("### 📸 Program Image")
    upload_method = st.radio("Image Source", ["Upload File", "Use URL"])
    
    image_url = None
    if upload_method == "Upload File":
        uploaded_file = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png", "webp"])
        if uploaded_file:
            with st.spinner("Uploading to Bunny CDN..."):
                try:
                    # Convert to BytesIO for FTP upload
                    file_bytes = io.BytesIO(uploaded_file.getvalue())
                    image_url = upload_file(file_bytes, uploaded_file.name, folder="programs")
                    st.success(f"✅ Uploaded: {image_url}")
                    st.image(image_url, width=300)
                except Exception as e:
                    st.error(f"Upload failed: {e}")
    else:
        image_url = st.text_input("Image URL")
        if image_url:
            st.image(image_url, width=300)
    
    promo_video_url = st.text_input("Promo Video URL")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        is_paid = st.checkbox("Paid (PRO)?")
    with col2:
        is_featured = st.checkbox("Featured?")
    with col3:
        is_active = st.checkbox("Active?", value=True)
    
    show_sport_selection = st.checkbox("Show Sport Selection?", value=False)

    # Duration as dynamic list
    st.markdown("### ⏱️ Durations")
    
    if "create_durations" not in st.session_state:
        st.session_state.create_durations = [{"title": "4 Week Program", "minutes": 30}]
    
    durations = st.session_state.create_durations
    
    for i, dur in enumerate(durations):
        col1, col2, col3 = st.columns([3, 2, 1])
        with col1:
            dur["title"] = st.text_input(
                "Duration Title",
                value=dur.get("title", ""),
                key=f"create_dur_title_{i}",
                placeholder="e.g., 4 Week Program"
            )
        with col2:
            dur["minutes"] = st.number_input(
                "Minutes",
                min_value=1,
                max_value=240,
                value=dur.get("minutes", 30),
                key=f"create_dur_min_{i}"
            )
        with col3:
            st.write("")
            st.write("")
            if len(durations) > 1 and st.button("🗑️", key=f"create_dur_del_{i}"):
                durations.pop(i)
                st.rerun()
    
    if st.button("➕ Add Duration", key="create_add_duration"):
        durations.append({"title": "", "minutes": 30})
        st.rerun()

    linked_exercises = st.multiselect("Add Exercises", exercise_titles)
    linked_equipment = st.multiselect("Add Equipment", equipment_titles)

    if st.button("💾 Save Program", use_container_width=True):
        if not title:
            st.error("Title is required!")
        else:
            # Use the durations list directly
            insert_row("Program", {
                "title": title,
                "description": description,
                "image_url": image_url,
                "promo_video_url": promo_video_url,
                "paid": is_paid,
                "is_featured": is_featured,
                "is_active": is_active,
                "show_sport_selection": show_sport_selection,
                "duration": durations,
                "exercises": linked_exercises,
                "equipment": linked_equipment,
            })
            st.success("✅ Program added successfully.")
            # Clear durations for next create
            st.session_state.create_durations = [{"title": "4 Week Program", "minutes": 30}]
            reload_data()

# ===================================================
# EDIT VIEW
# ===================================================
elif st.session_state.view == "edit":
    prog = st.session_state.selected_prog
    if prog is None or not isinstance(prog, dict):
        st.session_state.view = "cards"
        st.rerun()

    st.button("⬅ Back to Programs", on_click=lambda: st.session_state.update(view="cards"))
    st.subheader(f"✏️ Edit Program — {prog['title']}")

    new_title = st.text_input("Title", prog.get("title", ""))
    new_description = st.text_area("Description", prog.get("description", ""))
    
    # Image upload/edit section
    st.markdown("### 📸 Program Image")
    current_image = prog.get("image_url", "")
    
    if current_image:
        st.image(current_image, width=300, caption="Current Image")
    
    upload_method = st.radio("Image Source", ["Keep Current", "Upload New File", "Use URL"])
    
    new_image = current_image
    if upload_method == "Upload New File":
        uploaded_file = st.file_uploader("Upload New Image", type=["jpg", "jpeg", "png", "webp"])
        if uploaded_file:
            with st.spinner("Uploading to Bunny CDN..."):
                try:
                    # Convert to BytesIO for FTP upload
                    file_bytes = io.BytesIO(uploaded_file.getvalue())
                    new_image = upload_file(file_bytes, uploaded_file.name, folder="programs")
                    st.success(f"✅ Uploaded: {new_image}")
                    st.image(new_image, width=300)
                except Exception as e:
                    st.error(f"Upload failed: {e}")
    elif upload_method == "Use URL":
        new_image = st.text_input("Image URL", current_image)
        if new_image:
            st.image(new_image, width=300)
    
    new_video = st.text_input("Promo Video URL", prog.get("promo_video_url", ""))
    
    col1, col2, col3 = st.columns(3)
    with col1:
        new_paid = st.checkbox("Paid (PRO)?", prog.get("paid", False))
    with col2:
        new_featured = st.checkbox("Featured?", prog.get("is_featured", False))
    with col3:
        new_active = st.checkbox("Active?", prog.get("is_active", True))
    
    new_show_sport_selection = st.checkbox("Show Sport Selection?", prog.get("show_sport_selection", False))

    # Duration as dynamic list
    current_duration = prog.get("duration", [])
    # Handle old format (single object) or new format (array)
    if isinstance(current_duration, dict):
        current_duration = [current_duration]
    elif not current_duration:
        current_duration = [{"title": "4 Week Program", "minutes": 30}]
    
    st.markdown("### ⏱️ Durations")
    
    if "edit_durations" not in st.session_state:
        st.session_state.edit_durations = current_duration.copy()
    
    durations = st.session_state.edit_durations
    
    for i, dur in enumerate(durations):
        col1, col2, col3 = st.columns([3, 2, 1])
        with col1:
            dur["title"] = st.text_input(
                "Duration Title",
                value=dur.get("title", ""),
                key=f"edit_dur_title_{i}",
                placeholder="e.g., 4 Week Program"
            )
        with col2:
            dur["minutes"] = st.number_input(
                "Minutes",
                min_value=1,
                max_value=240,
                value=int(dur.get("minutes", 30)),
                key=f"edit_dur_min_{i}"
            )
        with col3:
            st.write("")
            st.write("")
            if len(durations) > 1 and st.button("🗑️", key=f"edit_dur_del_{i}"):
                durations.pop(i)
                st.rerun()
    
    if st.button("➕ Add Duration", key="edit_add_duration"):
        durations.append({"title": "", "minutes": 30})
        st.rerun()

    current_exercises = [e for e in (prog.get("exercises") or []) if e in exercise_titles]
    new_exercises = st.multiselect("Linked Exercises", exercise_titles, default=current_exercises)

    current_equipment = [e for e in (prog.get("equipment") or []) if e in equipment_titles]
    new_equipment = st.multiselect("Linked Equipment", equipment_titles, default=current_equipment)

    if new_video:
        st.video(new_video)

    if st.button("💾 Save Changes", use_container_width=True):
        # Use the durations list directly
        update_row("Program", prog["id"], {
            "title": new_title,
            "description": new_description,
            "image_url": new_image,
            "promo_video_url": new_video,
            "paid": new_paid,
            "is_featured": new_featured,
            "is_active": new_active,
            "show_sport_selection": new_show_sport_selection,
            "duration": durations,
            "exercises": new_exercises,
            "equipment": new_equipment,
        })
        st.success("✅ Program updated successfully.")
        # Clear edit durations state
        if "edit_durations" in st.session_state:
            del st.session_state.edit_durations
        reload_data()