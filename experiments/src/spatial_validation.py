"""Spatial block CV with optional conservative square-block exclusion buffer.
Coordinates must use a projected CRS with metre units. Buffer is block-based,
not an exact Euclidean distance buffer and does not guarantee independence.
"""
from __future__ import annotations
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

def spatial_group_ids(x, y, block_size: float):
    x=np.asarray(x,dtype=float); y=np.asarray(y,dtype=float)
    if x.ndim!=1 or y.ndim!=1 or x.shape!=y.shape or x.size==0:
        raise ValueError("x and y must be non-empty 1D arrays of equal length.")
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Coordinates must be finite.")
    if not np.isfinite(block_size) or block_size<=0:
        raise ValueError("block_size must be finite and positive.")
    bx=np.floor(x/block_size).astype('int64'); by=np.floor(y/block_size).astype('int64')
    return np.array([f"{a}_{b}" for a,b in zip(bx,by)],dtype=object)

def spatial_splits(df,x_col="longitude_or_x",y_col="latitude_or_y",target_col="flood_event",
                   n_splits=5,block_size=5000.0,random_state=42,buffer_distance=0.0):
    if n_splits<2: raise ValueError("n_splits must be at least 2.")
    if not np.isfinite(buffer_distance) or buffer_distance<0:
        raise ValueError("buffer_distance must be finite and non-negative.")
    missing=sorted({x_col,y_col,target_col}-set(df.columns))
    if missing: raise ValueError(f"Missing spatial-validation columns: {missing}")
    x=df[x_col].to_numpy(dtype=float); y=df[y_col].to_numpy(dtype=float); labels=df[target_col].to_numpy()
    if not np.isfinite(x).all() or not np.isfinite(y).all(): raise ValueError("Coordinates must be finite.")
    if np.unique(labels).size!=2: raise ValueError("Exactly two target classes are required.")
    groups=spatial_group_ids(x,y,block_size)
    bx=np.floor(x/block_size).astype('int64'); by=np.floor(y/block_size).astype('int64')
    cells=int(np.ceil(buffer_distance/block_size))
    splitter=StratifiedGroupKFold(n_splits=n_splits,shuffle=True,random_state=random_state)
    for fold,(train_idx,test_idx) in enumerate(splitter.split(df,labels,groups),start=1):
        test_blocks=set(zip(bx[test_idx],by[test_idx]))
        if cells:
            keep=np.array([not any(abs(int(bx[i])-tx)<=cells and abs(int(by[i])-ty)<=cells
                                   for tx,ty in test_blocks) for i in train_idx])
            train_idx=train_idx[keep]
        if train_idx.size==0 or test_idx.size==0: raise ValueError(f"Fold {fold} empty after buffering.")
        if np.unique(labels[train_idx]).size<2 or np.unique(labels[test_idx]).size<2:
            raise ValueError(f"Fold {fold} contains one class after buffering; revise block size, buffer, or folds.")
        if set(groups[train_idx]) & set(groups[test_idx]): raise RuntimeError("Spatial group overlap detected.")
        yield fold,train_idx,test_idx
