"""
Synthetic Transaction & Fraud Ring Generator for Indian FinTech / E-commerce Ecosystem.
"""

import random
import datetime
import pandas as pd
from typing import List, Dict, Tuple, Any
from .ring_patterns import RingPatterns, FraudRingResult

# Reference Data for realistic Indian FinTech simulations
INDIAN_CITIES = [
    {"name": "Bengaluru", "state": "Karnataka", "pincode": "560034", "areas": ["Koramangala", "Indiranagar", "HSR Layout", "Whitefield", "Jayanagar"]},
    {"name": "Mumbai", "state": "Maharashtra", "pincode": "400050", "areas": ["Bandra West", "Andheri East", "Powai", "Juhu", "Colaba"]},
    {"name": "Delhi", "state": "Delhi", "pincode": "110001", "areas": ["Connaught Place", "Lajpat Nagar", "Hauz Khas", "Dwarka", "Rohini"]},
    {"name": "Hyderabad", "state": "Telangana", "pincode": "500081", "areas": ["Hitec City", "Gachibowli", "Madhapur", "Jubilee Hills", "Banjara Hills"]},
    {"name": "Pune", "state": "Maharashtra", "pincode": "411014", "areas": ["Viman Nagar", "Kothrud", "Koregaon Park", "Hinjewadi", "Baner"]},
    {"name": "Chennai", "state": "Tamil Nadu", "pincode": "600028", "areas": ["Adyar", "T. Nagar", "Anna Nagar", "Velachery", "Mylapore"]},
    {"name": "Kolkata", "state": "West Bengal", "pincode": "700091", "areas": ["Salt Lake", "New Town", "Park Street", "Ballygunge", "Alipore"]},
    {"name": "Jaipur", "state": "Rajasthan", "pincode": "302017", "areas": ["Malviya Nagar", "Vaishali Nagar", "C-Scheme", "Mansarovar", "Raja Park"]},
]

FIRST_NAMES = ["Aarav", "Priya", "Rahul", "Ananya", "Rohan", "Sneha", "Aditya", "Neha", "Vikram", "Pooja", "Arjun", "Kavya", "Siddharth", "Divya", "Karan", "Tanvi", "Amit", "Meera", "Varun", "Rhea"]
LAST_NAMES = ["Sharma", "Verma", "Patel", "Reddy", "Iyer", "Nair", "Gupta", "Singh", "Mukherjee", "Deshmukh", "Choudhury", "Bose", "Joshi", "Menon", "Agarwal", "Rao", "Kumar", "Bhat"]

UPI_HANDLES = ["okhdfcbank", "okicici", "okaxis", "paytm", "apl", "ybl", "ibl"]

MERCHANT_POOLS = [
    {"id": "MERCH_EL_4821", "name": "NexGen Electronics India", "category": "electronics", "avg_ticket": 12000, "payout_acc": "HDFC0001889_48291048"},
    {"id": "MERCH_FASHION_901", "name": "Vogue Thread D2C", "category": "fashion", "avg_ticket": 2800, "payout_acc": "ICIC0001402_89201948"},
    {"id": "MERCH_GROCERY_304", "name": "FreshCart QuickMart", "category": "groceries", "avg_ticket": 650, "payout_acc": "SBIN0002849_19284019"},
    {"id": "MERCH_BEAUTY_552", "name": "GlowSkin Organics", "category": "beauty", "avg_ticket": 1450, "payout_acc": "KKBK0000912_58392019"},
    {"id": "MERCH_DIGITAL_118", "name": "SkillSphere EdTech", "category": "services", "avg_ticket": 4500, "payout_acc": "UTIB0000491_91827364"},
    {"id": "MERCH_FITNESS_771", "name": "PulseGym Pro Subscriptions", "category": "services", "avg_ticket": 2200, "payout_acc": "HDFC0002104_10293847"},
    {"id": "MERCH_HOME_662", "name": "UrbanNest Home Decor", "category": "home_decor", "avg_ticket": 3800, "payout_acc": "YESB0000182_56473829"},
    {"id": "MERCH_GAMING_883", "name": "PlayVerse Gaming Credits", "category": "gaming_credits", "avg_ticket": 850, "payout_acc": "ICIC0000984_37482910"},
]

class SyntheticDataGenerator:
    def __init__(self, random_seed: int = 42):
        random.seed(random_seed)
        self.seed = random_seed

    def generate_legitimate_user(self, user_idx: int) -> Dict[str, Any]:
        fname = random.choice(FIRST_NAMES)
        lname = random.choice(LAST_NAMES)
        city_info = random.choice(INDIAN_CITIES)
        area = random.choice(city_info["areas"])
        
        user_id = f"USR_LEGIT_{user_idx:05d}"
        phone = f"+919{random.randint(100000000, 999999999)}"
        email = f"{fname.lower()}.{lname.lower()}{random.randint(1,999)}@gmail.com"
        device_id = f"dev_legit_{user_idx:05d}_{random.randint(1000, 9999)}"
        ip_addr = f"103.{random.randint(10, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"
        address = f"Flat {random.randint(1, 1204)}, {area}, {city_info['name']} - {city_info['pincode']}"
        upi_vpa = f"{fname.lower()}{random.randint(10,99)}@{random.choice(UPI_HANDLES)}"
        card_bin_hash = f"bin_{random.choice(['4591', '5241', '4012', '5120'])}_{random.randint(1000, 9999)}"
        
        return {
            "user_id": user_id,
            "user_name": f"{fname} {lname}",
            "user_phone": phone,
            "user_email": email,
            "device_fingerprint": device_id,
            "ip_address": ip_addr,
            "delivery_address": address,
            "pincode": city_info["pincode"],
            "upi_vpa": upi_vpa,
            "card_bin_hash": card_bin_hash,
            "city": city_info["name"],
            "state": city_info["state"]
        }

    def generate_legitimate_transactions(
        self, 
        num_transactions: int, 
        users_pool: List[Dict[str, Any]], 
        start_time: datetime.datetime, 
        time_span_days: int = 7
    ) -> List[Dict[str, Any]]:
        transactions = []
        
        for i in range(num_transactions):
            user = random.choice(users_pool)
            merch = random.choice(MERCHANT_POOLS)
            
            # Legitimate transactions spaced randomly over days
            delta_seconds = random.randint(0, time_span_days * 24 * 3600)
            txn_time = start_time + datetime.timedelta(seconds=delta_seconds)
            
            # Realistic amount around merchant avg
            amount = round(max(50.0, random.gauss(merch["avg_ticket"], merch["avg_ticket"] * 0.35)), 2)
            payment_method = random.choices(
                ["UPI", "CREDIT_CARD", "DEBIT_CARD", "NET_BANKING", "COD"],
                weights=[0.60, 0.18, 0.10, 0.05, 0.07]
            )[0]
            
            tx = {
                "transaction_id": f"TXN_LEGIT_{i:06d}",
                "timestamp": txn_time.isoformat(),
                "user_id": user["user_id"],
                "user_name": user["user_name"],
                "user_phone": user["user_phone"],
                "user_email": user["user_email"],
                "merchant_id": merch["id"],
                "merchant_category": merch["category"],
                "amount": amount,
                "payment_method": payment_method,
                "payment_gateway_ref": f"pay_rzp_{random.randint(1000000, 9999999)}",
                "device_fingerprint": user["device_fingerprint"],
                "ip_address": user["ip_address"],
                "delivery_address": user["delivery_address"],
                "pincode": user["pincode"],
                "payout_bank_account": merch["payout_acc"],
                "card_bin_hash": user["card_bin_hash"] if "CARD" in payment_method else "N/A",
                "upi_vpa": user["upi_vpa"] if payment_method == "UPI" else "N/A",
                "is_fraud": 0,
                "ring_id": "NONE",
                "ring_type": "NONE"
            }
            transactions.append(tx)
            
        return transactions

    def generate_full_dataset(
        self,
        num_legit_users: int = 1200,
        num_legit_txns: int = 5000,
        num_device_farms: int = 5,
        num_cashout_rings: int = 4,
        num_card_testing_rings: int = 4,
        num_rto_rings: int = 4,
        start_time: datetime.datetime = None
    ) -> Tuple[pd.DataFrame, List[FraudRingResult]]:
        """
        Generates full transaction stream with mixed legitimate activity and 
        synthetically injected organized fraud rings.
        """
        if start_time is None:
            start_time = datetime.datetime(2026, 8, 1, 10, 0, 0)
            
        # 1. Generate legitimate pool
        users_pool = [self.generate_legitimate_user(i) for i in range(num_legit_users)]
        all_transactions = self.generate_legitimate_transactions(num_legit_txns, users_pool, start_time)
        
        rings_metadata: List[FraudRingResult] = []
        
        # 2. Inject Device Farms
        for i in range(num_device_farms):
            ring_start = start_time + datetime.timedelta(days=random.randint(0, 5), hours=random.randint(1, 20))
            ring_res = RingPatterns.generate_device_farm(
                ring_idx=i+1,
                base_time=ring_start,
                cities=INDIAN_CITIES,
                num_users=random.randint(10, 20)
            )
            rings_metadata.append(ring_res)
            all_transactions.extend(ring_res.transactions)

        # 3. Inject Collusive Merchant Cashout Rings
        for i in range(num_cashout_rings):
            ring_start = start_time + datetime.timedelta(days=random.randint(0, 5), hours=random.randint(1, 20))
            ring_res = RingPatterns.generate_collusive_merchant_cashout(
                ring_idx=i+1,
                base_time=ring_start,
                cities=INDIAN_CITIES,
                num_txns=random.randint(10, 16)
            )
            rings_metadata.append(ring_res)
            all_transactions.extend(ring_res.transactions)

        # 4. Inject Velocity Card Testing Rings
        merch_ids = [m["id"] for m in MERCHANT_POOLS]
        for i in range(num_card_testing_rings):
            ring_start = start_time + datetime.timedelta(days=random.randint(0, 5), hours=random.randint(1, 20))
            ring_res = RingPatterns.generate_card_testing_velocity(
                ring_idx=i+1,
                base_time=ring_start,
                merchants=merch_ids,
                num_attempts=random.randint(20, 35)
            )
            rings_metadata.append(ring_res)
            all_transactions.extend(ring_res.transactions)

        # 5. Inject Coordinated RTO Rings
        for i in range(num_rto_rings):
            ring_start = start_time + datetime.timedelta(days=random.randint(0, 5), hours=random.randint(1, 20))
            ring_res = RingPatterns.generate_fuzzy_address_rto(
                ring_idx=i+1,
                base_time=ring_start,
                cities=INDIAN_CITIES,
                num_orders=random.randint(8, 15)
            )
            rings_metadata.append(ring_res)
            all_transactions.extend(ring_res.transactions)

        df = pd.DataFrame(all_transactions)
        # Sort chronologically
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values(by="timestamp").reset_index(drop=True)
        
        return df, rings_metadata
