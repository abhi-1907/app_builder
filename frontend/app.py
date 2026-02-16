#frontend/app.py

import streamlit as st
from components.ui_helpers import (
    set_page_config,
    show_title,
    show_footer,
    get_user_input,
    show_progress,
    show_status,
    show_generation_summary,
    download_button
)
from services.api_client import APIClient
import time


# =====================================
# 🚀 Streamlit App Entry Point
# =====================================

def main():
    # Setup
    set_page_config()
    show_title()

    # Initialize API client (backend FastAPI)
    api = APIClient(base_url="http://localhost:8000")

    # Collect user input
    user_input = get_user_input()

    if user_input["submitted"]:
        if not user_input["idea"]:
            show_status(False, "Please describe your app idea first.")
            st.stop()

        # Step 1: Show progress start
        progress_bar = st.empty()
        progress_bar.progress(10, "Analyzing your idea...")

        # Step 2: Send to backend
        try:
            st.write("🧠 Sending your idea to the AI builder...")
            time.sleep(1)

            response = api.generate_app(
                app_idea=user_input["idea"],
                features=user_input["features"],
                platform=user_input["platform"],
                complexity=user_input["complexity"]
            )
            if not response:
                show_status(False, "Backend did not respond. Check logs.")
                return
            print(response)

            progress_bar.progress(70, "Packaging your app files...")

            # Step 3: Display summary
            summary = response.get("summary", {})
            show_generation_summary(summary)

            # Step 4: Handle zip file
            zip_data = response.get("zip_data", None)
            if zip_data:
                zip_bytes = bytes.fromhex(zip_data)  # Convert from hex string
                download_button(zip_bytes, "generated_app.zip")
                progress_bar.progress(100)
                show_status(True, "App successfully generated and ready to download!")
            else:
                show_status(False, "Failed to retrieve packaged app.")
        except Exception as e:
            show_status(False, f"Unexpected error: {e}")

    show_footer()


if __name__ == "__main__":
    main()
