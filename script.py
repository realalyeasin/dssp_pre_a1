from pydriller import Repository
import re

REPO_URL = "https://github.com/apache/lucene"

ISSUE_IDS = ["LUCENE-12", "LUCENE-17", "LUCENE-701", "LUCENE-1200", "LUCENE-1799"]
pattern = re.compile(r'\b(' + '|'.join(ISSUE_IDS) + r')\b', re.IGNORECASE)

MAX_COMMITS = 500

unique_commits = {}

# ---------- collect commits ----------
for commit in Repository(REPO_URL, only_no_merge=True).traverse_commits():
    if commit.msg and pattern.search(commit.msg):
        if commit.hash not in unique_commits:
            unique_commits[commit.hash] = commit

    if len(unique_commits) >= MAX_COMMITS:
        break

# ---------- metrics ----------
total_commits = len(unique_commits)
total_files_changed = 0

dmm_values = []

for commit in unique_commits.values():
    try:
        mods = list(commit.modified_files)
    except Exception:
        continue

    total_files_changed += len(mods)

    for m in mods:
        if m.dmm_unit_size is not None:
            dmm_values.append(m.dmm_unit_size)
        if m.dmm_unit_complexity is not None:
            dmm_values.append(m.dmm_unit_complexity)
        if m.dmm_unit_interfacing is not None:
            dmm_values.append(m.dmm_unit_interfacing)

avg_files = total_files_changed / total_commits if total_commits else 0
avg_dmm = sum(dmm_values) / len(dmm_values) if dmm_values else 0

print(f"Total commits analyzed: {total_commits}")
print(f"Average number of files changed: {avg_files:.2f}")
print(f"Average DMM Metrics: {avg_dmm:.2f}")