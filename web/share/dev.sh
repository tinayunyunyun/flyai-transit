#!/bin/bash
cd "$(dirname "$0")"
exec /Users/yunzhi/.local/bin/pnpm dev --port "${PORT:-3847}"
