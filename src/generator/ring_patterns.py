"""
Abuse Ring Typologies and Pattern Generators for Indian FinTech / E-commerce.
"""

from dataclasses import dataclass
from typing import List, Dict, Any
import random
import datetime

@dataclass
class FraudRingResult:
    ring_id: str
    ring_type: str
    transactions: List[Dict[str, Any]]
    description: str

class RingPatterns:
    @staticmethod
    def generate_device_farm(
        ring_idx: int,
        base_time: datetime.datetime,
        cities: List[Dict[str, Any]],
        num_users: int = 15,
        target_merchant: str = "MERCH_EL_4821"
    ) -> FraudRingResult:
        """
        Device Farm Syndicate: Multiple accounts operating from 1-2 device IDs 
        and 1 IP subnet, ordering high-ticket goods using coupon arbitrage or COD.
        Uses fuzzy variations of the same base address.
        """
        ring_id = f"RING_DEV_{ring_idx:03d}"
        device_id = f"dev_farm_{random.randint(1000, 9999)}_{ring_idx}"
        ip_subnet = f"103.24.{random.randint(10, 200)}"
        city_info = random.choice(cities)
        
        base_street = f"Flat {random.randint(100, 990)}, Shanti Kunj Apartments"
        area = city_info["areas"][0]
        pincode = city_info["pincode"]
        city = city_info["name"]
        state = city_info["state"]
        
        # Address variations
        variations = [
            f"{base_street}, {area}, {city}, {state} - {pincode}",
            f"F-{base_street.split()[1]} Shanti Kunj Apt, Near Main Gate, {area}, {city} {pincode}",
            f"Flat No {base_street.split()[1]}, Shanti Kunj, Opp Water Tank, {area}, {city} - {pincode}",
            f"{base_street.split()[1]}/Shanti Kunj Apts, {area}, {city} PIN:{pincode}",
        ]

        transactions = []
        for i in range(num_users):
            user_id = f"USR_RING_{ring_idx}_{i:03d}"
            phone = f"+9198{random.randint(10000000, 99999999)}"
            email = f"user_{ring_idx}_{i}_{random.randint(100,999)}@quickmail.in"
            addr = random.choice(variations)
            
            # Burst of transactions within 30 minutes
            txn_time = base_time + datetime.timedelta(minutes=random.randint(1, 35), seconds=random.randint(0, 59))
            amount = round(random.uniform(4999.0, 18999.0), 2)
            payment_method = random.choice(["COD", "UPI"])
            
            tx = {
                "transaction_id": f"TXN_{ring_id}_{i:04d}",
                "timestamp": txn_time.isoformat(),
                "user_id": user_id,
                "user_name": f"User Farm {ring_idx}-{i}",
                "user_phone": phone,
                "user_email": email,
                "merchant_id": target_merchant,
                "merchant_category": "electronics",
                "amount": amount,
                "payment_method": payment_method,
                "payment_gateway_ref": f"pay_farm_{random.randint(100000, 999999)}",
                "device_fingerprint": device_id,
                "ip_address": f"{ip_subnet}.{random.randint(2, 250)}",
                "delivery_address": addr,
                "pincode": pincode,
                "payout_bank_account": f"HDFC0001001_{random.randint(10000000, 99999999)}",
                "card_bin_hash": "N/A" if payment_method == "COD" else f"bin_4591_{random.randint(1000,9999)}",
                "upi_vpa": f"farm{ring_idx}_{i}@okaxis" if payment_method == "UPI" else "N/A",
                "is_fraud": 1,
                "ring_id": ring_id,
                "ring_type": "DEVICE_FARM"
            }
            transactions.append(tx)
            
        return FraudRingResult(
            ring_id=ring_id,
            ring_type="DEVICE_FARM",
            transactions=transactions,
            description=f"Device farm of {num_users} users sharing device '{device_id}' and IP subnet '{ip_subnet}' targeting {target_merchant}"
        )

    @staticmethod
    def generate_collusive_merchant_cashout(
        ring_idx: int,
        base_time: datetime.datetime,
        cities: List[Dict[str, Any]],
        num_txns: int = 12
    ) -> FraudRingResult:
        """
        Collusive Merchant Cashout: A fraudulent merchant account onboarded to Razorpay
        colludes with multiple synthetic buyer accounts to execute high-ticket card/BNPL 
        transactions for cash-out to a shared beneficiary account before chargebacks land.
        """
        ring_id = f"RING_CASHOUT_{ring_idx:03d}"
        collusive_merchant = f"MERCH_SHELL_{ring_idx:03d}"
        shared_payout_account = f"ICIC0002931_{random.randint(10000000, 99999999)}"
        ip_subnet = f"49.207.{random.randint(10, 250)}"
        
        transactions = []
        for i in range(num_txns):
            user_id = f"USR_CASH_{ring_idx}_{i:03d}"
            phone = f"+9197{random.randint(10000000, 99999999)}"
            email = f"cashout_{ring_idx}_{i}@mailtemp.org"
            city_info = random.choice(cities)
            addr = f"Plot {random.randint(1, 200)}, Sector {random.randint(1, 50)}, {city_info['name']} - {city_info['pincode']}"
            
            # High velocity within 2 hours
            txn_time = base_time + datetime.timedelta(minutes=random.randint(2, 110))
            amount = round(random.uniform(15000.0, 48000.0), 2)
            
            tx = {
                "transaction_id": f"TXN_{ring_id}_{i:04d}",
                "timestamp": txn_time.isoformat(),
                "user_id": user_id,
                "user_name": f"Syndicate Actor {ring_idx}-{i}",
                "user_phone": phone,
                "user_email": email,
                "merchant_id": collusive_merchant,
                "merchant_category": "luxury_goods",
                "amount": amount,
                "payment_method": "CREDIT_CARD",
                "payment_gateway_ref": f"pay_cash_{random.randint(100000, 999999)}",
                "device_fingerprint": f"dev_csh_{random.randint(100, 999)}_{i % 3}", # 3 rotating devices
                "ip_address": f"{ip_subnet}.{random.randint(1, 254)}",
                "delivery_address": addr,
                "pincode": city_info["pincode"],
                "payout_bank_account": shared_payout_account,
                "card_bin_hash": f"bin_5241_{random.randint(1000, 9999)}",
                "upi_vpa": "N/A",
                "is_fraud": 1,
                "ring_id": ring_id,
                "ring_type": "COLLUSIVE_MERCHANT_CASHOUT"
            }
            transactions.append(tx)
            
        return FraudRingResult(
            ring_id=ring_id,
            ring_type="COLLUSIVE_MERCHANT_CASHOUT",
            transactions=transactions,
            description=f"Collusive cashout ring of {num_txns} card transactions against shell merchant '{collusive_merchant}' dumping to payout account '{shared_payout_account}'"
        )

    @staticmethod
    def generate_card_testing_velocity(
        ring_idx: int,
        base_time: datetime.datetime,
        merchants: List[str],
        num_attempts: int = 25
    ) -> FraudRingResult:
        """
        Card Testing Velocity: Rapid micro-transactions ($1-10 / Rs 1-100) testing 
        batches of stolen cards across multiple merchant gateways in rapid bursts.
        """
        ring_id = f"RING_CARDTEST_{ring_idx:03d}"
        device_id = f"dev_bot_{random.randint(1000, 9999)}"
        ip_addr = f"182.72.{random.randint(1, 254)}.{random.randint(1, 254)}"
        
        transactions = []
        for i in range(num_attempts):
            user_id = f"USR_BOT_{ring_idx}_{i:03d}"
            # Sub-minute velocity: 1 txn every 10-30 seconds
            txn_time = base_time + datetime.timedelta(seconds=i * random.randint(10, 30))
            amount = round(random.uniform(1.0, 99.0), 2)
            merch = random.choice(merchants)
            
            tx = {
                "transaction_id": f"TXN_{ring_id}_{i:04d}",
                "timestamp": txn_time.isoformat(),
                "user_id": user_id,
                "user_name": f"Bot Tester {i}",
                "user_phone": f"+9191{random.randint(10000000, 99999999)}",
                "user_email": f"testbot_{i}_{random.randint(1000,9999)}@dispostable.com",
                "merchant_id": merch,
                "merchant_category": "services",
                "amount": amount,
                "payment_method": "DEBIT_CARD",
                "payment_gateway_ref": f"pay_test_{random.randint(100000, 999999)}",
                "device_fingerprint": device_id,
                "ip_address": ip_addr,
                "delivery_address": "Digital Item / No Physical Delivery",
                "pincode": "000000",
                "payout_bank_account": f"SBIN0004921_{random.randint(10000000, 99999999)}",
                "card_bin_hash": f"bin_4012_{random.randint(1000, 9999)}", # Distinct stolen card hashes
                "upi_vpa": "N/A",
                "is_fraud": 1,
                "ring_id": ring_id,
                "ring_type": "VELOCITY_CARD_TESTING"
            }
            transactions.append(tx)
            
        return FraudRingResult(
            ring_id=ring_id,
            ring_type="VELOCITY_CARD_TESTING",
            transactions=transactions,
            description=f"Automated card testing bot with {num_attempts} rapid micro-transactions from device '{device_id}' across {len(set(merchants))} merchants"
        )

    @staticmethod
    def generate_fuzzy_address_rto(
        ring_idx: int,
        base_time: datetime.datetime,
        cities: List[Dict[str, Any]],
        num_orders: int = 10,
        target_merchant: str = "MERCH_FASHION_901"
    ) -> FraudRingResult:
        """
        Coordinated RTO / Address Exhaustion Ring: Multiple COD orders placed using 
        fictitious / un-deliverable address permutations with intent to cause 
        Return-To-Origin shipping loss.
        """
        ring_id = f"RING_RTO_{ring_idx:03d}"
        city_info = random.choice(cities)
        bogus_landmarks = ["Near broken bridge", "Opposite old cinema hall", "Behind yellow temple", "Call before delivery"]
        base_phone_prefix = f"+9199{random.randint(1000, 9999)}"
        
        transactions = []
        for i in range(num_orders):
            user_id = f"USR_RTO_{ring_idx}_{i:03d}"
            # Manipulated phone number suffixes
            phone = f"{base_phone_prefix}{i:04d}"
            landmark = random.choice(bogus_landmarks)
            addr = f"House {random.randint(1,999)}, {landmark}, {city_info['name']} - {city_info['pincode']}"
            txn_time = base_time + datetime.timedelta(hours=random.randint(1, 12), minutes=random.randint(0, 59))
            amount = round(random.uniform(2499.0, 7999.0), 2)
            
            tx = {
                "transaction_id": f"TXN_{ring_id}_{i:04d}",
                "timestamp": txn_time.isoformat(),
                "user_id": user_id,
                "user_name": f"Fake Buyer {ring_idx}-{i}",
                "user_phone": phone,
                "user_email": f"fake_rto_{ring_idx}_{i}@mailhub.biz",
                "merchant_id": target_merchant,
                "merchant_category": "fashion",
                "amount": amount,
                "payment_method": "COD",
                "payment_gateway_ref": f"pay_rto_{random.randint(100000, 999999)}",
                "device_fingerprint": f"dev_rto_{ring_idx}_{i % 2}", # 2 shared devices
                "ip_address": f"103.111.45.{random.randint(1, 254)}",
                "delivery_address": addr,
                "pincode": city_info["pincode"],
                "payout_bank_account": f"KKBK0000881_{random.randint(10000000, 99999999)}",
                "card_bin_hash": "N/A",
                "upi_vpa": "N/A",
                "is_fraud": 1,
                "ring_id": ring_id,
                "ring_type": "FUZZY_ADDRESS_RTO_EXHAUSTION"
            }
            transactions.append(tx)
            
        return FraudRingResult(
            ring_id=ring_id,
            ring_type="FUZZY_ADDRESS_RTO_EXHAUSTION",
            transactions=transactions,
            description=f"Coordinated RTO exhaustion ring with {num_orders} COD orders using synthetic phone prefixes and bogus address landmarks"
        )
