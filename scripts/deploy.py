import os
import solcx
from web3 import Web3

# Install solidity compiler if needed
try:
    solcx.install_solc('0.8.0')
except Exception:
    pass

def compile_contract():
    # Compile file directly
    compiled = solcx.compile_files(
        ["contracts/Token.sol"],
        output_values=['abi', 'bin'],
        solc_version='0.8.0'
    )
    
    # Get the contract interface (key format is 'path:ContractName')
    contract_id = 'contracts/Token.sol:Token'
    contract_interface = compiled[contract_id]
    return contract_interface

def deploy():
    # Connect to local Ganache node
    w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))
    
    # Check connection
    if not w3.is_connected():
        raise Exception("Failed to connect to Ganache at http://127.0.0.1:8545")

    w3.eth.default_account = w3.eth.accounts[0]

    print(f"Deploying from: {w3.eth.default_account}")

    # Compile
    interface = compile_contract()
    
    # Instantiate contract class
    Token = w3.eth.contract(abi=interface['abi'], bytecode=interface['bin'])

    # Deploy
    initial_supply = 1000 * 10**18
    tx_hash = Token.constructor(initial_supply).transact()
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

    print(f"Token deployed to: {tx_receipt.contractAddress}")
    return w3, tx_receipt.contractAddress

if __name__ == "__main__":
    deploy()
