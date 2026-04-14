import argparse
import sys
import typer
from rich import print as rprint
from rich.console import Console
from bot.client import get_client, test_connection
from bot.logging_config import setup_logger
from bot.validators import validate_params, ValidationError
from bot import orders

# Initialize logger
logger = setup_logger()
console = Console()
app = typer.Typer(help="Binance Futures Testnet Trading Bot")

def print_receipt(params: dict, response: dict):
    """Prints a formatted order receipt to the console."""
    console.print("\n[bold cyan]--- Order Request ---[/bold cyan]")
    console.print(f"Symbol    : {params.get('symbol')}")
    console.print(f"Side      : {params.get('side')}")
    console.print(f"Type      : {params.get('type')}")
    console.print(f"Quantity  : {params.get('quantity')}")
    
    console.print("\n[bold cyan]--- Order Response ---[/bold cyan]")
    if "batch_responses" in response:
        for i, resp in enumerate(response["batch_responses"]):
            console.print(f"Leg {i+1} ID : {resp.get('orderId', 'N/A')}")
            console.print(f"Status    : {resp.get('status', 'N/A')}")
    elif isinstance(response, list):
        console.print(f"Orders Placed: {len(response)}")
        if response:
            last = response[-1]
            console.print(f"Last ID   : {last.get('orderId', 'N/A')}")
            console.print(f"Total Qty : {sum(float(r.get('executedQty', 0)) for r in response)}")
    else:
        console.print(f"Order ID  : {response.get('orderId', 'N/A')}")
        console.print(f"Status    : {response.get('status', 'N/A')}")
        console.print(f"Exec Qty  : {response.get('executedQty', 'N/A')}")
        console.print(f"Avg Price : {response.get('avgPrice', 'N/A')}")

    console.print("\n[bold green]--- Result ---[/bold green]")
    console.print(f"SUCCESS: {params.get('type')} order processed.")

def run_order(params: dict):
    """Orchestrates validation and execution of an order."""
    try:
        validated = validate_params(params)
        client = get_client()
        otype = validated["type"]
        
        if otype == "MARKET":
            resp = orders.place_market_order(client, validated["symbol"], validated["side"], validated["quantity"])
        elif otype == "LIMIT":
            resp = orders.place_limit_order(client, validated["symbol"], validated["side"], validated["quantity"], validated["price"])
        elif otype == "STOP_LIMIT":
            resp = orders.place_stop_limit_order(client, validated["symbol"], validated["side"], validated["quantity"], validated["stop_price"], validated["limit_price"])
        elif otype == "OCO":
            resp = orders.place_oco_order(client, validated["symbol"], validated["side"], validated["quantity"], validated["price"], validated["stop_price"], validated["stop_limit_price"])
        elif otype == "TWAP":
            resp = orders.place_twap_order(client, validated["symbol"], validated["side"], validated["quantity"], validated["slices"], validated["interval_seconds"])
        elif otype == "GRID":
            resp = orders.place_grid_order(client, validated["symbol"], validated["side"], validated["quantity"], validated["levels"], validated["price_step"], validated["base_price"])
        
        print_receipt(validated, resp)
    except ValidationError as e:
        rprint(f"[bold red]Validation Error:[/bold red] {str(e)}")
    except Exception as e:
        rprint(f"[bold red]Execution Error:[/bold red] {str(e)}")

@app.command()
def interactive():
    """Starts the interactive menu mode."""
    while True:
        rprint("\n[bold blue]=== Binance Futures Testnet Trading Bot ===[/bold blue]")
        rprint("1. Place Market Order")
        rprint("2. Place Limit Order")
        rprint("3. Place Stop-Limit Order")
        rprint("4. Place OCO Order")
        rprint("5. Place TWAP Order")
        rprint("6. Place Grid Order")
        rprint("7. Check connection status")
        rprint("8. View recent log")
        rprint("9. Exit")
        
        choice = typer.prompt("\nSelect option", type=int)
        
        if choice == 9:
            break
        elif choice == 7:
            with console.status("[bold green]Checking connection..."):
                ok = test_connection(get_client())
            if ok: rprint("[bold green]Connection successful![/bold green]")
            else: rprint("[bold red]Connection failed.[/bold red]")
            continue
        elif choice == 8:
            try:
                with open("logs/trading_bot.log", "r") as f:
                    lines = f.readlines()
                    rprint("".join(lines[-10:]))
            except FileNotFoundError:
                rprint("[yellow]No logs found yet.[/yellow]")
            continue

        # Setup order params
        params = {}
        type_map = {1: "MARKET", 2: "LIMIT", 3: "STOP_LIMIT", 4: "OCO", 5: "TWAP", 6: "GRID"}
        params["type"] = type_map.get(choice)
        if not params["type"]:
            rprint("[red]Invalid choice.[/red]")
            continue

        params["symbol"] = typer.prompt("Symbol (e.g. BTCUSDT)")
        params["side"] = typer.prompt("Side (BUY/SELL)")
        params["quantity"] = typer.prompt("Quantity", type=float)

        if params["type"] in ["LIMIT", "OCO"]:
            params["price"] = typer.prompt("Price", type=float)
        if params["type"] in ["STOP_LIMIT", "OCO"]:
            params["stop_price"] = typer.prompt("Stop Price", type=float)
        if params["type"] == "STOP_LIMIT":
            params["limit_price"] = typer.prompt("Limit Price", type=float)
        if params["type"] == "OCO":
            params["stop_limit_price"] = typer.prompt("Stop Limit Price", type=float)
        if params["type"] == "TWAP":
            params["slices"] = typer.prompt("Slices", type=int)
            params["interval_seconds"] = typer.prompt("Interval (seconds)", type=int)
        if params["type"] == "GRID":
            params["levels"] = typer.prompt("Levels", type=int)
            params["price_step"] = typer.prompt("Price Step", type=float)
            params["base_price"] = typer.prompt("Base Price", type=float)

        run_order(params)

def main_argparse():
    parser = argparse.ArgumentParser(description="Binance Futures Bot (Non-interactive)")
    parser.add_argument("--symbol", type=str)
    parser.add_argument("--side", type=str)
    parser.add_argument("--type", type=str)
    parser.add_argument("--quantity", type=float)
    parser.add_argument("--price", type=float)
    parser.add_argument("--stop-price", type=float)
    parser.add_argument("--limit-price", type=float)
    parser.add_argument("--stop-limit-price", type=float)
    parser.add_argument("--slices", type=int)
    parser.add_argument("--interval", type=int, dest="interval_seconds")
    parser.add_argument("--levels", type=int)
    parser.add_argument("--price-step", type=float)
    parser.add_argument("--base-price", type=float)

    args = parser.parse_args()
    
    # If no symbol provided via argparse, we default to Typer interactive mode
    if not args.symbol:
        app()
    else:
        params = vars(args)
        # Filter out None values
        params = {k: v for k, v in params.items() if v is not None}
        run_order(params)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        main_argparse()
    else:
        app()
