from models import SalesLead, PRODUCTS


def get_default_leads() -> list[SalesLead]:
    return [
        SalesLead(
            name="Existing Production — Domestic",
            probability=1.0,
            time_uncertainty=0,
            demand_by_model={
                PRODUCTS[0]: [20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20],
                PRODUCTS[1]: [15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15],
                PRODUCTS[2]: [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10],
            },
        ),
        SalesLead(
            name="Existing Production — Export",
            probability=1.0,
            time_uncertainty=0,
            demand_by_model={
                PRODUCTS[0]: [5, 5, 8, 10, 10, 10, 10, 10, 10, 10, 10, 10],
                PRODUCTS[1]: [0, 0, 5, 5, 8, 10, 10, 10, 10, 10, 10, 10],
                PRODUCTS[2]: [0, 0, 0, 5, 5, 8, 8, 10, 10, 10, 10, 10],
            },
        ),
        SalesLead(
            name="North America Fleet Deal",
            probability=1.0,
            time_uncertainty=1,
            demand_by_model={
                PRODUCTS[0]: [0, 0, 5, 10, 15, 20, 20, 20, 20, 15, 10, 5],
                PRODUCTS[1]: [0, 0, 0, 5, 10, 15, 20, 25, 25, 20, 15, 10],
                PRODUCTS[2]: [0, 0, 0, 0, 5, 10, 10, 15, 15, 10, 10, 5],
            },
        ),
        SalesLead(
            name="European Distributor",
            probability=0.40,
            time_uncertainty=3,
            demand_by_model={
                PRODUCTS[0]: [0, 0, 0, 0, 10, 10, 15, 15, 15, 10, 10, 5],
                PRODUCTS[1]: [0, 0, 0, 5, 5, 10, 10, 10, 10, 5, 5, 0],
                PRODUCTS[2]: [0, 0, 0, 0, 5, 10, 15, 20, 20, 15, 10, 5],
            },
        ),
        SalesLead(
            name="Government Contract",
            probability=0.25,
            time_uncertainty=0,
            demand_by_model={
                PRODUCTS[0]: [0, 0, 0, 0, 0, 0, 50, 50, 50, 50, 0, 0],
                PRODUCTS[1]: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                PRODUCTS[2]: [0, 0, 0, 0, 0, 0, 30, 30, 30, 30, 0, 0],
            },
        ),
        SalesLead(
            name="Rental Company Partnership",
            probability=0.60,
            time_uncertainty=2,
            demand_by_model={
                PRODUCTS[0]: [5, 5, 10, 10, 15, 15, 15, 15, 10, 10, 5, 5],
                PRODUCTS[1]: [10, 10, 15, 20, 25, 25, 25, 25, 20, 15, 10, 10],
                PRODUCTS[2]: [0, 0, 0, 5, 5, 10, 10, 10, 5, 5, 0, 0],
            },
        ),
        SalesLead(
            name="Asia-Pacific Launch",
            probability=0.35,
            time_uncertainty=4,
            demand_by_model={
                PRODUCTS[0]: [0, 0, 0, 0, 0, 5, 10, 15, 20, 25, 25, 20],
                PRODUCTS[1]: [0, 0, 0, 0, 0, 0, 5, 10, 15, 20, 20, 15],
                PRODUCTS[2]: [0, 0, 0, 0, 0, 0, 0, 5, 10, 15, 20, 20],
            },
        ),
    ]
