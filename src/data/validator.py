"""
TerraSpectra Data Validator Module
Author: Meet (Project Lead & Data Pipeline Lead)
Description: Data validation pipeline to verify spectral data integrity,
range conformity, missing value absence, and array dimensions.
"""

import numpy as np
from typing import Dict, Any, List

class DataValidator:
    """Validates hyperspectral matrices and individual spectral signatures."""
    
    EXPECTED_BANDS = 180
    MIN_REFLECTANCE = 0.0
    MAX_REFLECTANCE = 1.0
    
    @classmethod
    def validate_spectrum(cls, spectrum: np.ndarray) -> Dict[str, Any]:
        """Validates a single 1D spectral signature."""
        arr = np.asarray(spectrum).flatten()
        issues = []
        
        if len(arr) != cls.EXPECTED_BANDS:
            issues.append(f"Dimension mismatch: expected {cls.EXPECTED_BANDS} bands, got {len(arr)}")
            
        if np.isnan(arr).any():
            issues.append(f"NaN values detected: {np.isnan(arr).sum()} occurrences")
            
        if np.isinf(arr).any():
            issues.append(f"Infinite values detected: {np.isinf(arr).sum()} occurrences")
            
        if (arr < cls.MIN_REFLECTANCE).any():
            issues.append(f"Reflectance below physical minimum 0.0: min is {arr.min():.4f}")
            
        if (arr > cls.MAX_REFLECTANCE).any():
            issues.append(f"Reflectance above physical maximum 1.0: max is {arr.max():.4f}")
            
        return {
            "valid": len(issues) == 0,
            "bands_count": len(arr),
            "min_val": float(arr.min()) if len(arr) > 0 else None,
            "max_val": float(arr.max()) if len(arr) > 0 else None,
            "mean_val": float(arr.mean()) if len(arr) > 0 else None,
            "issues": issues
        }

    @classmethod
    def validate_matrix(cls, X: np.ndarray, y: np.ndarray = None) -> Dict[str, Any]:
        """Validates a 2D matrix of shape (N_samples, 180)."""
        issues = []
        if X.ndim != 2:
            issues.append(f"Expected 2D matrix, got shape {X.shape}")
        elif X.shape[1] != cls.EXPECTED_BANDS:
            issues.append(f"Expected {cls.EXPECTED_BANDS} spectral bands, got {X.shape[1]}")
            
        if np.isnan(X).any():
            issues.append(f"Total NaN entries: {np.isnan(X).sum()}")
            
        if np.isinf(X).any():
            issues.append(f"Total Inf entries: {np.isinf(X).sum()}")
            
        if y is not None:
            if len(y) != len(X):
                issues.append(f"Label length {len(y)} does not match sample count {len(X)}")
            unique_labels = np.unique(y)
            invalid_labels = [l for l in unique_labels if l not in [0, 1, 2, 3, 4]]
            if invalid_labels:
                issues.append(f"Invalid class labels detected: {invalid_labels}")
                
        return {
            "valid": len(issues) == 0,
            "samples_count": X.shape[0] if X.ndim >= 1 else 0,
            "bands_count": X.shape[1] if X.ndim == 2 else None,
            "min_reflectance": float(X.min()) if X.size > 0 else None,
            "max_reflectance": float(X.max()) if X.size > 0 else None,
            "issues": issues
        }
