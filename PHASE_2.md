# Phase 2: Data Collection & Label Mapping

**Duration:** Days 2-3 (Dec 9-10, 2026)

## Status: Infrastructure Ready

### Completed Setup
- [x] Repository structure created (see PHASE_1.md)
- [x] Makefile with `make data` target
- [x] `.env.example` with `GITHUB_TOKEN` placeholder
- [x] `collector.py` created in `src/issueclf/`
- [x] `labels.py` created in `src/issueclf/`
- [x] Label mapping YAMLs created in `configs/label_mapping/`
  - `category_mapping.yaml`
  - `priority_mapping.yaml`
  - `component_mapping.yaml`
  - `team_mapping.yaml`
- [x] Git repo initialized with `main` and `dev` branches

## User Work: Phase 2 Tasks

### Step 1: Set GitHub Token
```bash
# 1. Get a GitHub personal access token:
#    Visit: https://github.com/settings/tokens
#    Generate token with 'repo' scope (read-only is fine)
# 2. Copy to .env file
cp .env.example .env
# 3. Edit .env and add your token
echo 'GITHUB_TOKEN=ghp_your_token_here' >> .env
```

### Step 2: Run the GitHub Collector
```bash
# Method A: Using Makefile (if make is available)
make data

# Method B: Using Python directly
python -m src.issueclf.collect --repos rust-lang/rust,kubernetes/kubernetes
```

### Step 3: Verify Collected Data
```bash
# Check the raw JSONL files exist
ls -lh data/raw/

# Inspect a single issue
head -1 data/raw/rust-lang__rust.jsonl | python -m json.tool

# Count total issues per repo
python -c "
import json
for repo in ['rust-lang__rust', 'kubernetes__kubernetes']:
    count = 0
    with open(f'data/raw/{repo}.jsonl') as f:
        for line in f:
            count += 1
    print(f'{repo}: {count} issues')
"
```

### Step 4: Verify Label Mappings
```bash
# Test the label mapping
python -c "
from src.issueclf.labels import map_category, map_priority, map_component, map_team

cat_map = {'bug': 'Bug', 'enhancement': 'Enhancement', 'feature-request': 'Feature-request'}
pri_map = {'P-high': 'High', 'P-medium': 'Medium', 'P-low': 'Low'}
comp_map = {'Authentication': 'Authentication', 'Crash': 'Crash'}
team_map = {'T-compiler': 'T-compiler'}

# Test with sample GitHub labels
print('Category (bug):', map_category('bug', cat_map))
print('Priority (P-high):', map_priority('P-high', pri_map))
print('Component (Authentication):', map_component('Authentication', comp_map))
print('Team (T-compiler):', map_team('T-compiler', team_map))
print('Category (unknown):', map_category('unknown', cat_map))
"
```

### Step 5: Check Label Distribution
```bash
# Analyze label distribution in collected data
python -c "
import json
from collections import Counter

for repo in ['rust-lang__rust', 'kubernetes__kubernetes']:
    priorities = Counter()
    categories = Counter()
    components = Counter()
    teams = Counter()
    
    with open(f'data/raw/{repo}.jsonl') as f:
        for line in f:
            issue = json.loads(line)
            lbls = issue.get('labels', [])
            for lbl in lbls:
                name = lbl.get('name', '') if isinstance(lbl, dict) else ''
                # Priorities
                if 'P-' in name or 'priority' in name.lower():
                    priorities[name] += 1
                # Categories  
                if 'bug' in name.lower():
                    categories['Bug'] += 1
                if 'enhancement' in name.lower() or 'feature' in name.lower():
                    categories['Enhancement'] += 1
    
    print(f'--- {repo} ---')
    print(f'Priority labels: {priorities.most_common(5)}')
    print(f'Category labels: {categories.most_common(5)}')
"
```

## Deliverables (End of Day 3)

### M1 (Data Engineer):
- [ ] `data/raw/rust-lang__rust.jsonl` exists with rust issues
- [ ] `data/raw/kubernetes__kubernetes.jsonl` exists with k8s issues
- [ ] `make data` command works (or `python -m src.issueclf.collect`)
- [ ] Raw JSONL schema verified: `number, title, body, labels, state, created_at, closed_at, comments, user, html_url`
- [ ] Collector filters out pull requests successfully

### M2 (NLP / Features Lead):
- [ ] Label mapping YAMLs created and validated
- [ ] `src/issueclf/labels.py` can map GitHub labels to Category/Priority/Component/Team
- [ ] Default mappings handle unknown labels gracefully
- [ ] Mapping files documented with rationale

## Role-Specific Checklists

### M1 (Data Engineer):
- [ ] Run collector for both core repos
- [ ] Verify JSONL schema matches requirements
- [ ] Deduplicate issues if needed
- [ ] Prepare data card with issue counts and label distributions

### M2 (NLP / Features Lead):
- [ ] Review and adjust label mapping YAMLs
- [ ] Test mapping with actual issue data
- [ ] Document mapping decisions
- [ ] Begin preprocessing script development ( Phase 3)

## Verification Commands Summary

```bash
# Full Phase 1-2 verification
echo "=== Git Repo ==="
git branch -v

echo "=== Data Files ==="
ls -lh data/raw/

echo "=== Quick Label Test ==="
python -c "
from src.issueclf.labels import map_category, map_priority
print('Category:', map_category('bug', {'bug': 'Bug'}))
print('Priority:', map_priority('P-high', {'P-high': 'High'}))
"

echo "=== API Token ==="
cat .env
```