from binance.client import Client
from binance.exceptions import BinanceAPIException
import os
from dotenv import load_dotenv

load_dotenv()

def get_client() -> Client:
    """Returns a configured Binance client for the Testnet."""
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    client = Client(
        api_key=api_key,
        api_secret=api_secret,
        testnet=True
    )
    # Ensure the futures URL is explicitly set for the testnet
    client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"
    return client

def test_connection(client: Client) -> bool:
    """Pings the Binance Testnet to verify connection and credentials."""
    try:
        # Simple ping to check connection
        client.futures_ping()
        # Fetch account info to verify credentials
        client.futures_account_balance()
        return True
    except BinanceAPIException as e:
        print(f"Connection failed: API Error {e.status_code} - {e.message}")
        return False
    except Exception as e:
        print(f"Connection failed: {str(e)}")
        return False
