import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui_main import run_app  # Directly import the function

if __name__ == "__main__":
    run_app()  # Run the GUI
