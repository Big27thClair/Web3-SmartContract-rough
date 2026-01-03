import pytest
import solcx
from web3 import Web3

# Ensure solc is installed
try:
    solcx.install_solc('0.8.0')
except Exception:
    pass

@pytest.fixture
def w3():
    return Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))

@pytest.fixture
def accounts(w3):
    return w3.eth.accounts

@pytest.fixture
def token_contract(w3, accounts):
    # Compile
    compiled = solcx.compile_files(
        ["contracts/Token.sol"],
        output_values=['abi', 'bin'],
        solc_version='0.8.0'
    )
    contract_interface = compiled['contracts/Token.sol:Token']
    
    # Deploy
    Token = w3.eth.contract(abi=contract_interface['abi'], bytecode=contract_interface['bin'])
    initial_supply = 1000 * 10**18
    tx_hash = Token.constructor(initial_supply).transact({'from': accounts[0]})
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    return w3.eth.contract(address=tx_receipt.contractAddress, abi=contract_interface['abi'])

def test_initial_supply(token_contract, accounts):
    initial_supply = 1000 * 10**18
    assert token_contract.functions.totalSupply().call() == initial_supply
    assert token_contract.functions.balanceOf(accounts[0]).call() == initial_supply

def test_transfer(token_contract, accounts):
    sender = accounts[0]
    receiver = accounts[1]
    amount = 100 * 10**18
    
    # Transfer
    token_contract.functions.transfer(receiver, amount).transact({'from': sender})
    
    assert token_contract.functions.balanceOf(receiver).call() == amount
    initial_supply = 1000 * 10**18
    assert token_contract.functions.balanceOf(sender).call() == initial_supply - amount
