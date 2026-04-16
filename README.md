## Setup

1. Create virtual env:

```bash
python -m venv venv
source venv/bin/activate    # mac/linux
venv\Scripts\activate     # windows
2.	Install requirements:
pip install -r requirements.txt
3.	Initialize DB & seed sample data (optional):
python -c "from db import init_db; init_db()"
# then run app and use Export -> Load sample dataset
4.	Run the app:
streamlit run streamlit_app.py
Open the app in your browser, register a user, and start adding sales. ```
