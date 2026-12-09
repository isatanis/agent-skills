#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_DIR="${HOME}/.config/agent-skills"
LOCAL_OVERRIDES="${CONFIG_DIR}/local.md"
RULE_SRC="${HOME}/.agents/skills/agent-onboard/agent-autonomy.md"

link_skill() {
  local src="$1"
  local dest="$2"
  local scope="$3"
  if [ -d "${dest}" ] && [ ! -L "${dest}" ]; then
    local backup_dir="${CONFIG_DIR}/backups/$(date +%Y%m%d%H%M%S)"
    local backup="${backup_dir}/${scope}-$(basename "${dest}")"
    mkdir -p "${backup_dir}"
    echo "Backing up existing directory to: ${backup}"
    mv "${dest}" "${backup}"
  fi
  ln -sfn "${src}" "${dest}"
}

mkdir -p "${CONFIG_DIR}" "${HOME}/.agents/skills"

# 1. Symlink all skills into ~/.agents/skills/ (and ~/.claude/skills/ if Claude Code is present)
installed_skills=()
for skill_dir in "${REPO_DIR}/skills"/*; do
  [ -d "${skill_dir}" ] || continue
  skill_name="$(basename "${skill_dir}")"
  link_skill "${skill_dir}" "${HOME}/.agents/skills/${skill_name}" "agents"
  if [ -d "${HOME}/.claude" ]; then
    mkdir -p "${HOME}/.claude/skills"
    link_skill "${skill_dir}" "${HOME}/.claude/skills/${skill_name}" "claude"
  fi
  installed_skills+=("${skill_name}")
done

# 2. Wire Cursor global rules (if Cursor is present)
if [ -d "${HOME}/.cursor" ]; then
  mkdir -p "${HOME}/.cursor/rules"
  ln -sfn "${RULE_SRC}" "${HOME}/.cursor/rules/agent-autonomy.mdc"
  if [ -f "${LOCAL_OVERRIDES}" ]; then
    ln -sfn "${LOCAL_OVERRIDES}" "${HOME}/.cursor/rules/agent-autonomy-local.mdc"
  fi
fi

# 3. Wire Claude Code global rules via ~/.claude/rules/ (if Claude Code is present)
if [ -d "${HOME}/.claude" ]; then
  mkdir -p "${HOME}/.claude/rules"
  ln -sfn "${RULE_SRC}" "${HOME}/.claude/rules/agent-autonomy.md"
  if [ -f "${LOCAL_OVERRIDES}" ]; then
    ln -sfn "${LOCAL_OVERRIDES}" "${HOME}/.claude/rules/agent-autonomy-local.md"
  fi
fi

echo "Installed agent-skills from ${REPO_DIR}:"
echo "  - Skills linked: ${installed_skills[*]}"
[ -d "${HOME}/.cursor" ] && echo "  - Cursor rules:  ~/.cursor/rules/agent-autonomy.mdc"
[ -d "${HOME}/.claude" ] && echo "  - Claude rules:  ~/.claude/rules/agent-autonomy.md"
if [ -f "${LOCAL_OVERRIDES}" ]; then
  echo "  - Local config:  ${LOCAL_OVERRIDES} (linked)"
else
  echo "  - Local config:  not created yet — run the agent-onboard skill once"
fi
