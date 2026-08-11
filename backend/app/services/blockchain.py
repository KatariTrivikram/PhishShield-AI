import os
import json
import logging
from web3 import Web3
from web3.middleware import SignAndSendRawMiddlewareBuilder
from eth_account import Account
import hashlib

logger = logging.getLogger(__name__)

class BlockchainService:
    def __init__(self):
        self.rpc_url = os.getenv("BLOCKCHAIN_RPC_URL", "http://127.0.0.1:8545")
        self.contract_address = os.getenv("CONTRACT_ADDRESS")
        self.private_key = os.getenv("BLOCKCHAIN_PRIVATE_KEY")
        
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        self.contract = None
        self.account = None

        if self.private_key and self.contract_address:
            try:
                # Load ABI from compiled Hardhat artifacts
                artifact_path = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
                    "blockchain", "artifacts", "contracts", "ThreatRegistry.sol", "ThreatRegistry.json"
                )
                
                with open(artifact_path, "r") as f:
                    artifact = json.load(f)
                    abi = artifact["abi"]

                self.account = Account.from_key(self.private_key)
                self.w3.middleware_onion.inject(SignAndSendRawMiddlewareBuilder.build(self.account), layer=0)
                self.w3.eth.default_account = self.account.address
                
                self.contract = self.w3.eth.contract(address=self.contract_address, abi=abi)
                logger.info(f"Blockchain service initialized with contract {self.contract_address}")
            except Exception as e:
                logger.error(f"Failed to initialize blockchain service: {e}")

    def _hash_indicator(self, indicator_value: str) -> bytes:
        # Using keccak256 as required by the contract bytes32
        return Web3.keccak(text=indicator_value)

    def submit_verification(self, indicator_value: str, verdict: str) -> str:
        if not self.contract:
            logger.warning("Blockchain service not configured, skipping on-chain submission.")
            return None

        try:
            indicator_hash = self._hash_indicator(indicator_value)
            
            # Call the contract function
            tx_hash = self.contract.functions.submitVerification(
                indicator_hash,
                verdict
            ).transact()
            
            # Wait for transaction receipt
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return receipt.transactionHash.hex()
        except Exception as e:
            logger.error(f"Failed to submit verification to blockchain: {e}")
            return None

    def get_verification(self, indicator_value: str) -> dict:
        if not self.contract:
            return None

        try:
            indicator_hash = self._hash_indicator(indicator_value)
            result = self.contract.functions.getVerification(indicator_hash).call()
            # Returns (string memory verdict, uint256 timestamp, address submitter, bool exists)
            return {
                "verdict": result[0],
                "timestamp": result[1],
                "submitter": result[2],
                "exists": result[3]
            }
        except Exception as e:
            logger.error(f"Failed to get verification from blockchain: {e}")
            return None

blockchain_service = BlockchainService()
