"""
TerraSpectra Hyperspectral Spectral Reader & Optical Indices Module
Author: Prince (Hyperspectral Processing Specialist)
Description: High-level reader and vegetation index extractor for individual
canopy spectra and pixel-level hyperspectral cubes.
"""

import io
import scipy.io as sio
import numpy as np
from typing import Dict, Any, Union, BinaryIO

class SpectralReader:
    """Reads hyperspectral reflectance data and calculates fundamental optical indices."""
    
    WAVELENGTHS = np.linspace(400.0, 1000.0, 180) # 180 continuous bands
    
    @classmethod
    def get_band_index(cls, target_wavelength_nm: float) -> int:
        """Finds closest band index for a requested target wavelength in nm."""
        idx = int(np.argmin(np.abs(cls.WAVELENGTHS - target_wavelength_nm)))
        return idx

    @classmethod
    def load_from_mat(cls, file_source: Union[str, BinaryIO]) -> np.ndarray:
        """
        Loads spectral data from file path or file-like binary stream (e.g. Streamlit uploader).
        Returns 1D array of shape (180,) or 2D array of shape (500, 180).
        """
        if isinstance(file_source, (str, io.BytesIO, BinaryIO)):
            mat = sio.loadmat(file_source)
        else:
            raise TypeError(f"Unsupported file source type: {type(file_source)}")
            
        if "Average_spe" in mat:
            return mat["Average_spe"].flatten().astype(np.float64)
        elif "pretrain_pixel_ran_500" in mat:
            return mat["pretrain_pixel_ran_500"].astype(np.float64)
        else:
            # Fallback: scan for any float array of length 180 or shape (N, 180)
            for k, v in mat.items():
                if not k.startswith("__") and isinstance(v, np.ndarray):
                    if v.shape == (180, 1) or v.shape == (180,):
                        return v.flatten().astype(np.float64)
                    elif v.ndim == 2 and v.shape[1] == 180:
                        return v.astype(np.float64)
            raise KeyError("No valid spectral key ('Average_spe' or 'pretrain_pixel_ran_500') found in .mat")

    @classmethod
    def calculate_vegetation_indices(cls, spectrum: np.ndarray) -> Dict[str, float]:
        """
        Calculates diagnostic optical indices sensitive to plant disease & wilting:
        - NDVI: Normalized Difference Vegetation Index
        - NDRE: Normalized Difference Red Edge Index
        - PRI: Photochemical Reflectance Index
        - CI_green: Chlorophyll Index (Green)
        - CI_rededge: Chlorophyll Index (Red Edge)
        - WBI: Water Band Index (~970 nm vs 900 nm)
        """
        spe = np.asarray(spectrum).flatten()
        if len(spe) != 180:
            raise ValueError(f"Expected 180 bands, got {len(spe)}")
            
        r531 = spe[cls.get_band_index(531.0)]
        r550 = spe[cls.get_band_index(550.0)]
        r570 = spe[cls.get_band_index(570.0)]
        r670 = spe[cls.get_band_index(670.0)]
        r705 = spe[cls.get_band_index(705.0)]
        r720 = spe[cls.get_band_index(720.0)]
        r750 = spe[cls.get_band_index(750.0)]
        r790 = spe[cls.get_band_index(790.0)]
        r800 = spe[cls.get_band_index(800.0)]
        r900 = spe[cls.get_band_index(900.0)]
        r970 = spe[cls.get_band_index(970.0)]
        
        # NDVI
        ndvi = (r800 - r670) / (r800 + r670 + 1e-8)
        # NDRE (Red edge sensitivity)
        ndre = (r790 - r720) / (r790 + r720 + 1e-8)
        # PRI (Photosynthetic efficiency)
        pri = (r531 - r570) / (r531 + r570 + 1e-8)
        # Chlorophyll Index Green
        ci_green = (r750 / (r550 + 1e-8)) - 1.0
        # Chlorophyll Index Red Edge
        ci_re = (r750 / (r705 + 1e-8)) - 1.0
        # Water Band Index (canopy hydration)
        wbi = r900 / (r970 + 1e-8)
        
        return {
            "NDVI": float(ndvi),
            "NDRE": float(ndre),
            "PRI": float(pri),
            "CI_green": float(ci_green),
            "CI_rededge": float(ci_re),
            "WBI": float(wbi)
        }
