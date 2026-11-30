import requests
import streamlit as st

DEFAULT_API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Developer Hub",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Responsive styling for mobile, tablet, and desktop viewports
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    .hero-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        color: #f8fafc;
        padding: 1.25rem 1.5rem;
        border-radius: 14px;
        margin-bottom: 1.25rem;
        border: 1px solid rgba(148, 163, 184, 0.2);
    }
    .hero-card h1 {
        margin: 0;
        font-size: clamp(1.4rem, 2.5vw, 2rem);
        font-weight: 700;
    }
    .hero-card p {
        margin: 0.35rem 0 0 0;
        color: #cbd5e1;
        font-size: 0.95rem;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(148, 163, 184, 0.08);
        border: 1px solid rgba(148, 163, 184, 0.2);
        padding: 0.85rem 1rem;
        border-radius: 12px;
    }
    .table-header {
        font-weight: 700;
        font-size: 0.9rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        padding-bottom: 0.4rem;
    }
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.9rem;
            padding-right: 0.9rem;
            padding-top: 1rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def format_api_error(response: requests.Response) -> str:
    """Extracts a readable message from FastAPI error responses."""
    try:
        data = response.json()
        detail = data.get("detail", response.text)
        if isinstance(detail, list):
            messages = []
            for err in detail:
                loc = " -> ".join(str(x) for x in err.get("loc", []) if x != "body")
                msg = err.get("msg", "Invalid value")
                messages.append(f"{loc}: {msg}" if loc else msg)
            return " | ".join(messages)
        return str(detail)
    except ValueError:
        return response.text or f"HTTP {response.status_code}"


def api_request(method: str, base_url: str, path: str, **kwargs):
    """Makes an HTTP request to the FastAPI backend and returns (ok, data_or_error)."""
    url = f"{base_url.rstrip('/')}{path}"
    try:
        resp = requests.request(method, url, timeout=5, **kwargs)
        if resp.ok:
            return True, resp.json()
        return False, format_api_error(resp)
    except requests.RequestException as exc:
        return False, f"Cannot reach API at {base_url}: {exc}"


# --- Sidebar Configuration ---
with st.sidebar:
    st.header("Settings")
    api_url = st.text_input("FastAPI Base URL", value=DEFAULT_API_URL)
    if st.button("Refresh Data", use_container_width=True):
        st.rerun()

# --- Header ---
st.markdown(
    """
    <div class="hero-card">
        <h1>Developer Hub</h1>
        <p>Manage developers through your FastAPI REST API.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Fetch Initial Data ---
api_ok, health = api_request("GET", api_url, "/")
devs_ok, devs_data = api_request("GET", api_url, "/developers")
developers = devs_data if devs_ok and isinstance(devs_data, list) else []

# --- Top Metrics (Responsive Columns) ---
m1, m2 = st.columns(2)
m1.metric("API Status", "Online" if api_ok else "Offline")
m2.metric("Developers", len(developers))

if not api_ok:
    st.error(
        f"Backend API is unreachable ({health}). Start FastAPI with: "
        "`.venv\\Scripts\\python.exe -m uvicorn main:app --reload`"
    )
    st.stop()

st.divider()

# ===================== DEVELOPERS SECTION =====================
st.subheader("All Developers")
dev_top_left, dev_top_right = st.columns([3, 1], gap="large")
with dev_top_left:
    dev_search = st.text_input(
        "Search developers",
        placeholder="Filter by role or ID...",
    ).strip().lower()
with dev_top_right:
    dev_lookup_id = st.number_input("Lookup ID", min_value=1, step=1, value=1, key="dev_lookup_id")
    if st.button("Fetch Developer", use_container_width=True):
        ok, result = api_request("GET", api_url, f"/developers/{int(dev_lookup_id)}")
        if ok:
            st.success(f"**#{result['id']} {result['role']}** — Salary: ${result['salary']:,}")
        else:
            st.warning(result)

filtered_devs = [
    dev
    for dev in developers
    if not dev_search
    or dev_search in dev["role"].lower()
    or dev_search in str(dev["id"])
]

if filtered_devs:
    with st.container(border=True):
        dh1, dh2, dh3, dh4 = st.columns([1, 3.5, 2.5, 2.5])
        dh1.markdown('<div class="table-header">ID</div>', unsafe_allow_html=True)
        dh2.markdown('<div class="table-header">Role</div>', unsafe_allow_html=True)
        dh3.markdown('<div class="table-header">Salary</div>', unsafe_allow_html=True)
        dh4.markdown('<div class="table-header">Actions</div>', unsafe_allow_html=True)
        st.divider()

        for dev in filtered_devs:
            dc1, dc2, dc3, dc4 = st.columns([1, 3.5, 2.5, 2.5], vertical_alignment="center")
            dc1.write(f"**#{dev['id']}**")
            dc2.write(dev["role"])
            dc3.write(f"${dev['salary']:,}")
            with dc4:
                da1, da2 = st.columns(2)
                if da1.button("Update", key=f"row_edit_dev_{dev['id']}", use_container_width=True):
                    st.session_state["selected_dev_id"] = dev["id"]
                if da2.button("Delete", key=f"row_del_dev_{dev['id']}", use_container_width=True):
                    ok, result = api_request("DELETE", api_url, f"/developers/{dev['id']}")
                    if ok:
                        st.success(f"Deleted developer #{dev['id']}")
                        st.rerun()
                    else:
                        st.error(result)
else:
    st.info("No developers match your search yet. Add one below!")

st.subheader("Manage Developers")
dev_add_col, dev_edit_col = st.columns(2, gap="large")

with dev_add_col:
    st.markdown("#### Add Developer")
    with st.form("add_dev_form", clear_on_submit=True):
        new_role = st.text_input("Role", placeholder="e.g. DevOps Engineer")
        new_salary = st.number_input("Salary", min_value=1, step=1000, value=50000)
        dev_submitted = st.form_submit_button("Create Developer", type="primary", use_container_width=True)

        if dev_submitted:
            if not new_role.strip():
                st.warning("Please enter a Role before submitting.")
            else:
                ok, result = api_request(
                    "POST",
                    api_url,
                    "/developers",
                    json={"role": new_role, "salary": int(new_salary)},
                )
                if ok:
                    st.success(f"Created '{result['role']}' (ID: {result['id']})")
                    st.rerun()
                else:
                    st.error(result)

with dev_edit_col:
    st.markdown("#### Update or Delete Developer")
    if developers:
        dev_by_id = {d["id"]: d for d in developers}
        dev_ids = list(dev_by_id.keys())
        default_dev_id = st.session_state.get("selected_dev_id")
        default_dev_idx = dev_ids.index(default_dev_id) if default_dev_id in dev_ids else 0

        selected_dev_id = st.selectbox(
            "Select Developer",
            options=dev_ids,
            index=default_dev_idx,
            format_func=lambda did: f"#{did} - {dev_by_id[did]['role']}",
        )
        st.session_state["selected_dev_id"] = selected_dev_id
        selected_dev = dev_by_id[selected_dev_id]

        with st.form(f"edit_dev_form_{selected_dev_id}"):
            edit_role = st.text_input("Role", value=selected_dev["role"], key=f"edit_dev_role_{selected_dev_id}")
            edit_salary = st.number_input(
                "Salary", min_value=1, step=1000, value=int(selected_dev["salary"]), key=f"edit_dev_sal_{selected_dev_id}"
            )

            d_btn1, d_btn2 = st.columns(2)
            dev_update_clicked = d_btn1.form_submit_button("Update", type="primary", use_container_width=True)
            dev_delete_clicked = d_btn2.form_submit_button("Delete", use_container_width=True)

            if dev_update_clicked:
                ok, result = api_request(
                    "PUT",
                    api_url,
                    f"/developers/{selected_dev_id}",
                    json={"role": edit_role, "salary": int(edit_salary)},
                )
                if ok:
                    st.success(f"Updated developer #{selected_dev_id}")
                    st.rerun()
                else:
                    st.error(result)

            if dev_delete_clicked:
                ok, result = api_request(
                    "DELETE",
                    api_url,
                    f"/developers/{selected_dev_id}",
                )
                if ok:
                    st.success(f"Deleted developer #{selected_dev_id}")
                    st.rerun()
                else:
                    st.error(result)
    else:
        st.info("Create a developer first to update or delete it.")
