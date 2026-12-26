# The website as an image, for hosts such as Railway. See docs/GOING_ONLINE.md.
FROM python:3.13-slim
WORKDIR /site
COPY requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock
# Only the two folders the site needs. Never the whole folder: it can hold .env and saved trials.
COPY debate ./debate
COPY web ./web
RUN useradd --no-create-home site
USER site
ENV SITE_HOSTED=1
ENV HOST=0.0.0.0
ENV PYTHONUNBUFFERED=1
# Used when OpenRouter's free calls run out.
ENV DEBATE_BACKUP_MODEL=google_genai:gemini-3.5-flash-lite
CMD ["python", "-m", "web"]
