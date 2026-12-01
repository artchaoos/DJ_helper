"""Curated DJ Rental & Gear Database with realistic specs and built-in edge cases."""

DJ_GEAR_CATALOG = [
    # Controllers
    {
        "id": "ctrl-pioneer-xdj-rx3",
        "name": "Pioneer XDJ-RX3",
        "category": "controller",
        "rental_price_eur": 150.0,
        "power_watts": 45,
        "max_guests": 300,
        "outputs": ["XLR", "RCA"],
        "inputs": ["XLR", "RCA"],
        "in_stock": False,  # Edge case: popular item rented out
        "notes": "Professional all-in-one DJ system with 10.1-inch touchscreen",
        "rental_url": "https://www.forceproduction.cz/cs/m-8-dj-technika"
    },
    {
        "id": "ctrl-pioneer-ddj-flx4",
        "name": "Pioneer DDJ-FLX4",
        "category": "controller",
        "rental_price_eur": 45.0,
        "power_watts": 10,
        "max_guests": 100,
        "outputs": ["RCA"],  # Edge case: only RCA outputs
        "inputs": [],
        "in_stock": True,
        "notes": "Entry-level 2-channel controller, RCA outputs only",
        "rental_url": "https://rental4djs.cz/pujcovna-dj-techniky/"
    },
    {
        "id": "ctrl-pioneer-ddj-800",
        "name": "Pioneer DDJ-800",
        "category": "controller",
        "rental_price_eur": 85.0,
        "power_watts": 15,
        "max_guests": 200,
        "outputs": ["XLR", "RCA", "TRS"],
        "inputs": ["RCA"],
        "in_stock": True,
        "notes": "2-channel professional controller with booth outputs",
        "rental_url": "https://www.forceproduction.cz/cs/m-8-dj-technika"
    },
    {
        "id": "ctrl-denon-prime-4",
        "name": "Denon DJ Prime 4",
        "category": "controller",
        "rental_price_eur": 120.0,
        "power_watts": 50,
        "max_guests": 350,
        "outputs": ["XLR", "RCA", "TRS"],
        "inputs": ["XLR", "RCA"],
        "in_stock": True,
        "notes": "4-channel standalone controller with built-in screen",
        "rental_url": "https://www.soh.cz/pronajem/dj-technika"
    },

    # Speakers
    {
        "id": "spk-qsc-k12-2",
        "name": "QSC K12.2",
        "category": "speakers",
        "rental_price_eur": 65.0,
        "power_watts": 2000,
        "max_guests": 150,
        "outputs": [],
        "inputs": ["XLR", "TRS"],  # Edge case: no RCA inputs
        "in_stock": True,
        "notes": "12-inch active PA speaker, 2000W, XLR/TRS inputs only",
        "rental_url": "https://www.bisono.cz/"
    },
    {
        "id": "spk-ev-zlx-15p",
        "name": "Electro-Voice ZLX-15P",
        "category": "speakers",
        "rental_price_eur": 55.0,
        "power_watts": 1000,
        "max_guests": 120,
        "outputs": [],
        "inputs": ["XLR", "TRS"],
        "in_stock": True,
        "notes": "15-inch active speaker, great for mid-size venues",
        "rental_url": "https://stagelights.cz/en/?cat=sound"
    },
    {
        "id": "spk-jbl-eon-one-compact",
        "name": "JBL EON ONE Compact",
        "category": "speakers",
        "rental_price_eur": 40.0,
        "power_watts": 100,
        "max_guests": 50,
        "outputs": [],
        "inputs": ["XLR", "RCA", "TRS"],
        "in_stock": True,
        "notes": "Portable column speaker for small events, accepts RCA",
        "rental_url": "https://www.bisono.cz/"
    },
    {
        "id": "spk-rcf-art-735",
        "name": "RCF ART 735-A MK4",
        "category": "speakers",
        "rental_price_eur": 70.0,
        "power_watts": 1400,
        "max_guests": 180,
        "outputs": [],
        "inputs": ["XLR", "TRS"],
        "in_stock": False,  # Edge case: out of stock
        "notes": "15-inch active speaker, 1400W, premium sound quality",
        "rental_url": "https://stagelights.cz/en/?cat=sound"
    },

    # Subwoofers
    {
        "id": "sub-qsc-ksub",
        "name": "QSC KSub",
        "category": "subwoofer",
        "rental_price_eur": 85.0,
        "power_watts": 1000,
        "max_guests": 200,
        "outputs": [],
        "inputs": ["XLR", "TRS"],
        "in_stock": True,
        "notes": "12-inch active subwoofer, pairs with QSC tops",
        "rental_url": "https://www.bisono.cz/"
    },
    {
        "id": "sub-ev-ekx-18sp",
        "name": "Electro-Voice EKX-18SP",
        "category": "subwoofer",
        "rental_price_eur": 90.0,
        "power_watts": 1300,
        "max_guests": 250,
        "outputs": [],
        "inputs": ["XLR", "TRS"],
        "in_stock": True,
        "notes": "18-inch powered subwoofer for deep bass",
        "rental_url": "https://stagelights.cz/en/?cat=sound"
    },

    # Mixers
    {
        "id": "mix-allen-heath-zed-10",
        "name": "Allen & Heath ZED-10",
        "category": "mixer",
        "rental_price_eur": 25.0,
        "power_watts": 10,
        "max_guests": 0,
        "outputs": ["XLR", "RCA", "TRS"],
        "inputs": ["XLR", "RCA", "TRS"],
        "in_stock": True,
        "notes": "Compact 4-channel mixer, converts RCA to XLR outputs",
        "rental_url": "https://www.forceproduction.cz/cs/m-8-dj-technika"
    },
    {
        "id": "mix-mackie-mix8",
        "name": "Mackie Mix8",
        "category": "mixer",
        "rental_price_eur": 18.0,
        "power_watts": 5,
        "max_guests": 0,
        "outputs": ["TRS", "RCA"],
        "inputs": ["XLR", "RCA", "TRS"],
        "in_stock": True,
        "notes": "8-channel compact mixer for routing and conversion",
        "rental_url": "https://www.soh.cz/pronajem/dj-technika"
    },

    # Cables and Adapters
    {
        "id": "cable-rca-to-xlr",
        "name": "RCA-to-XLR Cable Pack (2x 3m)",
        "category": "cables_and_adapters",
        "rental_price_eur": 8.0,
        "power_watts": 0,
        "max_guests": 0,
        "outputs": ["XLR"],
        "inputs": ["RCA"],
        "in_stock": True,
        "notes": "Stereo pair RCA male to XLR male cables for port conversion",
        "rental_url": "https://stagelights.cz/en/?cat=dj"
    },
    {
        "id": "cable-xlr-5m",
        "name": "XLR Cable Pack (2x 5m)",
        "category": "cables_and_adapters",
        "rental_price_eur": 6.0,
        "power_watts": 0,
        "max_guests": 0,
        "outputs": [],
        "inputs": [],
        "in_stock": True,
        "notes": "Standard balanced XLR cables for PA connection",
        "rental_url": "https://stagelights.cz/en/?cat=dj"
    },
    {
        "id": "cable-rca-3m",
        "name": "RCA Cable Pack (2x 3m)",
        "category": "cables_and_adapters",
        "rental_price_eur": 5.0,
        "power_watts": 0,
        "max_guests": 0,
        "outputs": [],
        "inputs": [],
        "in_stock": True,
        "notes": "Stereo RCA pair for controller to mixer routing",
        "rental_url": "https://www.soh.cz/pronajem/dj-technika"
    },

    # Accessories
    {
        "id": "acc-speaker-stands",
        "name": "Speaker Stand Pair (Adjustable)",
        "category": "accessories",
        "rental_price_eur": 12.0,
        "power_watts": 0,
        "max_guests": 0,
        "outputs": [],
        "inputs": [],
        "in_stock": True,
        "notes": "Height-adjustable tripod stands for elevated speaker placement",
        "rental_url": "https://stagelights.cz/en/?cat=dj"
    },
    {
        "id": "acc-dj-booth-table",
        "name": "DJ Booth Folding Table",
        "category": "accessories",
        "rental_price_eur": 15.0,
        "power_watts": 0,
        "max_guests": 0,
        "outputs": [],
        "inputs": [],
        "in_stock": True,
        "notes": "Portable DJ table with cable routing cutouts",
        "rental_url": "https://www.soh.cz/pronajem/dj-technika"
    },
    {
        "id": "acc-power-strip",
        "name": "Power Strip (10 outlets, surge protected)",
        "category": "accessories",
        "rental_price_eur": 8.0,
        "power_watts": 0,
        "max_guests": 0,
        "outputs": [],
        "inputs": [],
        "in_stock": True,
        "notes": "Essential for multi-gear power distribution",
        "rental_url": "https://stagelights.cz/en/?cat=dj"
    },
    {
        "id": "acc-cable-ties",
        "name": "Cable Management Kit (20 ties + clips)",
        "category": "accessories",
        "rental_price_eur": 3.0,
        "power_watts": 0,
        "max_guests": 0,
        "outputs": [],
        "inputs": [],
        "in_stock": True,
        "notes": "Keep cables organized and prevent tripping hazards",
        "rental_url": "https://www.soh.cz/pronajem/dj-technika"
    },
]


def get_catalog():
    """Return the full DJ gear catalog."""
    return DJ_GEAR_CATALOG


def get_item_by_id(gear_id: str):
    """Retrieve a single item by ID."""
    for item in DJ_GEAR_CATALOG:
        if item["id"] == gear_id:
            return item
    return None
