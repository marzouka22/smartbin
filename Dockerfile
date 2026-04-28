# ── Base image ────────────────────────────────────────────────────────────────
FROM python:3.11-slim

# ── Metadata ──────────────────────────────────────────────────────────────────
LABEL maintainer="Salim Marzouka"
LABEL description="SmartBin - Intelligent Waste Sorting System"

# ── Set working directory ─────────────────────────────────────────────────────
WORKDIR /app

# ── Install system dependencies ───────────────────────────────────────────────
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# ── Copy requirements first (for Docker cache optimization) ───────────────────
COPY requirements.txt .

# ── Install Python dependencies ───────────────────────────────────────────────
RUN pip install --no-cache-dir -r requirements.txt

# ── Copy application files ────────────────────────────────────────────────────
COPY app.py .
COPY templates/ templates/
COPY static/ static/

# ── Copy ML model ─────────────────────────────────────────────────────────────
COPY model_tri_dechets.h5 .
COPY best_model.h5 .

# ── Expose port ───────────────────────────────────────────────────────────────
EXPOSE 5000

# ── Environment variables ─────────────────────────────────────────────────────
ENV FLASK_APP=app.py
ENV FLASK_ENV=production
ENV PYTHONUNBUFFERED=1

# ── Run the application ───────────────────────────────────────────────────────
CMD ["python", "app.py"]
