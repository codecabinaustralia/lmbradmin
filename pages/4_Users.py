import streamlit as st
import pandas as pd
from services.supabase_client import supabase, fetch_table, delete_row

st.set_page_config(page_title="Users", layout="wide")
st.title("👤 User Management")

# -------------------------------------------------------------
# HELPERS
# -------------------------------------------------------------
@st.cache_data
def load_users():
    data = fetch_table("users") or []
    return data

def reload():
    st.cache_data.clear()
    st.rerun()

# -------------------------------------------------------------
# LOAD DATA
# -------------------------------------------------------------
users = load_users()
df = pd.DataFrame(users)

# -------------------------------------------------------------
# DASHBOARD STATS
# -------------------------------------------------------------
st.markdown("""
    <style>
    .stat-card {
        background: #f7f7f9;
        border-radius: 14px;
        padding: 1.2rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        border: 1px solid #e4e4e4;
    }
    .stat-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #222;
    }
    .stat-label {
        font-size: 0.9rem;
        color: #555;
    }
    </style>
""", unsafe_allow_html=True)

total_users = len(df)
active_users = len(df[df["is_active"] == True])
pro_users = len(df[df["subscription_status"] == "pro"])
trial_users = len(df[df["subscription_status"] == "trial"])
cancelled_users = len(df[df["subscription_status"] == "cancelled"])

st.markdown("### 📊 Dashboard Overview")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown('<div class="stat-card"><div class="stat-value">'
                f'{total_users}</div><div class="stat-label">Total Users</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown('<div class="stat-card"><div class="stat-value">'
                f'{active_users}</div><div class="stat-label">Active Users</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown('<div class="stat-card"><div class="stat-value">'
                f'{pro_users}</div><div class="stat-label">Pro Users</div></div>', unsafe_allow_html=True)
with col4:
    st.markdown('<div class="stat-card"><div class="stat-value">'
                f'{trial_users}</div><div class="stat-label">Trial Users</div></div>', unsafe_allow_html=True)
with col5:
    st.markdown('<div class="stat-card"><div class="stat-value">'
                f'{cancelled_users}</div><div class="stat-label">Cancelled</div></div>', unsafe_allow_html=True)

st.divider()

# -------------------------------------------------------------
# FILTERS
# -------------------------------------------------------------
st.markdown("### 🔍 Search & Filter")

c1, c2, c3 = st.columns([2, 2, 1])
search_email = c1.text_input("Search by Email", placeholder="user@example.com")
search_name = c2.text_input("Search by Name", placeholder="Enter full name...")
active_filter = c3.selectbox("Active", ["All", "Active", "Inactive"])

filtered_df = df.copy()
if search_email:
    filtered_df = filtered_df[filtered_df["email"].str.contains(search_email, case=False, na=False)]
if search_name:
    filtered_df = filtered_df[filtered_df["full_name"].astype(str).str.contains(search_name, case=False, na=False)]
if active_filter != "All":
    val = True if active_filter == "Active" else False
    filtered_df = filtered_df[filtered_df["is_active"] == val]

# -------------------------------------------------------------
# USER TABLE
# -------------------------------------------------------------
st.markdown("### 📋 Users")

if filtered_df.empty:
    st.info("No users found matching filters.")
else:
    for _, user in filtered_df.iterrows():
        st.markdown("---")
        cols = st.columns([3, 3, 2, 2, 1, 1])
        with cols[0]:
            st.markdown(f"**{user.get('full_name', '-') or '-'}**")
            st.caption(user.get("email", ""))
        with cols[1]:
            st.write(f"📱 {user.get('phone', '-')}")
            st.write(f"💳 {user.get('subscription_status', 'free').capitalize()}")
        with cols[2]:
            st.write(f"🗓 Joined: {user.get('joined_date', '-')}")
            st.write(f"✅ Active: {'Yes' if user.get('is_active') else 'No'}")
        with cols[3]:
            st.write(f"🧰 {len(user.get('equipment', []))} Equipment")
            st.write(f"🏃 {len(user.get('sports', []))} Sports")
        with cols[4]:
            if st.button("🔁 Reset", key=f"reset_{user['id']}"):
                try:
                    res = supabase.auth.api.reset_password_for_email(user["email"])
                    if hasattr(res, "error") and res.error:
                        st.error(f"❌ {res.error}")
                    else:
                        st.success("✅ Reset email sent.")
                except Exception as e:
                    st.error(f"❌ {str(e)}")
        with cols[5]:
            if st.button("🗑️ Delete", key=f"del_{user['id']}"):
                delete_row("users", user["id"])
                st.warning(f"🗑️ Deleted {user['email']}")
                reload()
