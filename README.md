# AI Fitness Agent (Streamlit + OpenRouter)

A public Streamlit fitness dashboard using OpenRouter for AI workout, meal-plan, and chatbot responses.

## Run locally

1. Install Python 3.10+.
2. In this folder run: `python -m pip install -r requirements.txt`
3. Create `.streamlit/secrets.toml` with:

```toml
OPENROUTER_API_KEY = "your_private_key"
OPENROUTER_MODEL = "openrouter/free"
```

4. Run: `python -m streamlit run app.py`

## Deploy on Streamlit Community Cloud

1. Push `app.py`, `requirements.txt`, `.gitignore`, and `README.md` to the root of a GitHub repository.
2. Do NOT upload `.env`, `.streamlit/secrets.toml`, API keys, or `fitness.db`.
3. At https://share.streamlit.io, create an app from that repository, branch `main`, file `app.py`.
4. In Advanced settings > Secrets, paste:

```toml
OPENROUTER_API_KEY = "your_private_key"
OPENROUTER_MODEL = "openrouter/free"
```

5. Deploy.

## Notes

- `openrouter/free` routes requests to an available free model. Free model availability and limits can change; see https://openrouter.ai/openrouter/free/.
- Anonymous visitor tracker records are keyed by a random Streamlit session ID, not by the public display-name field. This is not an account or authentication system.
- The local SQLite database on Community Cloud is not durable storage. Records may be lost when the app restarts or is redeployed. Add a managed database if persistent records are required.
- Do not use this public app to collect sensitive medical information.
