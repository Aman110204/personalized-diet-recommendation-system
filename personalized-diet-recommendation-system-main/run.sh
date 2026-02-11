#!/usr/bin/env bash
set -e

uvicorn app.main:app --host "${API_HOST:-0.0.0.0}" --port "${API_PORT:-8010}"
