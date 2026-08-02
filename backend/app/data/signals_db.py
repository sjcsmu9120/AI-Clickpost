from typing import Dict, List
from app.models.schemas import SignalItem

SIGNALS_DATABASE: Dict[str, List[SignalItem]] = {
    "acc_1": [  # Chubbies
        SignalItem(
            id="sig_101",
            category="Hiring",
            title="Hiring: Senior Manager, Returns & Customer Logistics",
            description="Active LinkedIn job posting seeking a Senior Manager to overhaul post-purchase shipping, exchanges, and RMA processing to reduce support ticket volume.",
            source_name="LinkedIn Jobs",
            source_url="https://linkedin.com/jobs/view/chubbies-returns-manager",
            confidence_score=0.92,
            detected_at="2026-07-28",
            weight=0.25
        ),
        SignalItem(
            id="sig_102",
            category="Complaint",
            title="Trustpilot Review Spikes: Delayed Refunds & Exchange Friction",
            description="14 recent 2-star reviews on Trustpilot mentioning 'waiting 12+ days for refund after return scan' and 'confusing exchange portal'.",
            source_name="Trustpilot / Reviews",
            source_url="https://trustpilot.com/review/chubbiesshorts.com",
            confidence_score=0.88,
            detected_at="2026-07-30",
            weight=0.25
        ),
        SignalItem(
            id="sig_103",
            category="Tech-Stack",
            title="Legacy Tech Stack: Standard Shopify Returns (Manual RMA)",
            description="BuiltWith/Wappalyzer detection shows Chubbies is using basic native Shopify returns without automated exchange loops or post-purchase tracking.",
            source_name="BuiltWith Tech Audit",
            source_url="https://builtwith.com/chubbiesshorts.com",
            confidence_score=0.95,
            detected_at="2026-07-25",
            weight=0.20
        ),
        SignalItem(
            id="sig_104",
            category="Growth",
            title="Q2 Retail Store Launch & Order Volume Surge",
            description="Press release announcing 4 new flagship brick-and-mortar retail locations requiring omni-channel buy-online-return-in-store (BORIS) workflows.",
            source_name="RetailDive Press",
            source_url="https://retaildive.com/news/chubbies-expands-retail",
            confidence_score=0.85,
            detected_at="2026-07-15",
            weight=0.15
        )
    ],
    "acc_2": [  # Rothy's
        SignalItem(
            id="sig_201",
            category="Trigger Event",
            title="New Leadership Hire: VP of Customer Experience & Supply Chain",
            description="Former Allbirds VP of CX joined Rothy's to streamline order fulfillment, post-purchase operations, and vendor stack contracts.",
            source_name="LinkedIn Executive Update",
            source_url="https://linkedin.com/in/rothys-new-cx-vp",
            confidence_score=0.95,
            detected_at="2026-07-20",
            weight=0.25
        ),
        SignalItem(
            id="sig_202",
            category="Tech-Stack",
            title="Evaluating Loop Returns Migration / Dissatisfaction",
            description="G2 community discussion & forum posts indicate dissatisfaction with Loop Returns fee increases and desire for ClickPost carrier integrations.",
            source_name="G2 Buyer Discussions",
            source_url="https://g2.com/products/loop-returns/reviews",
            confidence_score=0.89,
            detected_at="2026-07-22",
            weight=0.25
        ),
        SignalItem(
            id="sig_203",
            category="Hiring",
            title="Hiring: Lead CX Platform Operations Manager",
            description="Job opening explicitly requiring experience with post-purchase software, shipping status APIs, and return portal customization.",
            source_name="Lever Careers",
            source_url="https://jobs.lever.co/rothys/cx-lead",
            confidence_score=0.90,
            detected_at="2026-07-27",
            weight=0.20
        )
    ],
    "acc_3": [  # Brooklinen
        SignalItem(
            id="sig_301",
            category="Hiring",
            title="Hiring: Director of Logistics & Returns Experience",
            description="Brooklinen is recruiting a Director-level executive to overhaul their return processing centers and reduce return cycle times from 10 days to 48 hours.",
            source_name="Greenhouse Job Board",
            source_url="https://boards.greenhouse.io/brooklinen/jobs/returns-director",
            confidence_score=0.94,
            detected_at="2026-07-29",
            weight=0.25
        ),
        SignalItem(
            id="sig_302",
            category="Complaint",
            title="Reddit Community Posts: Heavy Sheet/Bedding Return Shipping Fees",
            description="r/Bedding thread with 120+ upvotes complaining about $15 return shipping deductions and lack of instant store credit options.",
            source_name="Reddit (r/Bedding)",
            source_url="https://reddit.com/r/bedding/comments/brooklinen_return_issues",
            confidence_score=0.86,
            detected_at="2026-07-18",
            weight=0.25
        ),
        SignalItem(
            id="sig_303",
            category="Growth",
            title="Annual GMV Inflection ($75M+) & Bedding Bundles Expansion",
            description="Fast Company feature citing 35% YoY growth in bulky item shipments causing fulfillment warehouse return bottlenecks.",
            source_name="Fast Company Tech",
            source_url="https://fastcompany.com/brooklinen-growth-2026",
            confidence_score=0.88,
            detected_at="2026-07-10",
            weight=0.15
        )
    ],
    "acc_4": [  # Solo Stove
        SignalItem(
            id="sig_401",
            category="Complaint",
            title="BBB & Social Spikes: Freight/Heavy Return Claim Delays",
            description="Customers expressing frustration on Twitter/X about high return shipping fees for fire pits and delayed exchange replacements.",
            source_name="X (Twitter) Sentiment",
            source_url="https://x.com/search?q=solostove+return",
            confidence_score=0.91,
            detected_at="2026-07-26",
            weight=0.25
        ),
        SignalItem(
            id="sig_402",
            category="Tech-Stack",
            title="Competitor Tech-Stack: Legacy AfterShip Setup",
            description="AfterShip tracking widget present on store; user experience lacks self-service return label generation for oversized goods.",
            source_name="Store Tech Inspector",
            source_url="https://solostove.com/returns",
            confidence_score=0.90,
            detected_at="2026-07-24",
            weight=0.20
        ),
        SignalItem(
            id="sig_403",
            category="Trigger Event",
            title="New CTO Appointment",
            description="Solo Brands announced a new Chief Technology Officer tasked with modernizing digital D2C infrastructure and post-purchase tech stack.",
            source_name="PR Newswire",
            source_url="https://prnewswire.com/news-releases/solo-brands-cto",
            confidence_score=0.93,
            detected_at="2026-07-12",
            weight=0.20
        )
    ],
    "acc_5": [  # Vuori
        SignalItem(
            id="sig_501",
            category="Growth",
            title="Rapid International Expansion (UK, EU, Australia)",
            description="Vuori launched localized D2C websites in 6 new international markets, driving an urgent need for global return logistics & carrier integration.",
            source_name="Vogue Business",
            source_url="https://voguebusiness.com/vuori-international-expansion",
            confidence_score=0.95,
            detected_at="2026-07-21",
            weight=0.25
        ),
        SignalItem(
            id="sig_502",
            category="Hiring",
            title="Hiring: Global Head of Post-Purchase Experience",
            description="Job posting to manage multi-carrier returns, automated exchange solutions, and customer retention workflows.",
            source_name="LinkedIn Jobs",
            source_url="https://linkedin.com/jobs/view/vuori-post-purchase-head",
            confidence_score=0.93,
            detected_at="2026-07-31",
            weight=0.25
        ),
        SignalItem(
            id="sig_503",
            category="Tech-Stack",
            title="Using Redo (Experiencing high return fraud & fee friction)",
            description="Internal vendor feedback highlights interest in switching to an enterprise solution with AI fraud prevention like ClickPost.",
            source_name="D2C Tech Insights",
            source_url="https://d2cinsights.com/vuori-tech-audit",
            confidence_score=0.87,
            detected_at="2026-07-19",
            weight=0.20
        )
    ],
    "acc_8": [  # True Classic
        SignalItem(
            id="sig_801",
            category="Hiring",
            title="Hiring: Logistics Systems Analyst - Returns & Exchanges",
            description="True Classic is hiring a dedicated analyst to optimize return rate costs and fitment exchanges.",
            source_name="Indeed Job Posting",
            source_url="https://indeed.com/viewjob?jk=trueclassic-returns",
            confidence_score=0.91,
            detected_at="2026-07-29",
            weight=0.25
        ),
        SignalItem(
            id="sig_802",
            category="Complaint",
            title="High Fitment Return Volume & Instant Exchange Demands",
            description="Customer reviews highlight sizing returns for t-shirt 3-packs; demand for instant exchange credit before return item arrival.",
            source_name="Trustpilot",
            source_url="https://trustpilot.com/review/trueclassictees.com",
            confidence_score=0.89,
            detected_at="2026-07-27",
            weight=0.25
        )
    ],
    "acc_16": [  # Ridge Wallet
        SignalItem(
            id="sig_1601",
            category="Complaint",
            title="Warranty Return Friction & Spare Part Returns",
            description="Reddit r/EDC thread noting slow replacement processing for damaged screws/elastic bands under lifetime warranty.",
            source_name="Reddit (r/EDC)",
            source_url="https://reddit.com/r/edc/comments/ridge_warranty_claim",
            confidence_score=0.88,
            detected_at="2026-07-25",
            weight=0.25
        ),
        SignalItem(
            id="sig_1602",
            category="Tech-Stack",
            title="Evaluation of Alternative Return Portals",
            description="Tech audit shows Ridge Wallet is testing multi-carrier return API integrations to lower return label overhead.",
            source_name="BuiltWith Tech Radar",
            source_url="https://builtwith.com/ridge.com",
            confidence_score=0.87,
            detected_at="2026-07-28",
            weight=0.20
        )
    ]
}

# Generic signal generator for brands without pre-populated manual overrides
def generate_default_signals(account_id: str, brand_name: str, vertical: str) -> List[SignalItem]:
    return [
        SignalItem(
            id=f"sig_{account_id}_1",
            category="Hiring",
            title=f"Hiring: Customer Experience & Logistics Operations Lead at {brand_name}",
            description=f"{brand_name} posted an active job listing seeking a CX Lead to streamline post-purchase tracking, exchange workflows, and return label creation.",
            source_name="LinkedIn Jobs / Careers Page",
            source_url=f"https://linkedin.com/jobs/search?keywords={brand_name.lower().replace(' ', '')}+returns",
            confidence_score=0.88,
            detected_at="2026-07-28",
            weight=0.25
        ),
        SignalItem(
            id=f"sig_{account_id}_2",
            category="Complaint",
            title=f"Customer Feedback: Exchange & Refund Turnaround Time",
            description=f"Public review signals on Trustpilot & Google Reviews highlight customer complaints regarding 7-10 day delays in processing return refunds for {vertical} items.",
            source_name="Trustpilot / Customer Reviews",
            source_url=f"https://trustpilot.com/review/{brand_name.lower().replace(' ', '')}.com",
            confidence_score=0.82,
            detected_at="2026-07-26",
            weight=0.25
        ),
        SignalItem(
            id=f"sig_{account_id}_3",
            category="Tech-Stack",
            title=f"Legacy Post-Purchase Stack: Basic Competitor Tooling",
            description=f"Website metadata indicates {brand_name} is using standard non-automated return forms, leading to high support ticket volume for Where Is My Order (WISMO) queries.",
            source_name="BuiltWith / Web Inspector",
            source_url=f"https://builtwith.com/{brand_name.lower().replace(' ', '')}.com",
            confidence_score=0.85,
            detected_at="2026-07-20",
            weight=0.20
        ),
        SignalItem(
            id=f"sig_{account_id}_4",
            category="Growth",
            title=f"Annual Growth & Order Volume Inflection at {brand_name}",
            description=f"{brand_name} reported order volume surge causing operational strain on warehouse return management and exchange processing.",
            source_name="D2C Press & Commerce Reports",
            source_url=f"https://techcrunch.com/search/{brand_name.lower().replace(' ', '')}",
            confidence_score=0.80,
            detected_at="2026-07-14",
            weight=0.15
        )
    ]
