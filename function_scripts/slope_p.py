#########################
## Calculate slope, P-value, and pearson cc from a dataset

import numpy as np
from scipy.stats import linregress

def slope_p(data_x,data_y):
    
    mask = np.isfinite(data_x) & np.isfinite(data_y)
    x = data_x[mask]
    y = data_y[mask]
    
    # Guard against too-few points
    if len(y) < 2:
        return {"Slope": np.nan,"Intercept": np.nan,"p_value": np.nan,"cc": np.nan}

    res = linregress(x, y)

    return {
        "Slope": res.slope,
        "Intercept": res.intercept,
        "p_value": res.pvalue,
        "cc": res.rvalue
    }

