#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_DIR="$(cd "${SCRIPT_DIR}/../skills/prd-generator" && pwd)"
TARGET_ROOT="${HOME}/.gemini/config/skills"
TARGET_DIR="${TARGET_ROOT}/prd-generator"

if [[ ! -d "${SOURCE_DIR}" ]]; then
  echo "Error: Source skill folder not found: ${SOURCE_DIR}" >&2
  exit 1
fi

mkdir -p "${TARGET_ROOT}"
rm -rf "${TARGET_DIR}"
cp -R "${SOURCE_DIR}" "${TARGET_DIR}"

echo "Installed prd-generator skill globally to: ${TARGET_DIR}"
