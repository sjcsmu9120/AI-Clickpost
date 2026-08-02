"""
Module 2 — Brand Dataset
Loads 25 D2C ICP brands from brands.csv (preferred) with Python fallback list.
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import List, Optional

from app.models.schemas import Account

BRANDS_CSV = Path(__file__).resolve().parent / "brands.csv"


def load_brands_from_csv(path: Optional[Path] = None) -> List[Account]:
    """Load brand list from CSV (Module 2 input dataset)."""
    csv_path = path or BRANDS_CSV
    if not csv_path.exists():
        return []

    accounts: List[Account] = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            icp_raw = str(row.get("icp_fit", "true")).strip().lower()
            accounts.append(
                Account(
                    id=row["id"].strip(),
                    brand_name=row["brand_name"].strip(),
                    domain=row["domain"].strip(),
                    vertical=row["vertical"].strip(),
                    estimated_gmv=row["estimated_gmv"].strip(),
                    icp_fit=icp_raw in ("true", "1", "yes"),
                    location=row.get("location", "").strip(),
                    notes=row.get("notes", "").strip(),
                )
            )
    return accounts


# Fallback hardcoded list (same 25 brands) if CSV missing
_FALLBACK_ACCOUNTS: List[Account] = [
    Account(id="acc_1", brand_name="Chubbies", domain="chubbiesshorts.com", vertical="Apparel & Lifestyle", estimated_gmv="$45M - $70M", icp_fit=True, location="Austin, TX", notes="High order volume during summer peak; active returns friction reported on social channels."),
    Account(id="acc_2", brand_name="Rothy's", domain="rothys.com", vertical="Sustainable Footwear & Fashion", estimated_gmv="$80M - $100M", icp_fit=True, location="San Francisco, CA", notes="Currently evaluating Loop Returns migration; recent CX Leadership job posting detected."),
    Account(id="acc_3", brand_name="Brooklinen", domain="brooklinen.com", vertical="Home Goods & Bedding", estimated_gmv="$60M - $85M", icp_fit=True, location="Brooklyn, NY", notes="Hiring VP of Logistics Ops & Returns; expanding physical store footprint across US."),
    Account(id="acc_4", brand_name="Solo Stove", domain="solostove.com", vertical="Outdoor Equipment & Home", estimated_gmv="$70M - $95M", icp_fit=True, location="Coppell, TX", notes="High seasonal exchanges/warranty claims; complaint spikes on Reddit regarding return processing delays."),
    Account(id="acc_5", brand_name="Vuori", domain="vuoriclothing.com", vertical="Performance Apparel", estimated_gmv="$90M - $100M+", icp_fit=True, location="Encinitas, CA", notes="Rapid national retail expansion straining post-purchase returns & omni-channel exchange logistics."),
    Account(id="acc_6", brand_name="Outdoor Voices", domain="outdoorvoices.com", vertical="Activewear", estimated_gmv="$25M - $40M", icp_fit=True, location="Austin, TX", notes="Restructuring CX operations; recently hired new VP of Customer Experience & Operations."),
    Account(id="acc_7", brand_name="Blueland", domain="blueland.com", vertical="Eco-friendly Cleaning & Home", estimated_gmv="$15M - $30M", icp_fit=True, location="New York, NY", notes="Sub-optimal subscription returns/refill exchanges; hiring Logistics Lead."),
    Account(id="acc_8", brand_name="True Classic", domain="trueclassictees.com", vertical="Men's Apparel", estimated_gmv="$75M - $95M", icp_fit=True, location="Los Angeles, CA", notes="High exchange frequency due to sizing; currently on legacy AfterShip setup looking for automation."),
    Account(id="acc_9", brand_name="Feastables", domain="feastables.com", vertical="Snacks & Food D2C", estimated_gmv="$40M - $65M", icp_fit=True, location="Greenville, NC", notes="Massive viral growth; shipping melt/damage replacement requests causing CX friction."),
    Account(id="acc_10", brand_name="Kosas", domain="kosas.com", vertical="Clean Beauty & Cosmetics", estimated_gmv="$35M - $55M", icp_fit=True, location="Los Angeles, CA", notes="Strict hygiene return rules driving high ticket volume; looking for CX automation."),
    Account(id="acc_11", brand_name="Olipop", domain="drinkolipop.com", vertical="Beverages D2C", estimated_gmv="$50M - $80M", icp_fit=True, location="Oakland, CA", notes="Expanding direct subscriber program; hiring Logistics Operations Lead."),
    Account(id="acc_12", brand_name="Magic Spoon", domain="magicspoon.com", vertical="Breakfast & Cereal D2C", estimated_gmv="$30M - $50M", icp_fit=True, location="New York, NY", notes="Flavor swap requests and package damage claims straining customer support team."),
    Account(id="acc_13", brand_name="Liquid Death", domain="liquiddeath.com", vertical="Beverages & Apparel", estimated_gmv="$80M - $100M", icp_fit=True, location="Santa Monica, CA", notes="Hyper-growth brand expanding merch & beverage subscriptions; replacing legacy post-purchase stack."),
    Account(id="acc_14", brand_name="Poppi", domain="drinkpoppi.com", vertical="Functional Soda D2C", estimated_gmv="$60M - $90M", icp_fit=True, location="Austin, TX", notes="Scaling D2C order volume rapidly; review mentions delayed refund processing."),
    Account(id="acc_15", brand_name="Graza", domain="graza.co", vertical="Specialty Olive Oil D2C", estimated_gmv="$15M - $35M", icp_fit=True, location="Brooklyn, NY", notes="Spurt in holiday gifting & subscription volume; actively looking for CX & Fulfillment lead."),
    Account(id="acc_16", brand_name="Ridge Wallet", domain="ridge.com", vertical="EDC Accessories & Gear", estimated_gmv="$70M - $95M", icp_fit=True, location="Santa Monica, CA", notes="High volume warranty returns and replacement parts; dissatisfied with Redo return costs."),
    Account(id="acc_17", brand_name="Manscaped", domain="manscaped.com", vertical="Grooming & Personal Care", estimated_gmv="$85M - $100M", icp_fit=True, location="San Diego, CA", notes="Global expansion causing international return portal fragmentation; hiring CX Ops Lead."),
    Account(id="acc_18", brand_name="Native Deodorant", domain="nativedeo.com", vertical="Personal Care (P&G D2C)", estimated_gmv="$50M - $80M", icp_fit=True, location="San Francisco, CA", notes="High subscription churn driven by difficult swap/return experience."),
    Account(id="acc_19", brand_name="Beardbrand", domain="beardbrand.com", vertical="Men's Grooming", estimated_gmv="$8M - $18M", icp_fit=True, location="Austin, TX", notes="Re-platforming store and vendor ecosystem; CTO evaluating automated return workflows."),
    Account(id="acc_20", brand_name="Caraway", domain="carawayhome.com", vertical="Cookware & Kitchen", estimated_gmv="$40M - $65M", icp_fit=True, location="New York, NY", notes="Heavy cookware return shipping costs creating profit drag; hiring Head of Supply Chain & Returns."),
    Account(id="acc_21", brand_name="Our Place", domain="fromourplace.com", vertical="Cookware & Kitchenware", estimated_gmv="$50M - $75M", icp_fit=True, location="Los Angeles, CA", notes="High return rates during peak Q4 sales; Reddit posts highlighting slow customer service refund turnaround."),
    Account(id="acc_22", brand_name="Jones Road Beauty", domain="jonesroadbeauty.com", vertical="Cosmetics & Skincare", estimated_gmv="$30M - $50M", icp_fit=True, location="Montclair, NJ", notes="Bobbi Brown's brand scaling fast; hiring Customer Experience Manager to optimize return policy."),
    Account(id="acc_23", brand_name="Tushy", domain="hellotushy.com", vertical="Bathroom & Bidet D2C", estimated_gmv="$20M - $40M", icp_fit=True, location="Brooklyn, NY", notes="Fitment/compatibility returns require clear pre-return customer triage."),
    Account(id="acc_24", brand_name="Momofuku Goods", domain="shop.momofuku.com", vertical="Pantry & Chili Crunch D2C", estimated_gmv="$12M - $25M", icp_fit=True, location="New York, NY", notes="Expanding wholesale & D2C synergy; new Head of E-Commerce appointed."),
    Account(id="acc_25", brand_name="Parade Underwear", domain="yourparade.com", vertical="Intimates & Apparel", estimated_gmv="$25M - $45M", icp_fit=True, location="New York, NY", notes="Brand relaunch & restructuring; complaint signals regarding store credit vs refund speed."),
]

# Preferred source: brands.csv
_loaded = load_brands_from_csv()
SAMPLE_ACCOUNTS: List[Account] = _loaded if _loaded else _FALLBACK_ACCOUNTS
