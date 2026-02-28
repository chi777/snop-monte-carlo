from dataclasses import dataclass, field
import numpy as np

MONTHS = list(range(1, 13))
PRODUCTS = ["2-Seater (RWD)", "4-Seater (RWD)", "4-Seater (AWD)"]
COMPONENTS = ["Wheels", "Steering", "Seats", "Motors"]

# 3 products × 4 components
BOM_MATRIX = np.array([
    [4, 1, 2, 1],  # 2-Seater (RWD)
    [4, 1, 4, 1],  # 4-Seater (RWD)
    [4, 1, 4, 2],  # 4-Seater (AWD)
], dtype=np.float64)


@dataclass
class SalesLead:
    name: str
    probability: float  # 0.0 – 1.0
    demand_by_model: dict[str, list[int]]  # product name → 12 monthly values
    time_uncertainty: int = 0  # max delay in months (0 = exact)


@dataclass
class SimulationResult:
    product_demand: np.ndarray   # (n_iter, 12, 3)
    component_demand: np.ndarray  # (n_iter, 12, 4)
    n_iterations: int
