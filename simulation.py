import numpy as np
from models import SalesLead, SimulationResult, BOM_MATRIX, PRODUCTS

N_MONTHS = 12
N_PRODUCTS = 3


def run_simulation(leads: list[SalesLead], n_iterations: int = 10_000) -> SimulationResult:
    n_leads = len(leads)
    if n_leads == 0:
        return SimulationResult(
            product_demand=np.zeros((n_iterations, N_MONTHS, N_PRODUCTS)),
            component_demand=np.zeros((n_iterations, N_MONTHS, 4)),
            n_iterations=n_iterations,
        )

    rng = np.random.default_rng()

    # Build lead demand tensor: (n_leads, 12, 3)
    lead_demand = np.zeros((n_leads, N_MONTHS, N_PRODUCTS))
    for i, lead in enumerate(leads):
        for p, product in enumerate(PRODUCTS):
            vals = lead.demand_by_model.get(product, [0] * 12)
            lead_demand[i, :, p] = vals[:12]

    # Sample occurrence: (n_iter, n_leads)
    probs = np.array([lead.probability for lead in leads])
    happens = rng.random((n_iterations, n_leads)) < probs  # bool

    # Sample delays: (n_iter, n_leads)
    max_delays = np.array([lead.time_uncertainty for lead in leads])
    delays = np.zeros((n_iterations, n_leads), dtype=np.int32)
    for i, md in enumerate(max_delays):
        if md > 0:
            delays[:, i] = rng.integers(0, md + 1, size=n_iterations)

    # Pre-compute shifted demand for each lead and each possible delay
    # For each lead l, build shifted versions: shape (max_delay+1, 12, 3)
    max_possible_delay = int(max_delays.max())
    # Pad lead_demand with zeros on the right for shifting
    # shifted_demands[l][d] = lead_demand[l] shifted right by d months
    shifted_demands = []
    for l in range(n_leads):
        md = int(max_delays[l])
        versions = np.zeros((md + 1, N_MONTHS, N_PRODUCTS))
        for d in range(md + 1):
            if d == 0:
                versions[d] = lead_demand[l]
            else:
                versions[d, d:, :] = lead_demand[l, :N_MONTHS - d, :]
        shifted_demands.append(versions)

    # For each iteration, pick the right shifted version per lead and sum
    # product_demand: (n_iter, 12, 3)
    product_demand = np.zeros((n_iterations, N_MONTHS, N_PRODUCTS))

    for l in range(n_leads):
        # shifted_demands[l] shape: (md+1, 12, 3)
        # delays[:, l] shape: (n_iter,) with values in [0, md]
        # Index into pre-computed shifted versions
        lead_shifted = shifted_demands[l][delays[:, l]]  # (n_iter, 12, 3)
        # Mask by occurrence
        mask = happens[:, l].reshape(-1, 1, 1)  # (n_iter, 1, 1)
        product_demand += lead_shifted * mask

    # BOM explosion: (n_iter, 12, 3) @ (3, 4) -> (n_iter, 12, 4)
    component_demand = np.einsum('imp,pc->imc', product_demand, BOM_MATRIX)

    return SimulationResult(
        product_demand=product_demand,
        component_demand=component_demand,
        n_iterations=n_iterations,
    )
