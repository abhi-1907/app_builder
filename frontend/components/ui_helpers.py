import streamlit as st
from typing import Optional, List


# ==========================
# 🎨 GENERAL UI COMPONENTS
# ==========================

def set_page_config():
    """Sets up page title, icon, and layout for the Streamlit app."""
    st.set_page_config(
        page_title="AI App Builder",
        page_icon="🤖",
        layout="wide"
    )


def show_title():
    """Displays the main page title and description."""
    st.title("🤖 AI App Builder")
    st.markdown("""
        Build fully functional apps using your ideas — powered by AI.  
        Describe your app, choose features, and let the builder handle the rest!
    """)
    st.divider()


def show_footer():
    """Displays footer info."""
    st.markdown("---")
    st.caption("🚀 Built with FastAPI, Streamlit, and Ollama LLaMA3 — Offline Ready")


# ==========================
# 🧩 INPUT + FEEDBACK COMPONENTS
# ==========================

def get_user_input() -> dict:
    """Collects user input for app generation."""
    with st.form("app_builder_form"):
        st.subheader("🧠 Describe Your App")

        idea = st.text_area(
            "What app would you like to build?",
            placeholder="Example: A personal finance tracker that helps visualize expenses..."
        )

        features = st.text_input(
            "List key features (comma-separated):",
            placeholder="login, dashboard, charts, PDF export"
        )
        features_list = [f.strip() for f in features.split(",") if f.strip()]

        col1, col2 = st.columns(2)
        platform = col1.selectbox(
            "Target Platform:",
            ["web", "mobile", "desktop"],
            index=0
        )

        complexity = col2.selectbox(
            "App Complexity:",
            ["low", "medium", "high"],
            index=1
        )

        submitted = st.form_submit_button("🚀 Generate App")

        return {
            "submitted": submitted,
            "idea": idea,
            "features": features_list,
            "platform": platform,
            "complexity": complexity
        }


def show_progress(message: str, percent: int):
    """Displays a progress bar with a custom message."""
    progress_bar = st.progress(percent)
    st.write(f"**{message}**")
    return progress_bar


def show_status(success: bool, message: str):
    """Displays a success or error message."""
    if success:
        st.success(f"✅ {message}")
    else:
        st.error(f"❌ {message}")


# ==========================
# 📦 RESULT DISPLAY
# ==========================

def show_generation_summary(summary: Optional[dict]):
    """Displays a structured summary of what the AI generated."""
    if not summary:
        st.info("No summary available yet.")
        return

    st.subheader("📋 App Summary")
    st.json(summary)


def download_button(file_content: bytes, filename: str):
    """Adds a download button for the generated ZIP."""
    st.download_button(
        label="⬇️ Download Generated App",
        data=file_content,
        file_name=filename,
        mime="application/zip",
    )
