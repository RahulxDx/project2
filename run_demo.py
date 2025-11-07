"""
Demo script to run the Agentic AI System for Drug Innovation Research
"""

import subprocess
import sys
import os

def main():
    """Run the Streamlit application"""
    print("=" * 60)
    print("Agentic AI System for Drug Innovation Research")
    print("=" * 60)
    print()
    print("Starting the Streamlit application...")
    print("The application will open in your default web browser.")
    print("If it doesn't open automatically, go to: http://localhost:8501")
    print()
    print("Sample queries to try:")
    print("  • Remdesivir")
    print("  • COVID-19 treatment")
    print("  • Oncology immunotherapy")
    print("  • Alzheimer's drugs")
    print("  • Diabetes medications")
    print()
    print("Press Ctrl+C to stop the application")
    print("=" * 60)
    
    try:
        # Run streamlit
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], check=True)
    except KeyboardInterrupt:
        print("\nApplication stopped by user.")
    except subprocess.CalledProcessError as e:
        print(f"Error running application: {e}")
        print("Make sure you have installed all dependencies with: pip install -r requirements.txt")
    except FileNotFoundError:
        print("Streamlit not found. Please install it with: pip install streamlit")

if __name__ == "__main__":
    main()
