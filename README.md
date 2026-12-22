# My Study Planner

A Streamlit app for tasks, habits, study sessions, exam countdowns and a study timer.

## Run it

Needs Python 3.12 or newer.

    pip install -r requirements.txt
    python seed_data.py    # optional: adds the subjects and IA exam dates
    streamlit run app.py

## Your data

Everything is stored in `study_planner.db` next to the code. It is not committed to Git,
so back it up yourself. The app has no login: anyone who can open it can see and change
everything. Some hosts erase local files on restart.
