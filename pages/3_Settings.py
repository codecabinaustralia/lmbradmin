import streamlit as st
import io
from services.supabase_client import fetch_table, insert_row, update_row, delete_row
from services.bunny_service import upload_file

st.set_page_config(page_title="Settings", layout="wide")
st.title("⚙️ Settings Manager")

# -----------------------------
# Helpers
# -----------------------------
def reload():
    st.cache_data.clear()
    st.rerun()

@st.cache_data
def load_focus():
    return fetch_table("FocusAreas") or []

@st.cache_data
def load_equipment():
    return fetch_table("equipment") or []

@st.cache_data
def load_sports():
    return fetch_table("sports") or []

if "edit_item" not in st.session_state:
    st.session_state.edit_item = None
if "adding" not in st.session_state:
    st.session_state.adding = None

# -----------------------------
# Tabs
# -----------------------------
tab1, tab2, tab3 = st.tabs(["🏋️ Focus Areas", "🧰 Equipment", "🏃 Sports"])

# -----------------------------
# Focus Areas
# -----------------------------
with tab1:
    st.subheader("🏋️ Focus Areas")
    data = load_focus()

    if st.session_state.adding == "FocusAreas":
        st.button("⬅ Back", on_click=lambda: st.session_state.update(adding=None))
        title = st.text_input("Focus Area Title")
        if st.button("💾 Save Focus Area"):
            if title.strip():
                insert_row("FocusAreas", {"title": title.strip()})
                st.success(f"✅ '{title}' added.")
                reload()
            else:
                st.warning("Please enter a title.")
    elif st.session_state.adding == "FocusAreas_edit":
        table, item = st.session_state.edit_item
        st.button("⬅ Back", on_click=lambda: st.session_state.update(adding=None, edit_item=None))
        new_title = st.text_input("Edit Title", item["title"])
        if st.button("💾 Save Changes"):
            update_row(table, item["id"], {"title": new_title})
            st.success("✅ Updated successfully.")
            reload()
    else:
        st.button("➕ Add Focus Area", on_click=lambda: st.session_state.update(adding="FocusAreas"))

        if not data:
            st.info("No Focus Areas yet.")
        else:
            for item in data:
                cols = st.columns([4, 1, 1])
                cols[0].write(item["title"])
                if cols[1].button("✏️ Edit", key=f"edit_focus_{item['id']}"):
                    st.session_state.edit_item = ("FocusAreas", item)
                    st.session_state.adding = "FocusAreas_edit"
                    st.rerun()
                if cols[2].button("🗑️ Delete", key=f"del_focus_{item['id']}"):
                    delete_row("FocusAreas", item["id"])
                    st.warning(f"🗑️ Deleted {item['title']}")
                    reload()

# -----------------------------
# Equipment
# -----------------------------
with tab2:
    st.subheader("🧰 Equipment")
    data = load_equipment()

    if st.session_state.adding == "equipment":
        st.button("⬅ Back", on_click=lambda: st.session_state.update(adding=None))
        title = st.text_input("Equipment Title")
        
        st.markdown("### 📸 Image")
        upload_method = st.radio("Image Source", ["Upload File", "Use URL"], key="equipment_create_method")
        
        img_url = None
        if upload_method == "Upload File":
            image = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png", "webp"], key="equipment_create_upload")
            if image:
                with st.spinner("Uploading to Bunny CDN..."):
                    try:
                        file_bytes = io.BytesIO(image.getvalue())
                        img_url = upload_file(file_bytes, image.name, folder="equipment")
                        st.success(f"✅ Uploaded: {img_url}")
                        st.image(img_url, width=200)
                    except Exception as e:
                        st.error(f"Upload failed: {e}")
        else:
            img_url = st.text_input("Image URL", key="equipment_create_url")
            if img_url:
                st.image(img_url, width=200)
        
        if st.button("💾 Save Equipment"):
            if title.strip():
                insert_row("equipment", {"title": title.strip(), "image_url": img_url})
                st.success(f"✅ '{title}' added.")
                reload()
            else:
                st.warning("Please enter a title.")
                
    elif st.session_state.adding == "equipment_edit":
        table, item = st.session_state.edit_item
        st.button("⬅ Back", on_click=lambda: st.session_state.update(adding=None, edit_item=None))
        new_title = st.text_input("Edit Title", item["title"])
        
        st.markdown("### 📸 Image")
        current_image = item.get("image_url", "")
        
        if current_image:
            st.image(current_image, width=200, caption="Current Image")
        
        upload_method = st.radio("Image Source", ["Keep Current", "Upload New File", "Use URL"], key="equipment_edit_method")
        
        new_img_url = current_image
        if upload_method == "Upload New File":
            new_img = st.file_uploader("Upload New Image", type=["jpg", "jpeg", "png", "webp"], key="equipment_edit_upload")
            if new_img:
                with st.spinner("Uploading to Bunny CDN..."):
                    try:
                        file_bytes = io.BytesIO(new_img.getvalue())
                        new_img_url = upload_file(file_bytes, new_img.name, folder="equipment")
                        st.success(f"✅ Uploaded: {new_img_url}")
                        st.image(new_img_url, width=200)
                    except Exception as e:
                        st.error(f"Upload failed: {e}")
        elif upload_method == "Use URL":
            new_img_url = st.text_input("Image URL", value=current_image, key="equipment_edit_url")
            if new_img_url and new_img_url != current_image:
                st.image(new_img_url, width=200)
        
        if st.button("💾 Save Changes"):
            update_row(table, item["id"], {"title": new_title, "image_url": new_img_url})
            st.success("✅ Updated successfully.")
            reload()
    else:
        st.button("➕ Add Equipment", on_click=lambda: st.session_state.update(adding="equipment"))

        if not data:
            st.info("No equipment yet.")
        else:
            for item in data:
                cols = st.columns([2, 2, 1, 1])
                if item.get("image_url"):
                    cols[0].markdown(
                        f"""
                        <div style="
                            background-color: #fff;
                            border-radius: 12px;
                            width: 90px;
                            height: 90px;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                            border: 1px solid #eee;
                        ">
                            <img src="{item['image_url']}" style="width:70%; height:70%; object-fit:contain;" />
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                else:
                    cols[0].markdown(
                        """
                        <div style="
                            background-color: #fff;
                            border-radius: 12px;
                            width: 90px;
                            height: 90px;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            font-size: 2rem;
                            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                            border: 1px solid #eee;
                        ">🧰</div>
                        """,
                        unsafe_allow_html=True
                    )
                cols[1].write(item["title"])
                if cols[2].button("✏️ Edit", key=f"edit_equipment_{item['id']}"):
                    st.session_state.edit_item = ("equipment", item)
                    st.session_state.adding = "equipment_edit"
                    st.rerun()
                if cols[3].button("🗑️ Delete", key=f"del_equipment_{item['id']}"):
                    delete_row("equipment", item["id"])
                    st.warning(f"🗑️ Deleted {item['title']}")
                    reload()

# -----------------------------
# Sports
# -----------------------------
with tab3:
    st.subheader("🏃 Sports")
    data = load_sports()

    if st.session_state.adding == "sports":
        st.button("⬅ Back", on_click=lambda: st.session_state.update(adding=None))
        title = st.text_input("Sport Title")
        
        st.markdown("### 📸 Image")
        upload_method = st.radio("Image Source", ["Upload File", "Use URL"], key="sports_create_method")
        
        img_url = None
        if upload_method == "Upload File":
            image = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png", "webp"], key="sports_create_upload")
            if image:
                with st.spinner("Uploading to Bunny CDN..."):
                    try:
                        file_bytes = io.BytesIO(image.getvalue())
                        img_url = upload_file(file_bytes, image.name, folder="sports")
                        st.success(f"✅ Uploaded: {img_url}")
                        st.image(img_url, width=200)
                    except Exception as e:
                        st.error(f"Upload failed: {e}")
        else:
            img_url = st.text_input("Image URL", key="sports_create_url")
            if img_url:
                st.image(img_url, width=200)
        
        if st.button("💾 Save Sport"):
            if title.strip():
                insert_row("sports", {"title": title.strip(), "image_url": img_url})
                st.success(f"✅ '{title}' added.")
                reload()
            else:
                st.warning("Please enter a title.")
                
    elif st.session_state.adding == "sports_edit":
        table, item = st.session_state.edit_item
        st.button("⬅ Back", on_click=lambda: st.session_state.update(adding=None, edit_item=None))
        new_title = st.text_input("Edit Title", item["title"])
        
        st.markdown("### 📸 Image")
        current_image = item.get("image_url", "")
        
        if current_image:
            st.image(current_image, width=200, caption="Current Image")
        
        upload_method = st.radio("Image Source", ["Keep Current", "Upload New File", "Use URL"], key="sports_edit_method")
        
        new_img_url = current_image
        if upload_method == "Upload New File":
            new_img = st.file_uploader("Upload New Image", type=["jpg", "jpeg", "png", "webp"], key="sports_edit_upload")
            if new_img:
                with st.spinner("Uploading to Bunny CDN..."):
                    try:
                        file_bytes = io.BytesIO(new_img.getvalue())
                        new_img_url = upload_file(file_bytes, new_img.name, folder="sports")
                        st.success(f"✅ Uploaded: {new_img_url}")
                        st.image(new_img_url, width=200)
                    except Exception as e:
                        st.error(f"Upload failed: {e}")
        elif upload_method == "Use URL":
            new_img_url = st.text_input("Image URL", value=current_image, key="sports_edit_url")
            if new_img_url and new_img_url != current_image:
                st.image(new_img_url, width=200)
        
        if st.button("💾 Save Changes"):
            update_row(table, item["id"], {"title": new_title, "image_url": new_img_url})
            st.success("✅ Updated successfully.")
            reload()
    else:
        st.button("➕ Add Sport", on_click=lambda: st.session_state.update(adding="sports"))

        if not data:
            st.info("No sports yet.")
        else:
            for item in data:
                cols = st.columns([2, 2, 1, 1])
                if item.get("image_url"):
                    cols[0].markdown(
                        f"""
                        <div style="
                            background-color: #fff;
                            border-radius: 12px;
                            width: 90px;
                            height: 90px;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                            border: 1px solid #eee;
                        ">
                            <img src="{item['image_url']}" style="width:70%; height:70%; object-fit:contain;" />
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                else:
                    cols[0].markdown(
                        """
                        <div style="
                            background-color: #fff;
                            border-radius: 12px;
                            width: 90px;
                            height: 90px;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            font-size: 2rem;
                            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                            border: 1px solid #eee;
                        ">🏃</div>
                        """,
                        unsafe_allow_html=True
                    )
                cols[1].write(item["title"])
                if cols[2].button("✏️ Edit", key=f"edit_sport_{item['id']}"):
                    st.session_state.edit_item = ("sports", item)
                    st.session_state.adding = "sports_edit"
                    st.rerun()
                if cols[3].button("🗑️ Delete", key=f"del_sport_{item['id']}"):
                    delete_row("sports", item["id"])
                    st.warning(f"🗑️ Deleted {item['title']}")
                    reload()