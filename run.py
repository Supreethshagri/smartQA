import subprocess
import sys
import time
import threading


def run_fastapi():
    subprocess.run([sys.executable, "-m", "uvicorn", "api:app", "--port", "8001"])


def run_streamlit():
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])


if __name__ == "__main__":
    print("Starting SmartQ&A...")
    print("  FastAPI  → http://localhost:8001")
    print("  Streamlit → http://localhost:8501")
    print()

    api_thread = threading.Thread(target=run_fastapi, daemon=True)
    api_thread.start()

    time.sleep(2)  # Let FastAPI start first

    run_streamlit()
