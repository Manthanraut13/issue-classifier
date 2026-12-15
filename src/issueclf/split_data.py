"""
Time-Based Train/Val/Test Splits

Implements time-based splitting per repository as described in 09_EVALUATION_PLAN.md:
- Oldest 70% → train
- Next 15% → val  
- Newest 15% → test

This prevents leakage from near-duplicate issues across splits,
which would inflate metrics if using random splitting.
"""

import pandas as pd
from typing import Tuple, Optional
from datetime import datetime


def time_based_split(df: pd.DataFrame, 
                     date_col: str = "created_at",
                     train_ratio: float = 0.7,
                     val_ratio: float = 0.15,
                     test_ratio: float = 0.15,
                     seed: int = 42) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split data into train/val/test using time-based ordering.
    
    Strategy per 09_EVALUATION_PLAN.md:
    - Oldest 70% → train (models learn from historical issues)
    - Next 15% → val (hyperparameter tuning, early stopping)
    - Newest 15% → test (final evaluation, untouched)
    
    Important: Test set is touched only once at the end.
    
    Args:
        df: Input DataFrame with issue data
        date_col: Column name containing issue creation dates
        train_ratio: Fraction for training set
        val_ratio: Fraction for validation set
        test_ratio: Fraction for test set
        seed: Random seed for reproducibility
    
    Returns:
        (train, val, test) DataFrames
    """
    # Validate ratios
    assert abs(train_ratio + val_ratio + test_ratio - 1.0) < 1e-10, \
        f"Ratios must sum to 1.0, got {train_ratio + val_ratio + test_ratio}"
    
    # Parse dates
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    
    # Sort by date (oldest first)
    df = df.sort_values(by=date_col, ascending=True).reset_index(drop=True)
    
    n = len(df)
    train_size = int(n * train_ratio)
    val_size = int(n * val_ratio)
    
    # Split
    train = df.iloc[:train_size].copy()
    val = df.iloc[train_size:train_size + val_size].copy()
    test = df.iloc[train_size + val_size:].copy()
    
    # Verify date ranges
    print(f"Split sizes: train={len(train)}, val={len(val)}, test={len(test)}")
    print(f"Date range - train: {train[date_col].min()} to {train[date_col].max()}")
    print(f"Date range - val:   {val[date_col].min()} to {val[date_col].max()}")
    print(f"Date range - test:  {test[date_col].min()} to {test[date_col].max()}")
    
    return train, val, test


def train_val_test_splits(df: pd.DataFrame,
                         date_col: str = "created_at",
                         repo_col: str = "repo",
                         seed: int = 42) -> dict:
    """Perform time-based splits per repository.
    
    Returns dict with keys: 'train', 'val', 'test', each containing
    a DataFrame with all splits combined across repos.
    """
    dfs = {}
    
    for repo in df[repo_col].unique() if repo_col in df.columns else ["all"]:
        repo_df = df[df[repo_col] == repo] if repo_col in df.columns else df
        
        if len(repo_df) == 0:
            continue
        
        train, val, test = time_based_split(
            repo_df, date_col=date_col, seed=seed
        )
        
        # Add repo column if not present
        if repo_col in df.columns:
            train[repo_col] = repo
            val[repo_col] = repo
            test[repo_col] = repo
        
        dfs["train"] = train if "train" not in dfs else pd.concat([dfs["train"], train])
        dfs["val"] = val if "val" not in dfs else pd.concat([dfs["val"], val])
        dfs["test"] = test if "test" not in dfs else pd.concat([dfs["test"], test])
    
    # If no repo_col, just return the single split
    if repo_col not in df.columns and len(dfs) == 0:
        train, val, test = time_based_split(df, date_col=date_col, seed=seed)
        dfs = {"train": train, "val": val, "test": test}
    
    # Reset indices
    for key in dfs:
        dfs[key] = dfs[key].reset_index(drop=True)
    
    return dfs


def save_splits(train: pd.DataFrame, val: pd.DataFrame, test: pd.DataFrame,
                data_dir: str = "data/splits") -> None:
    """Save split DataFrames as parquet files."""
    import os
    os.makedirs(data_dir, exist_ok=True)
    
    train.to_parquet(os.path.join(data_dir, "train.parquet"), index=False)
    val.to_parquet(os.path.join(data_dir, "val.parquet"), index=False)
    test.to_parquet(os.path.join(data_dir, "test.parquet"), index=False)
    
    print(f"Splits saved to {data_dir}/")
    print(f"  train.parquet: {len(train)} issues")
    print(f"  val.parquet:   {len(val)} issues")
    print(f"  test.parquet:  {len(test)} issues")


if __name__ == "__main__":
    import pandas as pd
    
    # Simple test with synthetic data
    print("Testing time-based splits...")
    data = {
        "created_at": [
            "2020-01-01", "2020-02-01", "2020-03-01", "2020-04-01", 
            "2020-05-01", "2020-06-01", "2020-07-01", "2020-08-01",
            "2020-09-01", "2020-10-01", "2020-11-01", "2020-12-01"
        ] * 5,
        "repo": ["rust"] * 6 + ["k8s"] * 6,
        "text": [f"issue {i}" for i in range(30)],
        "category": ["Bug"] * 30,
    }
    df = pd.DataFrame(data)
    
    splits = train_val_test_splits(df, repo_col="repo")
    
    print(f"\nTrain: {len(splits['train'])} issues")
    print(f"Val: {len(splits['val'])} issues")
    print(f"Test: {len(splits['test'])} issues")
    
    # Save splits
    save_splits(splits["train"], splits["val"], splits["test"])