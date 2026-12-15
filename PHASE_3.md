# Phase 3: Data Processing & Baseline Splits

**Duration:** Days 3-4 (Dec 10-11, 2026)

## Status: Preprocessing & Split Infrastructure Ready

### Completed Setup
- [x] Repository structure from Phase 1-2
- [x] `collector.py` - GitHub issue fetcher
- [x] `labels.py` - Label mapping YAML loader
- [x] `preprocess.py` - Text cleaning module
- [x] `split_data.py` - Time-based train/val/test splitter
- [x] Label mapping YAMLs in `configs/label_mapping/`
- [x] `.env` with GitHub token

## User Work: Phase 3 Tasks

### Step 1: Run Data Preprocessing
```bash
# Method A: Using Makefile
make features

# Method B: Using Python directly
python -m src.issueclf.preprocess
```

The preprocessing script will:
1. Read raw JSONL files from `data/raw/`
2. Extract title and body from each issue
3. Clean text using `preprocess.py` (removes code blocks, URLs, stack traces)
4. Map GitHub labels to Category, Priority, Component, Team using YAML mappings
5. Output `data/processed/issues.parquet` with columns:
   - `text_clean`: cleaned concatenated text (title twice + body)
   - `category`, `priority`, `component`, `team`: mapped labels
   - `repo`, `created_at`, `number`, `title`, `body`: original fields

### Step 2: Verify Processed Data
```bash
# Check the processed parquet file
python -c "
import pandas as pd
df = pd.read_parquet('data/processed/issues.parquet')
print(f'Shape: {df.shape}')
print(f'Columns: {list(df.columns)}')
print(f'Category dist: {df.category.value_counts().to_dict()}')
print(f'Priority dist: {df.priority.value_counts().to_dict()}')
print(f'Component dist: {df.component.value_counts().to_dict()}')
print(f'Team dist: {df.team.value_counts().to_dict()}')
print(f'Sample:')
print(df[['title', 'category', 'priority', 'component', 'team']].head(3))
"
```

### Step 3: Run Time-Based Splits
```bash
# Using Makefile
make data  # Note: make data now includes both collection AND features

# Or run splitting directly
python -m src.issueclf.split_data
```

The splitting script will:
1. Read `data/processed/issues.parquet`
2. Perform time-based split per repo: oldest 70% train, next 15% val, newest 15% test
3. Output `data/splits/train.parquet`, `data/splits/val.parquet`, `data/splits/test.parquet`

### Step 4: Verify Splits
```bash
# Check each split
for split in ['train', 'val', 'test']:
    df = pd.read_parquet(f'data/splits/{split}.parquet')
    print(f'{split}: {len(df)} issues')
    print(f'  Date range: {df.created_at.min()} to {df.created_at.max()}')
    print(f'  Categories: {df.category.value_counts().to_dict()}')
    print()
```

### Step 5: Run Baseline Models (Majority & Keyword Rules)
```bash
# Using Makefile
make eval

# Or run baseline evaluation
python -c "
import pandas as pd
from collections import Counter

# Load val set
val = pd.read_parquet('data/splits/val.parquet')

# Majority class baseline for category
cat_counts = val.category.value_counts()
majority_cat = cat_counts.idxmax()
maj_accuracy = cat_counts.max() / len(val)
print(f'Category majority baseline: {majority_cat} ({maj_accuracy:.4f} accuracy)')

# Priority baseline
pri_counts = val.priority.value_counts()
print(f'Priority distribution: {pri_counts.to_dict()}')

# Keyword rules baseline
keywords_bug = ['crash', 'error', 'exception', 'fail', 'bug', 'broken']
val['keyword_category'] = val['text_clean'].str.lower().apply(
    lambda x: 'Bug' if any(kw in x for kw in keywords_bug) else 'Other'
)
keyword_acc = (val.keyword_category == val.category).mean()
print(f'Keyword rule accuracy: {keyword_acc:.4f}')
print(f'Keyword rule within-one-level MAE: N/A (need ordinal encoding)')
"
```

## Deliverables (End of Day 4)

### M2 (NLP / Features Lead):
- [ ] `data/processed/issues.parquet` exists with columns:
  - `text_clean`, `category`, `priority`, `component`, `team`, `repo`, `created_at`
- [ ] Preprocessing pipeline works end-to-end
- [ ] Label mapping handles edge cases (unknown labels → 'Unknown', 'Medium', 'Other')
- [ ] TF-IDF experiments documented (start with default: `TfidfVectorizer(ngram_range=(1,2), min_df=3, max_df=0.9, sublinear_tf=True, max_features=100k, stop_words='english')`)

### M1 (Data Engineer):
- [ ] `data/splits/train.parquet`, `data/splits/val.parquet`, `data/splits/test.parquet` exist
- [ ] Time-based split verified: train dates < val dates < test dates
- [ ] Splitting script produces correct 70/15/15 ratios per repo
- [ ] Data card updated with split statistics

### M3 (Modeling Lead):
- [ ] Baseline metrics computed on val set
  - Category macro-F1 (should be low without ML)
  - Priority macro-F1
  - Component top-1 accuracy
- [ ] Baseline results logged in `reports/metrics.json`
- [ ] Majority class and keyword rule scores documented

## Role-Specific Checklists

### M2 (NLP / Features Lead):
- [ ] Run `python -m src.issueclf.preprocess` and verify output
- [ ] Test label mapping with `python -m src.issueclf.labels`
- [ ] Verify text_clean column has no code block remnants
- [ ] Document TF-IDF experiment settings
- [ ] Begin thinking about feature n-grams (word vs char)

### M1 (Data Engineer):
- [ ] Run splitting script and verify date ordering
- [ ] Ensure no temporal leakage (train < val < test)
- [ ] Verify split sizes match 70/15/15 per repo
- [ ] Update data card with split stats

### M3 (Modeling Lead):
- [ ] Compute majority class baseline for each task
- [ ] Compute keyword rule baseline
- [ ] Log metrics to `reports/metrics.json`
- [ ] Note: Target Category macro-F1 >= 0.75, Priority macro-F1 >= 0.55 (from 01_PROJECT_OVERVIEW.md)

## Verification Commands Summary

```bash
# Full Phase 3 verification
echo "=== Processed Data ==="
python -c "
import pandas as pd
df = pd.read_parquet('data/processed/issues.parquet')
print(f'Shape: {df.shape}')
print(f'Columns: {list(df.columns)}')
print(f'Category dist: {df.category.value_counts().to_dict()}')
"

echo "=== Splits ==="
for split in train val test; do
  echo "$split: $(python -c \"import pandas as pd; print(len(pd.read_parquet('data/splits/$split.parquet')))\")"
done

echo "=== Baseline ==="
python -c "
import pandas as pd
val = pd.read_parquet('data/splits/val.parquet')
print(f'Val set size: {len(val)}')
print(f'Category majority: {val.category.value_counts().idxmax()}')
"
```