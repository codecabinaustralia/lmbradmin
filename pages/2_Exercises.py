import streamlit as st
import pandas as pd
import io
from services.supabase_client import fetch_table, insert_row, update_row, delete_row
from services.bunny_service import upload_file

st.set_page_config(page_title="Exercises", layout="wide")

# ========================= STYLES =========================
st.markdown("""
    <style>
    body { background-color: #f1f3f6; }
    .exercise-card {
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
    .exercise-card:hover {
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
    .card-body { padding: 1rem 1.1rem; flex-grow: 1; }
    .exercise-title { font-size: 1.05rem; font-weight: 600; color: #333; margin-bottom: 0.4rem; }
    .exercise-meta { color: #555; font-size: 0.9rem; margin-bottom: 0.4rem; }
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

st.title("💪 Exercise Manager")

# ========================= SESSION STATE =========================
if "view" not in st.session_state:
    st.session_state.view = "cards"  # cards | create | edit
if "selected_ex" not in st.session_state:
    st.session_state.selected_ex = None


# ========================= DATA LOADERS =========================
@st.cache_data(show_spinner=False)
def load_exercises():
    return fetch_table("Exercise") or []

@st.cache_data(show_spinner=False)
def load_focus_areas():
    items = fetch_table("FocusAreas") or []
    return [i["title"] for i in items if i.get("title")]

@st.cache_data(show_spinner=False)
def load_sports():
    items = fetch_table("sports") or []
    return [i["title"] for i in items if i.get("title")]

@st.cache_data(show_spinner=False)
def load_equipment():
    items = fetch_table("equipment") or []
    return [i["title"] for i in items if i.get("title")]


def reload_data():
    st.cache_data.clear()
    st.session_state.view = "cards"
    st.session_state.selected_ex = None
    st.rerun()


# ========================= LOAD DATA =========================
exercises = load_exercises()
df = pd.DataFrame(exercises)

focus_area_options = load_focus_areas() or ["Hips", "Shoulders", "Spine", "Core"]
sport_options = load_sports() or ["Yoga", "CrossFit", "Running"]
equipment_options = load_equipment() or ["Mat", "Bar", "Foam Roller"]

# ==============================================================
# CARD VIEW
# ==============================================================
if st.session_state.view == "cards":
    st.button("➕ Add New Exercise", on_click=lambda: st.session_state.update(view="create"))

    if df.empty:
        st.info("No exercises found yet.")
    else:
        # --- FILTERS ---
        st.markdown("### 🔍 Search & Filter")
        c1, c2, c3, c4, c5 = st.columns([2, 1, 1, 1, 1])
        search = c1.text_input("Search by Title", placeholder="Type part of a title...")
        diff_filter = c2.selectbox("Difficulty", ["All", "beginner", "intermediate", "advanced"])
        paid_filter = c3.selectbox("Paid (PRO)", ["All", "Yes", "No"])
        focus_filter = c4.text_input("Focus Area (contains)")
        sport_filter = c5.text_input("Sport (contains)")

        filtered_df = df.copy()
        if search:
            filtered_df = filtered_df[filtered_df["title"].str.contains(search, case=False, na=False)]
        if diff_filter != "All":
            filtered_df = filtered_df[filtered_df["difficulty_level"] == diff_filter]
        if paid_filter != "All":
            val = paid_filter == "Yes"
            filtered_df = filtered_df[filtered_df.get("paid", False) == val]
        if focus_filter:
            filtered_df = filtered_df[
                filtered_df["focus_areas"].astype(str).str.contains(focus_filter, case=False)
            ]
        if sport_filter:
            filtered_df = filtered_df[
                filtered_df["sports"].astype(str).str.contains(sport_filter, case=False)
            ]

        # --- CARDS GRID ---
        st.markdown("### 🧩 Exercises")
        cols = st.columns(3)
        for idx, (_, ex) in enumerate(filtered_df.iterrows()):
            col = cols[idx % 3]
            with col:
                thumb_url = ex.get("image_url") or "https://placehold.co/600x400?text=No+Thumbnail"
                st.markdown('<div class="exercise-card">', unsafe_allow_html=True)
                st.markdown(f'<img src="{thumb_url}" class="card-thumb" />', unsafe_allow_html=True)
                st.markdown('<div class="card-body">', unsafe_allow_html=True)
                
                title_html = f"<div class='exercise-title'>{ex['title']}"
                if ex.get('paid'):
                    title_html += "<span class='pro-badge'>PRO</span>"
                title_html += "</div>"
                st.markdown(title_html, unsafe_allow_html=True)
                
                st.caption(ex.get("stimulus", ""))
                st.markdown(f"<div class='exercise-meta'><b>Difficulty:</b> {ex.get('difficulty_level', 'N/A').capitalize()}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='exercise-meta'><b>Focus Areas:</b> {', '.join(ex.get('focus_areas', [])) or '-'}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='exercise-meta'><b>Equipment:</b> {', '.join(ex.get('equipment', [])) or '-'}</div>", unsafe_allow_html=True)

                c1, c2 = st.columns(2)
                with c1:
                    if st.button("✏️ Edit", key=f"edit_{ex['id']}"):
                        st.session_state.selected_ex = ex.to_dict()
                        st.session_state.view = "edit"
                        st.rerun()
                with c2:
                    if st.button("🗑️ Delete", key=f"del_{ex['id']}"):
                        if st.session_state.get(f"confirm_{ex['id']}", False):
                            delete_row("Exercise", ex["id"])
                            st.success(f"✅ {ex['title']} deleted.")
                            reload_data()
                        else:
                            st.session_state[f"confirm_{ex['id']}"] = True
                            st.warning("⚠️ Click Delete again to confirm.")
                st.markdown('</div></div>', unsafe_allow_html=True)

# ==============================================================
# CREATE VIEW
# ==============================================================
elif st.session_state.view == "create":
    st.button("⬅ Back to Exercises", on_click=lambda: st.session_state.update(view="cards"))
    st.subheader("➕ Add New Exercise")

    title = st.text_input("Title")
    stimulus = st.text_input("Stimulus")
    instructions = st.text_area("Instructions")
    
    st.markdown("### 📸 Media")
    
    # Thumbnail upload
    st.markdown("**Thumbnail**")
    thumbnail_method = st.radio("Thumbnail Source", ["Upload File", 
     "Use URL"], key="create_thumb_method")
    
    image_url = None
    if thumbnail_method == "Upload File":
        image = st.file_uploader("Upload Thumbnail", type=["jpg", "jpeg", "png", "webp"], key="create_thumb_upload")
        if image:
            with st.spinner("Uploading thumbnail..."):
                try:
                    file_bytes = io.BytesIO(image.getvalue())
                    image_url = upload_file(file_bytes, image.name, folder="thumbnails")
                    st.success(f"✅ Uploaded: {image_url}")
                    st.image(image_url, width=300)
                except Exception as e:
                    st.error(f"Thumbnail upload failed: {e}")
    elif thumbnail_method == "Auto-generate from Video":
        st.info("Upload a video first, then you can generate a thumbnail from a video frame")
    elif thumbnail_method == "Use URL":
        image_url = st.text_input("Thumbnail URL", key="create_thumb_url")
        if image_url:
            st.image(image_url, width=300)
    
    # Video upload
    st.markdown("**Video**")
    video_upload_method = st.radio("Video Source", ["Upload File", "Use URL"], key="create_video_method")
    
    video_url = None
    if video_upload_method == "Upload File":
        video = st.file_uploader("Upload Video", type=["mp4", "mov"], key="create_video_upload")
        if video:
            with st.spinner("Uploading video..."):
                try:
                    file_bytes = io.BytesIO(video.getvalue())
                    video_url = upload_file(file_bytes, video.name, folder="exercises")
                    st.success(f"✅ Uploaded: {video_url}")
                    st.video(video_url)
                    
                    # Auto-generate thumbnail option
                    if thumbnail_method == "Auto-generate from Video" and video_url:
                        st.markdown("**Generate Thumbnail from Video**")
                        st.info("🎬 Video uploaded! Use the video player above to find the frame you want, then click 'Capture Thumbnail'")
                        
                        timestamp = st.number_input(
                            "Video timestamp (seconds)",
                            min_value=0.0,
                            max_value=300.0,
                            value=1.0,
                            step=0.1,
                            help="Enter the timestamp of the frame you want to capture"
                        )
                        
                        if st.button("📸 Capture Thumbnail at this timestamp"):
                            st.warning("Note: Thumbnail generation from video requires server-side processing. For now, please upload a thumbnail manually or use a URL.")
                            # TODO: Implement video frame extraction
                            # This would require ffmpeg or similar on the server
                            
                except Exception as e:
                    st.error(f"Video upload failed: {e}")
    elif video_upload_method == "Use URL":
        video_url = st.text_input("Video URL", key="create_video_url")
        if video_url:
            st.video(video_url)
    
    st.markdown("### ⚙️ Settings")
    col1, col2, col3 = st.columns(3)
    with col1:
        difficulty = st.selectbox("Difficulty", ["beginner", "intermediate", "advanced"])
    with col2:
        is_paid = st.checkbox("Paid (PRO)?")
    with col3:
        is_active = st.checkbox("Active?", value=True)
    
    st.markdown("### ⏱️ Video Playback")
    loop_video = st.checkbox("Loop Video (No Timer)", value=True, help="If unchecked, will show a countdown timer")
    
    show_timer_seconds = None
    if not loop_video:
        show_timer_seconds = st.number_input(
            "Timer Duration (seconds)",
            min_value=0.5,
            max_value=300.0,
            value=30.0,
            step=0.5,
            help="Can use decimals like 10.5 seconds"
        )
    
    st.markdown("### 🏷️ Categories")
    focus_areas = st.multiselect("Focus Areas", focus_area_options)
    sports = st.multiselect("Sports", sport_options)
    equipment = st.multiselect("Equipment", equipment_options)

    if st.button("💾 Save Exercise", use_container_width=True):
        if not title:
            st.error("Title is required!")
        else:
            insert_row("Exercise", {
                "title": title,
                "stimulus": stimulus,
                "instructions": instructions,
                "video_url": video_url,
                "image_url": image_url,
                "difficulty_level": difficulty,
                "paid": is_paid,
                "is_active": is_active,
                "loop_video": loop_video,
                "show_timer_seconds": show_timer_seconds,
                "focus_areas": focus_areas,
                "sports": sports,
                "equipment": equipment,
            })
            st.success("✅ Exercise added successfully.")
            reload_data()

# ==============================================================
# EDIT VIEW
# ==============================================================
elif st.session_state.view == "edit":
    ex = st.session_state.selected_ex
    if ex is None or not isinstance(ex, dict):
        st.session_state.view = "cards"
        st.rerun()

    st.button("⬅ Back to Exercises", on_click=lambda: st.session_state.update(view="cards"))
    st.subheader(f"✏️ Edit Exercise — {ex['title']}")

    new_title = st.text_input("Title", ex.get("title", ""))
    new_stimulus = st.text_input("Stimulus", ex.get("stimulus", ""))
    new_instructions = st.text_area("Instructions", ex.get("instructions", ""))
    
    st.markdown("### 📸 Media")
    
    # Current media display
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Current Thumbnail**")
        current_image = ex.get("image_url", "")
        if current_image:
            st.image(current_image, width=250)
        else:
            st.info("No thumbnail set")
            
    with col2:
        st.markdown("**Current Video**")
        current_video = ex.get("video_url", "")
        if current_video:
            st.video(current_video)
        else:
            st.info("No video set")
    
    # Thumbnail options
    st.markdown("**Update Thumbnail**")
    thumbnail_method = st.radio(
        "Thumbnail Source",
        ["Keep Current", "Upload New File", "Use URL"],
        key="edit_thumb_method"
    )
    
    new_image = current_image
    if thumbnail_method == "Upload New File":
        image = st.file_uploader("Upload New Thumbnail", type=["jpg", "jpeg", "png", "webp"], key="edit_thumb_upload")
        if image:
            with st.spinner("Uploading thumbnail..."):
                try:
                    file_bytes = io.BytesIO(image.getvalue())
                    new_image = upload_file(file_bytes, image.name, folder="thumbnails")
                    st.success(f"✅ Uploaded: {new_image}")
                    st.image(new_image, width=300)
                except Exception as e:
                    st.error(f"Thumbnail upload failed: {e}")
    elif thumbnail_method == "Auto-generate from Video":
        if current_video or st.session_state.get('new_video_uploaded'):
            st.info("🎬 Use the video player above to find the frame you want, then click 'Capture Thumbnail'")
            
            timestamp = st.number_input(
                "Video timestamp (seconds)",
                min_value=0.0,
                max_value=300.0,
                value=1.0,
                step=0.1,
                help="Enter the timestamp of the frame you want to capture",
                key="edit_thumb_timestamp"
            )
            
            if st.button("📸 Capture Thumbnail at this timestamp"):
                st.warning("Note: Thumbnail generation from video requires server-side processing. For now, please upload a thumbnail manually or use a URL.")
                # TODO: Implement video frame extraction
        else:
            st.info("Upload a video first to generate thumbnails from it")
    elif thumbnail_method == "Use URL":
        new_image = st.text_input("Thumbnail URL", value=current_image, key="edit_thumb_url")
        if new_image and new_image != current_image:
            st.image(new_image, width=300)
    
    # Video options
    st.markdown("**Update Video**")
    video_method = st.radio("Video Source", ["Keep Current", "Upload New File", "Use URL"], key="edit_video_method")
    
    new_video = current_video
    if video_method == "Upload New File":
        video = st.file_uploader("Upload New Video", type=["mp4", "mov"], key="edit_video_upload")
        if video:
            with st.spinner("Uploading video..."):
                try:
                    file_bytes = io.BytesIO(video.getvalue())
                    new_video = upload_file(file_bytes, video.name, folder="exercises")
                    st.success(f"✅ Uploaded: {new_video}")
                    st.video(new_video)
                    st.session_state['new_video_uploaded'] = True
                except Exception as e:
                    st.error(f"Video upload failed: {e}")
    elif video_method == "Use URL":
        new_video = st.text_input("Video URL", value=current_video, key="edit_video_url")
        if new_video and new_video != current_video:
            st.video(new_video)
    
    st.markdown("### ⚙️ Settings")
    col1, col2, col3 = st.columns(3)
    with col1:
        new_difficulty = st.selectbox(
            "Difficulty",
            ["beginner", "intermediate", "advanced"],
            index=["beginner", "intermediate", "advanced"].index(ex.get("difficulty_level", "beginner")),
        )
    with col2:
        new_paid = st.checkbox("Paid (PRO)?", ex.get("paid", False))
    with col3:
        new_active = st.checkbox("Active?", ex.get("is_active", True))
    
    st.markdown("### ⏱️ Video Playback")
    loop_video = st.checkbox("Loop Video (No Timer)", value=ex.get("loop_video", True), help="If unchecked, will show a countdown timer")
    
    show_timer_seconds = ex.get("show_timer_seconds")
    if not loop_video:
        show_timer_seconds = st.number_input(
            "Timer Duration (seconds)",
            min_value=0.5,
            max_value=300.0,
            value=float(show_timer_seconds) if show_timer_seconds else 30.0,
            step=0.5,
            help="Can use decimals like 10.5 seconds"
        )
    else:
        show_timer_seconds = None
    
    st.markdown("### 🏷️ Categories")
    focus_defaults = [f for f in (ex.get("focus_areas") or []) if f in focus_area_options]
    new_focus = st.multiselect("Focus Areas", focus_area_options, default=focus_defaults)

    sport_defaults = [s for s in (ex.get("sports") or []) if s in sport_options]
    new_sports = st.multiselect("Sports", sport_options, default=sport_defaults)

    equip_defaults = [e for e in (ex.get("equipment") or []) if e in equipment_options]
    new_equipment = st.multiselect("Equipment", equipment_options, default=equip_defaults)

    if st.button("💾 Save Changes", use_container_width=True):
        update_row("Exercise", ex["id"], {
            "title": new_title,
            "stimulus": new_stimulus,
            "instructions": new_instructions,
            "difficulty_level": new_difficulty,
            "paid": new_paid,
            "is_active": new_active,
            "loop_video": loop_video,
            "show_timer_seconds": show_timer_seconds,
            "focus_areas": new_focus,
            "sports": new_sports,
            "equipment": new_equipment,
            "video_url": new_video,
            "image_url": new_image,
        })
        st.success("✅ Updated successfully.")
        # Clear video upload state
        if 'new_video_uploaded' in st.session_state:
            del st.session_state['new_video_uploaded']
        reload_data()