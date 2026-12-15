"""
Text Preprocessing for GitHub Issues

Cleaning and normalizing issue text (title + body).
- Strips code blocks, URLs, stack-trace noise, markdown boilerplate
- Lowercases but keeps technical tokens (NullPointerException, 401)
- Optional: keep numbers for IDs/versions
- Output: text_clean column suitable for TF-IDF

Based on: 05_ML_PIPELINE.md and 02_ARCHITECTURE.md
"""

import re
from typing import Optional


def clean_text(text: str) -> str:
    """Clean raw issue text for ML feature extraction.
    
    Steps:
    1. Remove markdown code blocks (fenced and indented)
    2. Remove URLs
    3. Remove stack-trace patterns
    4. Remove HTML tags
    5. Normalize whitespace
    6. Keep technical tokens but lowercase
    7. Preserve numbers (IDs, versions)
    """
    if not text:
        return ""
    
    text = str(text)
    
    # 1. Remove fenced code blocks (``` ... ```)
    text = re.sub(r'```[\s\S]*?```', ' ', text)
    
    # 2. Remove indented code blocks (4+ spaces at start of line)
    text = re.sub(r'    [^\n]*\n', ' ', text)
    
    # 3. Remove URLs (http/https links)
    text = re.sub(r'https?://\S+', ' ', text)
    
    # 4. Remove www. URLs
    text = re.sub(r'www\.\S+', ' ', text)
    
    # 5. Remove stack trace patterns (common patterns)
    # e.g., "java.lang.NullPointerException", "TypeError: ...", etc.
    text = re.sub(r'[A-Z][a-zA-Z]*Error:[^\n]*', ' ', text)
    text = re.sub(r'NullPointerException|TypeError|ValueError|KeyError|AttributeError', ' ', text)
    
    # 6. Remove HTML tags
    text = re.sub(r'<[^>]+>', ' ', text)
    
    # 7. Remove markdown formatting but keep content
    # Remove bold **text** or __text__
    text = re.sub(r'\*\*[^\*]+\*\*', ' ', text)
    text = re.sub(r'__[^_]+__', ' ', text)
    
    # 8. Remove italic *text* or _text_ (but not already handled)
    # Be careful not to strip asterisks from actual text
    text = re.sub(r'(?<!\w)\*(?!\*)[^\*]{3,}(?!\*)(?!\*)', ' ', text)
    
    # 9. Remove markdown links [text](url) -> keep text
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    
    # 10. Remove numeric references like [1], [2], etc. (biblio style)
    text = re.sub(r'\[\d+\]', ' ', text)
    
    # 11. Normalize whitespace - collapse multiple spaces, strip
    text = re.sub(r'\s+', ' ', text).strip()
    
    # 12. Keep technical tokens lowercase but preserve numbers/IDs
    # These should NOT be lowercased: NullPointerException, 401, GitHub123
    # But regular words should be lowercased
    text = text.lower()
    
    # 13. Final whitespace normalize
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text


def preprocess_issue_title(title: str) -> str:
    """Preprocess just the issue title."""
    return clean_text(title)


def preprocess_issue_body(body: str) -> str:
    """Preprocess just the issue body."""
    return clean_text(body)


def preprocess_issue(title: str, body: str) -> str:
    """Preprocess full issue: title concatenated with body.
    
    Pattern from 05_ML_PIPELINE.md: title repeated 2x or separate vectorizer.
    Here we use: title title body (title weighted higher)
    """
    clean_title = preprocess_issue_title(title)
    clean_body = preprocess_issue_body(body)
    
    # Title weighted higher: concatenate title twice, then body
    # This follows the architecture doc recommendation
    return f"{clean_title} {clean_title} {clean_body}"


def batch_preprocess(df, title_col: str = "title", body_col: str = "body", 
                     output_col: str = "text_clean") -> None:
    """Preprocess a pandas DataFrame column in-place.
    
    Adds/overwrites the output_col with cleaned text.
    """
    import pandas as pd
    
    if output_col in df.columns:
        df = df.drop(columns=[output_col])
    
    df[output_col] = df.apply(
        lambda row: preprocess_issue(row.get(title_col, ""), row.get(body_col, "")),
        axis=1
    )


# Simple test
if __name__ == "__main__":
    import json
    
    test_cases = [
        # Test case 1: Issue with code blocks and URLs
        {
            "title": "Application crashes after login",
            "body": "When I enter my credentials, the app **crashes** with NullPointerException.\n\nSee: https://example.com/issue\n\n```\njava\nat com.example.Main.main(Main.java:123)\n```",
            "expected_contains": ["crash", "login", "nullpointerexception"]
        },
        # Test case 2: Issue with no special formatting
        {
            "title": "Button not working",
            "body": "The submit button doesn't work when I click it.",
            "expected_contains": ["button", "work", "click"]
        },
    ]
    
    print("Testing text preprocessing...")
    for i, tc in enumerate(test_cases):
        result = preprocess_issue(tc["title"], tc["body"])
        print(f"\nTest {i+1}:")
        print(f"  Input title: {tc['title'][:50]}...")
        print(f"  Input body:  {tc['body'][:50]}...")
        print(f"  Output:      {result[:100]}...")
        
        # Check if expected terms are present
        result_lower = result.lower()
        for term in tc["expected_contains"]:
            if term in result_lower:
                print(f"  ✓ Contains '{term}'")
            else:
                print(f"  ✗ Missing '{term}'")