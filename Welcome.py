import streamlit as st

st.set_page_config(page_title="LMBR CRM", page_icon="💼", layout="wide")

# ------------------------------------------------------
# STYLES
# ------------------------------------------------------
st.markdown("""
    <style>
    body {
        background-color: #f5f6fa;
    }
    .nav-header {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 1rem;
        margin-top: 1.5rem;
        margin-bottom: 2rem;
    }
    .nav-header img {
        width: 64px;
        height: 64px;
        border-radius: 12px;
    }
    .nav-title {
        font-size: 2rem;
        font-weight: 800;
        color: #fff;
        text-align: center;
        letter-spacing: -0.5px;
    }
    .readme-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 2.5rem 3rem;
        box-shadow: 0 6px 24px rgba(0,0,0,0.05);
        max-width: 950px;
        margin: 2rem auto 4rem auto;
        font-family: "Inter", sans-serif;
    }
    .readme-card h2 {
        color: #2c3e50;
        font-size: 1.3rem;
        margin-top: 2rem;
        border-bottom: 2px solid #eaeaea;
        padding-bottom: 0.4rem;
    }
    .readme-card p {
        color: #333;
        line-height: 1.6;
    }
    .readme-card ul {
        margin-left: 1.2rem;
        color: #444;
    }
    .highlight {
        background: #f0f8f4;
        border-left: 4px solid #37a66c;
        padding: 0.5rem 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# ------------------------------------------------------
# HEADER
# ------------------------------------------------------
st.markdown("""
    <div class="nav-header">
        <img src="https://lmbr.b-cdn.net/assets/icon.png" alt="LMBR Logo" />
        <div class="nav-title">LMBR CRM</div>
    </div>
""", unsafe_allow_html=True)

# ------------------------------------------------------
# CONTENT
# ------------------------------------------------------
st.markdown("""
<div class="readme-card">

<h2>🏗️ Overview</h2>
<p>The LMBR CRM is your central control panel for managing all content, structure, and user data across the LMBR Mobility platform.</p>

<ul>
<li>🏋️ <b>Exercises</b></li>
<li>⚙️ <b>Settings</b> — Sports, Equipment, Focus Areas</li>
<li>🏁 <b>Programs</b></li>
<li>👤 <b>Users</b></li>
<li>🧠 <b>Exam Template</b></li>
</ul>

<p>Each section connects to the others: <b>Settings</b> defines the data options used by <b>Exercises</b> and <b>Programs</b>.  
Users interact with this structured content inside the LMBR mobile app.</p>

---

<h2>⚙️ 1. Settings</h2>

<p>This is the foundation layer. It defines all reference categories used throughout the system.</p>

<ul>
<li><b>Focus Areas</b> — Body regions (Hips, Shoulders, Spine).</li>
<li><b>Equipment</b> — Tools used in exercises (Foam Roller, Mat, Strap).</li>
<li><b>Sports</b> — User goals (Yoga, CrossFit, Running).</li>
</ul>


---

<h2>🏋️ 2. Exercises</h2>

<p>Exercises are the building blocks of LMBR. Each exercise contains:</p>

<ul>
<li><b>Title</b>, <b>Stimulus</b>, <b>Instructions</b></li>
<li><b>Video</b> and <b>Thumbnail</b> uploaded to BunnyCDN</li>
<li><b>Difficulty Level</b> (Beginner / Intermediate / Advanced)</li>
<li><b>Focus Areas</b>, <b>Sports</b>, and <b>Equipment</b> tags</li>
</ul>

<p>Exercises appear as clean cards in the CRM. They are later linked into Programs.</p>

---

<h2>🏁 3. Programs</h2>

<p>Programs group exercises and optional material into structured training or recovery flows.</p>

<ul>
<li><b>Title</b> and <b>Description</b></li>
<li><b>Image</b> and <b>Promo Video</b></li>
<li><b>Free</b>, <b>Featured</b>, <b>Active</b> toggles</li>
<li><b>Linked Exercises</b></li>
<li><b>Sports</b> and <b>Equipment</b> filters</li>
<li><b>Custom Durations</b> — add durations (e.g., 10, 20, 30 mins)</li>
<li><b>Show Sport Selection</b> — prompts user to pick a sport</li>
</ul>

---

<h2>👤 4. Users</h2>

<p>Manage all users of the LMBR system:</p>

<ul>
<li><b>Full Name</b>, <b>Email</b>, <b>Phone</b></li>
<li><b>Subscription Status</b> — free, pro, trial, cancelled, suspended</li>
<li><b>Is Active</b> toggle — instantly disable access</li>
<li><b>Sports</b> and <b>Equipment</b> preferences</li>
<li><b>Notes</b> for internal use</li>
</ul>

<p>Admins can search, filter, reset passwords, and delete users.</p>

---

<h2>🧠 5. Exam Template</h2>

<p>The Exam Template defines the full mobility test sequence inside the LMBR mobile app.</p>

<ul>
<li>There is <b>only one template</b> — it’s the system’s master JSON.</li>
<li>Each page defines a test (e.g. “Kneeling Ankle Fold”).</li>
<li>Fields include: <b>Title</b>, <b>Goal</b>, <b>Don’t</b>, <b>Category</b>, <b>Instructions</b>, <b>Video URL</b>.</li>
<li><b>Scores</b> — upload left and right side images (stored under <code>exam/</code> in BunnyCDN).</li>
<li><b>Results Type</b> — defines scoring interaction (e.g., slider).</li>
</ul>


---

<h2>✅ Best Practices</h2>

<ul>
<li>🧱 Setup Focus Areas, Equipment, and Sports before building anything else.</li>
<li>🎥 Keep videos short and under 100MB.</li>
<li>🪶 Use consistent titles (e.g. “90-90 Rotation”).</li>
<li>🧩 Programs work best with 3–10 exercises.</li>
<li>💾 Export Exam Template JSON regularly for backups.</li>
</ul>

---

<h2>👨‍💻 Support</h2>

<p>Developed by <b>Josh Reilly</b><br>
Building the next generation of real-estate and mobility automation tools.</p>

</div>
""", unsafe_allow_html=True)
