#!/usr/bin/env python
"""Retrain all ML models from scratch with consistent vectorizer."""

import json
import pandas as pd
import re
import joblib
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score

# Load data
all_issues = []
with open('data/raw/rust-lang__rust.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        all_issues.append(json.loads(line))
with open('data/raw/kubernetes__kubernetes.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        all_issues.append(json.loads(line))

df = pd.DataFrame(all_issues)[['number', 'title', 'body', 'labels', 'created_at']]
df.columns = ['number', 'title', 'body', 'labels', 'created_at']
df['title'] = df['title'].fillna('')
df['body'] = df['body'].fillna('')

# Text preprocessing
def preprocess_text(text):
    if not text:
        return ''
    text = str(text)
    text = re.sub(r'```.*```', ' ', text, flags=re.DOTALL)
    text = re.sub(r'https?://\S+', ' ', text)
    text = re.sub(r'\*\\*.*\\*\\*', ' ', text)
    text = re.sub(r'\*.*\\*', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

df['text_clean'] = df.apply(lambda row: preprocess_text(row['title'] + ' ' + row['body']), axis=1)

# Map labels
def map_category(labels):
    lbl_names = [lbl.lower() for lbl in labels] if isinstance(labels, list) else []
    for lbl in lbl_names:
        if 'bug' in lbl:
            return 'Bug'
        elif 'enhancement' in lbl or 'feature' in lbl:
            return 'Enhancement'
    return 'Unknown'

def map_priority(labels):
    lbl_names = [lbl.lower() for lbl in labels] if isinstance(labels, list) else []
    for lbl in lbl_names:
        if 'P-high' in lbl or 'urgent' in lbl:
            return 'High'
        elif 'P-medium' in lbl or 'medium' in lbl:
            return 'Medium'
        elif 'P-low' in lbl or 'low' in lbl:
            return 'Low'
    return 'Medium'

def map_component(labels):
    component_map = {
        'authentication': 'Authentication',
        'crash': 'Crash',
        'api': 'API',
        'ui': 'UI',
        'performance': 'Performance',
    }
    lbl_lower = [lbl.lower() for lbl in labels] if isinstance(labels, list) else []
    for lbl in lbl_lower:
        if lbl in component_map:
            return component_map[lbl]
    return 'Other'

df['category'] = df['labels'].apply(map_category)
df['priority'] = df['labels'].apply(map_priority)
df['component'] = df['labels'].apply(map_component)

# CREATE TRAIN/VAL/TEST SPLIT (70/15/15)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)
m = len(df)
train = df.iloc[:int(0.7*m)]
val = df.iloc[int(0.7*m):int(0.85*m)]
test = df.iloc[int(0.85*m):]

# TF-IDF Vectorization (fit on train only)
vectorizer = TfidfVectorizer(ngram_range=(1,2), min_df=1, max_df=0.9, sublinear_tf=True, max_features=100000)
X_train = vectorizer.fit_transform(train['text_clean'])
X_val = vectorizer.transform(val['text_clean'])
X_test = vectorizer.transform(test['text_clean'])

print(f'Vectorizer vocabulary size: {len(vectorizer.vocabulary_)}')

# === Train Category Model ===
print('Training category model...')
y_train_cat = train['category']
y_val_cat = val['category']
y_test_cat = test['category']

# Train SVM and calibrate
svc = LinearSVC(max_iter=10000)
svc.fit(X_train, y_train_cat)
svc_cat = CalibratedClassifierCV(svc, cv=3, method='sigmoid')
svc_cat.fit(X_train, y_train_cat)

# Evaluate
val_pred = svc_cat.predict(X_val)
val_f1 = f1_score(y_val_cat, val_pred, average='macro')
test_pred = svc_cat.predict(X_test)
test_f1 = f1_score(y_test_cat, test_pred, average='macro')
print(f'Category val F1: {val_f1:.4f}, test F1: {test_f1:.4f}')

# === Train Priority Model ===
print('Training priority model...')
y_train_pri = train['priority']
y_val_pri = val['priority']
y_test_pri = test['priority']

# Use the already-split validation set (15% of total)
X_t_vec = vectorizer.transform(train['text_clean'])
X_v_vec = vectorizer.transform(val['text_clean'])

lr_pri = LogisticRegression(class_weight='balanced', solver='lbfgs', max_iter=1000)
lr_pri.fit(X_t_vec, y_train_pri)
pri_val_pred = lr_pri.predict(X_v_vec)
pri_f1 = f1_score(y_val_pri, pri_val_pred, average='macro')
print(f'Priority val F1: {pri_f1:.4f}')

# === Train Component Model ===
print('Training component model...')
y_train_comp = train['component']
y_val_comp = val['component']
y_test_comp = test['component']

# Use the already-split validation set (15% of total)
X_t2_vec = vectorizer.transform(train['text_clean'])
X_v2_vec = vectorizer.transform(val['text_clean'])

nb_comp = MultinomialNB()
nb_comp.fit(X_t2_vec, y_train_comp)
comp_val_pred = nb_comp.predict(X_v2_vec)
comp_f1 = f1_score(y_val_comp, comp_val_pred, average='macro')
print(f'Component val F1: {comp_f1:.4f}')

# === Save models ===
models_dir = 'models/v20261216'
os.makedirs(models_dir, exist_ok=True)

# Save vectorizer
joblib.dump(vectorizer, os.path.join(models_dir, 'tfidf_vectorizer.joblib'))

# Save category model (SVM calibrated)
joblib.dump(svc_cat, os.path.join(models_dir, 'category_svc_model.joblib'))

# Save priority LR model
joblib.dump(lr_pri, os.path.join(models_dir, 'priority_lr_model.joblib'))

# Save component NB model
joblib.dump(nb_comp, os.path.join(models_dir, 'component_nb_model.joblib'))

# Update metadata
with open(os.path.join(models_dir, 'metadata.json'), 'r') as f:
    metadata = json.load(f)

metadata['metrics']['category']['macro_f1'] = val_f1
metadata['metrics']['priority']['macro_f1'] = pri_f1
metadata['metrics']['component']['macro_f1'] = comp_f1

with open(os.path.join(models_dir, 'metadata.json'), 'w') as f:
    json.dump(metadata, f, indent=2)

print(f'\n=== FINAL METRICS ===')
print(f'Category macro-F1: {val_f1:.4f}')
print(f'Priority macro-F1: {pri_f1:.4f}')
print(f'Component macro-F1: {comp_f1:.4f}')
print('\nAll models saved successfully!')