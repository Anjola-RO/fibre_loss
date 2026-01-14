#!/usr/bin/env python3
"""
Fiber Network Loss Calculator
- Computes total link loss and PASS/FAIL versus a budget.
"""

from dataclasses import dataclass

# Typical attenuation defaults (you can change these)
ATTENUATION_DB_PER_KM = {
    1310: 0.35,
    1490: 0.25,
    1550: 0.20,
    1625: 0.24,
}

@dataclass
class FiberLinkInputs:
    length_km: float
    wavelength_nm: int = 1550
    attenuation_db_per_km: float | None = None
    splice_count: int = 0
    splice_loss_db: float = 0.10
    connector_count: int = 2
    connector_loss_db: float = 0.50
    extra_loss_db: float = 0.00   # margin, splitters, patch panels, aging, etc.
    budget_db: float = 3.00

def calc_total_loss_db(x: FiberLinkInputs) -> float:
    if x.length_km < 0:
        raise ValueError("length_km must be >= 0")
    if x.splice_count < 0 or x.connector_count < 0:
        raise ValueError("splice_count and connector_count must be >= 0")

    alpha = x.attenuation_db_per_km
    if alpha is None:
        if x.wavelength_nm not in ATTENUATION_DB_PER_KM:
            raise ValueError(
                f"Unknown wavelength {x.wavelength_nm} nm. "
                f"Set attenuation_db_per_km explicitly."
            )
        alpha = ATTENUATION_DB_PER_KM[x.wavelength_nm]

    fiber_loss = x.length_km * alpha
    splice_loss = x.splice_count * x.splice_loss_db
    conn_loss = x.connector_count * x.connector_loss_db
    total = fiber_loss + splice_loss + conn_loss + x.extra_loss_db
    return total

def pass_fail(total_loss_db: float, budget_db: float) -> tuple[bool, float]:
    margin_db = budget_db - total_loss_db
    return (total_loss_db <= budget_db), margin_db

def main():
    print("=== Fiber Network Loss Calculator ===")
    length_km = float(input("Fiber length (km): ").strip())
    wavelength_nm = int(input("Wavelength (nm) [1310/1490/1550/1625] (default 1550): ") or "1550")

    # Optional: override attenuation
    att_in = input("Attenuation (dB/km) [enter to use typical default]: ").strip()
    attenuation = float(att_in) if att_in else None

    splice_count = int(input("Number of splices: ") or "0")
    splice_loss_db = float(input("Loss per splice (dB) (default 0.10): ") or "0.10")

    connector_count = int(input("Number of connectors (default 2): ") or "2")
    connector_loss_db = float(input("Loss per connector (dB) (default 0.50): ") or "0.50")

    extra_loss_db = float(input("Extra/margin loss (dB) (default 0.00): ") or "0.00")
    budget_db = float(input("Loss budget (dB) (default 3.00): ") or "3.00")

    x = FiberLinkInputs(
        length_km=length_km,
        wavelength_nm=wavelength_nm,
        attenuation_db_per_km=attenuation,
        splice_count=splice_count,
        splice_loss_db=splice_loss_db,
        connector_count=connector_count,
        connector_loss_db=connector_loss_db,
        extra_loss_db=extra_loss_db,
        budget_db=budget_db,
    )

    total = calc_total_loss_db(x)
    ok, margin = pass_fail(total, x.budget_db)

    # Breakdown
    alpha_used = x.attenuation_db_per_km or ATTENUATION_DB_PER_KM.get(x.wavelength_nm, float("nan"))
    fiber_loss = x.length_km * alpha_used
    splice_loss = x.splice_count * x.splice_loss_db
    conn_loss = x.connector_count * x.connector_loss_db

    print("\n--- Results ---")
    print(f"Wavelength:           {x.wavelength_nm} nm")
    print(f"Attenuation used:     {alpha_used:.3f} dB/km")
    print(f"Fiber loss:           {fiber_loss:.3f} dB")
    print(f"Splice loss:          {splice_loss:.3f} dB")
    print(f"Connector loss:       {conn_loss:.3f} dB")
    print(f"Extra/margin:         {x.extra_loss_db:.3f} dB")
    print(f"TOTAL LINK LOSS:      {total:.3f} dB")
    print(f"BUDGET:               {x.budget_db:.3f} dB")
    print(f"MARGIN (budget-loss): {margin:.3f} dB")
    print(f"STATUS:               {'PASS ✅' if ok else 'FAIL ❌'}")

if __name__ == "__main__":
    main()
