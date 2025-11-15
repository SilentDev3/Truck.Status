import streamlit as st
import requests
import base64
import pandas as pd
from datetime import datetime
import time

st.set_page_config(
    page_title="🚛 Truck Repair Status Dashboard",
    page_icon="🚛",
    layout="wide"
)

STATUSES = ["notstarted", "waiting", "inprogress", "finished", "invoiced", "paid", "deleted"]

STATUS_COLORS = {
    "notstarted": "🔵",
    "waiting": "🟡",
    "inprogress": "🟠",
    "finished": "🟢",
    "invoiced": "🟣",
    "paid": "✅",
    "deleted": "🔴"
}

def is_jwt_token(token):
    """Check if token appears to be a JWT (starts with eyJ)"""
    return token and token.startswith('eyJ')

def get_api_token(username, api_key):
    """Fetch API token from Fleetrock"""
    try:
        url = f"https://loves.fleetrock.com/API/GetToken?username={username}&key={api_key}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {'token': response.text.strip()}

        if isinstance(data, dict) and 'token' in data:
            return data['token']
        elif isinstance(data, str):
            return data
        else:
            return response.text.strip()

    except requests.exceptions.RequestException as e:
        st.error(f"❌ Failed to get API token: {str(e)}")
        return None
    except Exception as e:
        st.error(f"❌ Unexpected error getting token: {str(e)}")
        return None

def get_auth_header(token):
    """Generate appropriate authorization header based on token type"""
    if is_jwt_token(token):
        return {"Authorization": f"Bearer {token}"}
    else:
        encoded = base64.b64encode(token.encode()).decode()
        return {"Authorization": f"Basic {encoded}"}

def get_repair_orders(username, token, status):
    """Fetch repair orders for a given status"""
    try:
        url = f"https://loves.fleetrock.com/API/GetRO?username={username}&status={status}"
        headers = get_auth_header(token)

        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        if response.headers.get('content-type', '').startswith('application/json'):
            data = response.json()
            if isinstance(data, list):
                return data
            elif isinstance(data, dict) and 'repair_orders' in data:
                return data['repair_orders']
            elif isinstance(data, dict):
                return [data]
            else:
                return []
        else:
            return []

    except requests.exceptions.RequestException as e:
        st.warning(f"⚠️ Failed to fetch {status} orders: {str(e)}")
        return []
    except Exception as e:
        st.warning(f"⚠️ Error processing {status} orders: {str(e)}")
        return []

def format_repair_order(ro):
    """Format repair order data for display"""
    formatted = {}

    if isinstance(ro, dict):
        formatted['RO ID'] = ro.get('ro_id', ro.get('id', ro.get('repair_order_id', 'N/A')))
        formatted['Status'] = ro.get('status', 'N/A')
        formatted['Truck/Unit'] = ro.get('unit_number', ro.get('truck_id', ro.get('vehicle', 'N/A')))
        formatted['Customer'] = ro.get('customer_name', ro.get('customer', 'N/A'))
        formatted['Description'] = ro.get('description', ro.get('work_description', 'N/A'))
        formatted['Created Date'] = ro.get('created_date', ro.get('date_created', 'N/A'))
        formatted['Updated Date'] = ro.get('updated_date', ro.get('date_updated', 'N/A'))
        formatted['Total'] = ro.get('total_amount', ro.get('total', ro.get('amount', 'N/A')))
        formatted['Location'] = ro.get('location', ro.get('shop_location', 'N/A'))

        for key, value in ro.items():
            if key not in ['ro_id', 'id', 'repair_order_id', 'status', 'unit_number', 'truck_id',
                          'vehicle', 'customer_name', 'customer', 'description', 'work_description',
                          'created_date', 'date_created', 'updated_date', 'date_updated',
                          'total_amount', 'total', 'amount', 'location', 'shop_location']:
                formatted[key.replace('_', ' ').title()] = value

    return formatted

def display_repair_orders(repair_orders, status_filter):
    """Display repair orders in a formatted table"""
    if not repair_orders:
        st.info(f"ℹ️ No repair orders found for status: {status_filter}")
        return

    formatted_orders = [format_repair_order(ro) for ro in repair_orders]

    df = pd.DataFrame(formatted_orders)

    st.success(f"✅ Found {len(repair_orders)} repair order(s)")

    for idx, ro in enumerate(formatted_orders):
        status = ro.get('Status', 'unknown').lower()
        emoji = STATUS_COLORS.get(status, "⚪")

        with st.expander(f"{emoji} {ro.get('RO ID', 'Unknown')} - {ro.get('Truck/Unit', 'N/A')} - {ro.get('Status', 'N/A')}"):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**📋 Order Details**")
                st.write(f"**RO ID:** {ro.get('RO ID', 'N/A')}")
                st.write(f"**Status:** {ro.get('Status', 'N/A')}")
                st.write(f"**Truck/Unit:** {ro.get('Truck/Unit', 'N/A')}")
                st.write(f"**Customer:** {ro.get('Customer', 'N/A')}")
                st.write(f"**Location:** {ro.get('Location', 'N/A')}")

            with col2:
                st.markdown("**📅 Dates & Amount**")
                st.write(f"**Created:** {ro.get('Created Date', 'N/A')}")
                st.write(f"**Updated:** {ro.get('Updated Date', 'N/A')}")
                st.write(f"**Total:** {ro.get('Total', 'N/A')}")

            st.markdown("**🔧 Description**")
            st.write(ro.get('Description', 'N/A'))

            other_fields = {k: v for k, v in ro.items() if k not in ['RO ID', 'Status', 'Truck/Unit',
                           'Customer', 'Location', 'Created Date', 'Updated Date', 'Total', 'Description']}
            if other_fields:
                st.markdown("**ℹ️ Additional Information**")
                for key, value in other_fields.items():
                    st.write(f"**{key}:** {value}")

    st.markdown("---")
    st.markdown("**📊 Full Data Table**")
    st.dataframe(df, use_container_width=True)

st.title("🚛 Truck Repair Status Dashboard")
st.markdown("### Fleetrock API - Love's Travel Stops")
st.markdown("---")

with st.sidebar:
    st.header("🔐 Authentication")
    st.markdown("Enter your Fleetrock API credentials")
    st.info("ℹ️ Ensure **Use JSON Web Tokens (JWT)** is enabled in your Fleetrock account settings")

    username = st.text_input("Username", key="username", help="Your Fleetrock username")
    api_key = st.text_input("API Key", type="password", key="api_key", help="Your Fleetrock API key")

    st.markdown("---")
    st.header("🎯 Filter Options")

    status_options = ["All"] + [s.upper() for s in STATUSES]
    selected_status = st.selectbox(
        "Select Status",
        status_options,
        help="Choose repair order status to filter"
    )

    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        fetch_button = st.button("🔄 Fetch Data", use_container_width=True)
    with col2:
        refresh_button = st.button("♻️ Refresh", use_container_width=True)

    st.markdown("---")
    st.markdown("**📖 Status Legend**")
    for status, emoji in STATUS_COLORS.items():
        st.markdown(f"{emoji} {status.upper()}")

if 'repair_data' not in st.session_state:
    st.session_state.repair_data = None
    st.session_state.last_fetch_time = None

if fetch_button or refresh_button:
    if not username or not api_key:
        st.error("❌ Please enter both Username and API Key")
    else:
        with st.spinner("🔄 Fetching API token..."):
            token = get_api_token(username, api_key)

        if token:
            st.success(f"✅ Token obtained successfully ({'JWT' if is_jwt_token(token) else 'Basic'} auth)")

            all_orders = []

            if selected_status == "All":
                progress_bar = st.progress(0)
                status_text = st.empty()

                for idx, status in enumerate(STATUSES):
                    status_text.text(f"Fetching {status.upper()} orders...")
                    orders = get_repair_orders(username, token, status)
                    all_orders.extend(orders)
                    progress_bar.progress((idx + 1) / len(STATUSES))
                    time.sleep(0.1)

                progress_bar.empty()
                status_text.empty()
            else:
                with st.spinner(f"🔄 Fetching {selected_status} orders..."):
                    orders = get_repair_orders(username, token, selected_status.lower())
                    all_orders.extend(orders)

            st.session_state.repair_data = all_orders
            st.session_state.last_fetch_time = datetime.now()
            st.session_state.selected_status = selected_status

if st.session_state.repair_data is not None:
    st.markdown("---")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Orders", len(st.session_state.repair_data))
    with col2:
        st.metric("Status Filter", st.session_state.get('selected_status', 'N/A'))
    with col3:
        if st.session_state.last_fetch_time:
            st.metric("Last Updated", st.session_state.last_fetch_time.strftime("%H:%M:%S"))

    st.markdown("---")

    display_repair_orders(st.session_state.repair_data, st.session_state.get('selected_status', 'All'))
else:
    st.info("👆 Enter your credentials and click **Fetch Data** to view repair orders")

    st.markdown("---")
    st.markdown("### 📌 Instructions")
    st.markdown("""
    1. **Enable JWT** in your Fleetrock account settings
    2. Enter your **Username** and **API Key** in the sidebar
    3. Select a **Status** to filter (or choose "All" for all statuses)
    4. Click **Fetch Data** to retrieve repair orders
    5. Use **Refresh** to update the data

    **Available Statuses:**
    - NOT STARTED - Orders not yet started
    - WAITING - Orders waiting for parts/approval
    - IN PROGRESS - Orders currently being worked on
    - FINISHED - Completed repairs
    - INVOICED - Orders that have been invoiced
    - PAID - Paid orders
    - DELETED - Deleted/cancelled orders
    """)

st.markdown("---")
st.markdown("*Powered by Fleetrock API | Love's Travel Stops*")
