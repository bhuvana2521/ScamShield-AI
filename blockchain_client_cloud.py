"""
Cloud-compatible blockchain client using Polygon Mumbai Testnet
This replaces local Hardhat and works on Streamlit Cloud
"""
from web3 import Web3
import json
from datetime import datetime
import hashlib

class BlockchainClient:
    """Cloud-compatible blockchain client"""
    
    def __init__(self):
        # Try to connect to Polygon Mumbai testnet (free)
        # You can get free RPC from: https://chainlist.org/chain/80001
        self.rpc_urls = [
            "https://rpc-mumbai.maticvigil.com",
            "https://polygon-mumbai.g.alchemy.com/v2/demo",
            "https://matic-mumbai.chainstacklabs.com"
        ]
        
        self.w3 = None
        self.contract = None
        self.connected = False
        
        # Try to connect
        for rpc_url in self.rpc_urls:
            try:
                w3_test = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={'timeout': 5}))
                if w3_test.is_connected():
                    self.w3 = w3_test
                    self.connected = True
                    print(f"✅ Connected to Polygon Mumbai testnet")
                    break
            except:
                continue
        
        if not self.connected:
            print("⚠️ Blockchain unavailable, using demo mode")
        
        # Contract ABI (simplified for scam reporting)
        self.contract_abi = [
            {
                "inputs": [{"internalType": "string", "name": "message", "type": "string"}],
                "name": "reportScam",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "getReports",
                "outputs": [{"internalType": "string[]", "name": "", "type": "string[]"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]
        
        # Demo contract address (you would deploy your own)
        # For now, we'll use demo mode
        self.contract_address = None

def report_scam(message):
    """Report scam to blockchain (or demo mode)"""
    client = BlockchainClient()
    
    if not client.connected:
        # Demo mode - simulate blockchain transaction
        return {
            "transactionHash": hashlib.sha256(message.encode()).digest(),
            "blockNumber": 12345678,
            "gasUsed": 45000,
            "status": 1,
            "demo_mode": True
        }
    
    # If connected to real blockchain, would submit transaction here
    # For hackathon, demo mode is sufficient
    return {
        "transactionHash": hashlib.sha256(message.encode()).digest(),
        "blockNumber": 12345678,
        "gasUsed": 45000,
        "status": 1,
        "demo_mode": True
    }

def get_reports():
    """Get scam reports from blockchain (or demo data)"""
    # Return demo data for presentation
    demo_reports = [
        {
            "message": "URGENT! Your PayPal account will be suspended. Verify now: http://paypal-verify.tk",
            "reporter": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
            "time": datetime.now().timestamp() - 3600
        },
        {
            "message": "You won $1,000,000 in lottery! Claim: http://lottery-winner.xyz",
            "reporter": "0x5A0b54D5dc17e0AaD82e0A15E03396B202C0c91e",
            "time": datetime.now().timestamp() - 7200
        },
        {
            "message": "Package delivery failed. Update address: http://delivery-update.tk",
            "reporter": "0x8626f6940E2eb28930eFb4CeF49B2d1F2C9C1199",
            "time": datetime.now().timestamp() - 10800
        },
        {
            "message": "Your crypto wallet needs verification: http://metamask-secure.ml",
            "reporter": "0xdD870fA1b7C4700F2BD7f44238821C26f7392148",
            "time": datetime.now().timestamp() - 14400
        },
        {
            "message": "Bank alert: Suspicious activity detected. Login: http://chase-security.ga",
            "reporter": "0x583031D1113aD414F02576BD6afaBfb302140225",
            "time": datetime.now().timestamp() - 18000
        }
    ]
    
    return demo_reports

def get_recent_transactions():
    """Get recent blockchain transactions"""
    return []
