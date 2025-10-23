import streamlit as st
import pandas as pd
from storage.db import DatabaseManager
from filters import apply_filters
import streamlit as st
import pandas as pd
from storage.db import DatabaseManager
from filters import apply_filters


def main():
    st.title("Job Aggregator Dashboard")

    # Initialize database connection
    db = DatabaseManager()
    import asyncio
import streamlit as st
import pandas as pd
from storage.db import DatabaseManager
from filters import apply_filters
import asyncio
import traceback
from pymongo.errors import ServerSelectionTimeoutError


def main():
    st.title("Job Aggregator Dashboard")

    # Initialize database connection
    db = DatabaseManager()

    try:
        # Sidebar filters
        st.sidebar.title("Filters")

        # Date range filter
        st.sidebar.subheader("Date Range")
        start_date = st.sidebar.date_input("Start Date")
        end_date = st.sidebar.date_input("End Date")

        # Location filter
        # DatabaseManager.list_jobs is async; run synchronously here
        try:
            jobs_list = asyncio.run(db.list_jobs())
        except Exception as e:
            # If MongoDB isn't running, pymongo will raise ServerSelectionTimeoutError.
            # Catch it and show a friendly warning in the dashboard, then use an empty job list.
            root_cause = e
            # unwrap chained exceptions to find a ServerSelectionTimeoutError
            while getattr(root_cause, '__cause__', None):
                root_cause = root_cause.__cause__
            if isinstance(root_cause, ServerSelectionTimeoutError) or 'ServerSelectionTimeoutError' in repr(e):
                st.warning(
                    "Cannot connect to MongoDB at the configured URI (localhost:27017). "
                    "Start MongoDB or update `MONGODB_URI` in your environment. Showing no jobs for now."
                )
            else:
                # unexpected error: show traceback for debugging
                st.error(f"Error while loading jobs: {e}")
                st.text(traceback.format_exc())
            jobs_list = []
        locations = ["All"] + sorted({job.get("location", "") for job in jobs_list if job.get("location")})
        selected_location = st.sidebar.selectbox("Location", locations)

        # Company filter
        companies = ["All"] + sorted({job.get("company", "") for job in jobs_list if job.get("company")})
        selected_company = st.sidebar.selectbox("Company", companies)

        # Salary range filter
        st.sidebar.subheader("Salary Range")
        min_salary = st.sidebar.number_input("Minimum Salary", min_value=0)
        max_salary = st.sidebar.number_input("Maximum Salary", min_value=0)

        # Status filter
        status_options = ["All", "active", "filled", "expired"]
        selected_status = st.sidebar.selectbox("Status", status_options)

        # WhatsApp channels in sidebar
        st.sidebar.markdown("---")
        st.sidebar.subheader("WhatsApp Channels")
        st.sidebar.write("Join our public channels for updates and discussions:")
        st.sidebar.markdown("[WhatsApp Channel 1](https://whatsapp.com/channel/0029Va6I79K60eBfQ92DwH0W)")
        st.sidebar.markdown("[WhatsApp Channel 2](https://whatsapp.com/channel/0029VaITGBX3AzNRgmw8YF3T)")
        st.sidebar.markdown("[WhatsApp Channel 3](https://whatsapp.com/channel/0029VaMEPPU89incD3YzsI3R)")

        # Apply filters
        filters = {
            "start_date": start_date,
            "end_date": end_date,
            "location": None if selected_location == "All" else selected_location,
            "company": None if selected_company == "All" else selected_company,
            "min_salary": None if min_salary == 0 else min_salary,
            "max_salary": None if max_salary == 0 else max_salary,
            "status": None if selected_status == "All" else selected_status,
        }

        # If DB is empty/unavailable, load sample jobs
        if not jobs_list:
            import json, os
            sample_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'jobs_sample.json')
            sample_path = os.path.normpath(sample_path)
            try:
                with open(sample_path, 'r', encoding='utf-8') as f:
                    jobs_list = json.load(f)
                    st.info('Using sample job data (MongoDB not available).')
            except Exception:
                # keep jobs_list as empty list
                pass

        # Get filtered jobs
        jobs = apply_filters(jobs_list, filters)

        # Convert to DataFrame for display
        if jobs:
            df = pd.DataFrame(jobs)

            # Show WhatsApp channels banner in main area
            st.markdown("---")
            st.markdown("#### Join our WhatsApp channels")
            cols = st.columns(3)
            cols[0].markdown("[**Channel 1**](https://whatsapp.com/channel/0029Va6I79K60eBfQ92DwH0W)")
            cols[1].markdown("[**Channel 2**](https://whatsapp.com/channel/0029VaITGBX3AzNRgmw8YF3T)")
            cols[2].markdown("[**Channel 3**](https://whatsapp.com/channel/0029VaMEPPU89incD3YzsI3R)")

            # Display metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Jobs", len(df))
            with col2:
                st.metric("Active Jobs", len(df[df.get('status') == 'active']) if 'status' in df.columns else 0)
            with col3:
                st.metric("Companies", int(df['company'].nunique()) if 'company' in df.columns else 0)

            # Display job listings
            st.subheader("Job Listings")
            for job in jobs:
                title = job.get('title', 'Untitled')
                company = job.get('company', 'Unknown')
                with st.expander(f"{title} at {company}"):
                    st.write(f"**Location:** {job.get('location', 'N/A')}")
                    salary = job.get('salary')
                    if salary:
                        st.write(f"**Salary:** {salary}")
                    st.write("**Description:**")
                    # Show full description with ability to copy or collapse/expand
                    desc = job.get('description', '')
                    if desc:
                            st.write(desc)
                            # small copy button: JSON-encode the description to safely embed in JS
                            try:
                                import json as _json
                                js_string = _json.dumps(desc)
                            except Exception:
                                js_string = '""'
                            copy_desc_html = f'<button onclick="navigator.clipboard.writeText({js_string});">Copy description</button>'
                            st.markdown(copy_desc_html, unsafe_allow_html=True)
                    else:
                        st.write('')
                    if job.get('requirements'):
                        st.write("**Requirements:**")
                        for req in job.get('requirements', []):
                            st.write(f"- {req}")
                    if job.get('benefits'):
                        st.write("**Benefits:**")
                        for benefit in job.get('benefits', []):
                            st.write(f"- {benefit}")
                    st.write(f"**Posted:** {job.get('created_at', 'N/A')}")
                    st.write(f"**Status:** {job.get('status', 'N/A')}")
                    # Apply link/button
                    apply_url = job.get('apply_url') or job.get('apply_link') or job.get('url')
                    if apply_url:
                        st.markdown(f"[Apply now]({apply_url})")
        else:
            st.info("No jobs found matching the selected filters.")

        # Fetch recent WhatsApp channel messages from API and display
        st.markdown("---")
        st.subheader("Recent WhatsApp channel messages")
        # Small Postman-like form to send a test WhatsApp webhook
        st.markdown("#### Send test WhatsApp message (Postman-like)")
        with st.form(key='whatsapp_test_form'):
            test_channel = st.text_input('channel_id', value='0029Va6I79K60eBfQ92DwH0W')
            test_sender = st.text_input('sender', value='+123456789')
            test_message = st.text_area('message', value='Test message from dashboard')
            test_ts = st.text_input('timestamp (ISO)', value='')
            webhook_token = st.text_input('X-Webhook-Token (if used)', value='')
            submit = st.form_submit_button('Send test webhook')
        if submit:
            try:
                import requests
                headers = {'Content-Type': 'application/json'}
                if webhook_token:
                    headers['X-Webhook-Token'] = webhook_token
                payload = {
                    'channel_id': test_channel,
                    'sender': test_sender,
                    'message': test_message,
                }
                if test_ts:
                    payload['timestamp'] = test_ts
                resp = requests.post('http://127.0.0.1:8000/whatsapp/webhook', json=payload, headers=headers, timeout=3)
                st.write(f"Webhook POST status: {resp.status_code}")
                try:
                    st.json(resp.json())
                except Exception:
                    st.write(resp.text)
            except Exception as e:
                st.error(f"Failed to send webhook: {e}")
        try:
            import requests
            resp = requests.get('http://127.0.0.1:8000/whatsapp/messages?limit=100', timeout=2)
            if resp.status_code == 200:
                messages = resp.json()
                if messages:
                    # Group messages by channel_id
                    from collections import defaultdict
                    grouped = defaultdict(list)
                    for m in messages:
                        grouped[m.get('channel_id', 'unknown')].append(m)

                    # Only show messages from the three configured channels
                    allowed_channels = {
                        '0029Va6I79K60eBfQ92DwH0W',
                        '0029VaITGBX3AzNRgmw8YF3T',
                        '0029VaMEPPU89incD3YzsI3R'
                    }
                    import re
                    url_re = re.compile(r"https?://[\w\-./?&=%#]+")
                    for channel_id, msgs in grouped.items():
                        # Normalize channel_id if it's a full URL
                        normalized = channel_id
                        if channel_id.startswith('http'):
                            # try extract trailing id
                            parts = channel_id.rstrip('/').split('/')
                            normalized = parts[-1]
                        if normalized not in allowed_channels:
                            continue
                        st.markdown(f"### Channel: {normalized}")
                        open_url = f"https://whatsapp.com/channel/{normalized}"
                        st.markdown(f"[Open channel]({open_url})")
                        for m in msgs:
                            ts = m.get('timestamp', m.get('received_at', ''))
                            message_text = m.get('message', '')
                            cols = st.columns([6,1,1])
                            # Display message as job description
                            cols[0].write(f"**{ts}** — {message_text}")
                            sender = m.get('sender', '')
                            # Copy sender button
                            copy_button_html = f"<button onclick=\"navigator.clipboard.writeText('{sender}');\">Copy sender</button>"
                            cols[1].markdown(copy_button_html, unsafe_allow_html=True)
                            # Try to extract a URL to use as Apply link
                            found = url_re.search(message_text)
                            if found:
                                apply_link = found.group(0)
                                cols[2].markdown(f"[Apply]({apply_link})")
                            else:
                                cols[2].write("")
                else:
                    st.info("No WhatsApp messages found.")
            else:
                st.warning("Could not fetch WhatsApp messages from API.")
        except Exception:
            st.warning("Unable to reach WhatsApp messages API (is the FastAPI server running?).")

    finally:
        # Close database connection
        try:
            db.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()