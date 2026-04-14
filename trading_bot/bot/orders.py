import time
import asyncio
import logging
from binance.exceptions import BinanceAPIException
from requests.exceptions import RequestException

logger = logging.getLogger("trading_bot")

def handle_binance_error(e: BinanceAPIException):
    """Parses Binance API errors and logs/returns user-friendly messages."""
    code = e.code
    msg = e.message
    if code == -2019:
        friendly_msg = "Insufficient margin balance."
    elif code == -1121:
        friendly_msg = "Invalid trading pair symbol."
    elif code == -1013:
        friendly_msg = "Price or quantity does not meet exchange filters."
    elif code == -1003:
        friendly_msg = "Rate limit hit. Waiting 60s..."
        logger.warning(friendly_msg)
        time.sleep(60)
        return "RETRY"
    else:
        friendly_msg = f"Binance API Error: {code} - {msg}"
    
    logger.error(f"API Error {code}: {msg}")
    return friendly_msg

def place_market_order(client, symbol: str, side: str, quantity: float) -> dict:
    try:
        logger.debug(f"Placing MARKET {side} order for {symbol}, quantity: {quantity}")
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='MARKET',
            quantity=quantity
        )
        logger.info(f"MARKET order placed. ID: {response.get('orderId')}, Status: {response.get('status')}")
        return response
    except BinanceAPIException as e:
        err = handle_binance_error(e)
        if err == "RETRY": return place_market_order(client, symbol, side, quantity)
        raise Exception(err)
    except (RequestException, Exception) as e:
        logger.error(f"Network or system error: {str(e)}")
        raise Exception(f"Connection error: {str(e)}")

def place_limit_order(client, symbol: str, side: str, quantity: float, price: float) -> dict:
    try:
        logger.debug(f"Placing LIMIT {side} order for {symbol}, quantity: {quantity}, price: {price}")
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='LIMIT',
            timeInForce='GTC',
            quantity=quantity,
            price=price
        )
        logger.info(f"LIMIT order placed. ID: {response.get('orderId')}, Status: {response.get('status')}")
        return response
    except BinanceAPIException as e:
        err = handle_binance_error(e)
        if err == "RETRY": return place_limit_order(client, symbol, side, quantity, price)
        raise Exception(err)
    except Exception as e:
        logger.error(f"Order failed: {str(e)}")
        raise Exception(str(e))

def place_stop_limit_order(client, symbol: str, side: str, quantity: float, stop_price: float, limit_price: float) -> dict:
    try:
        logger.debug(f"Placing STOP_LIMIT {side} order for {symbol}, quantity: {quantity}, stop: {stop_price}, limit: {limit_price}")
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='STOP',
            timeInForce='GTC',
            quantity=quantity,
            stopPrice=stop_price,
            price=limit_price
        )
        logger.info(f"STOP_LIMIT order placed. ID: {response.get('orderId')}")
        return response
    except BinanceAPIException as e:
        err = handle_binance_error(e)
        if err == "RETRY": return place_stop_limit_order(client, symbol, side, quantity, stop_price, limit_price)
        raise Exception(err)
    except Exception as e:
        raise Exception(str(e))

def place_oco_order(client, symbol: str, side: str, quantity: float, price: float, stop_price: float, stop_limit_price: float) -> dict:
    """Simulates OCO on Futures using a batch of a Limit order and a Stop Limit order."""
    try:
        logger.debug(f"Placing OCO {side} for {symbol}. Price: {price}, Stop: {stop_price}, StopLimit: {stop_limit_price}")
        
        # Binance Futures does not have a native "OCO" endpoint like Spot.
        # We use batch orders to place both TP and SL.
        batch_params = [
            {
                'symbol': symbol,
                'side': side,
                'type': 'LIMIT',
                'timeInForce': 'GTC',
                'quantity': str(quantity),
                'price': str(price)
            },
            {
                'symbol': symbol,
                'side': side,
                'type': 'STOP',
                'timeInForce': 'GTC',
                'quantity': str(quantity),
                'stopPrice': str(stop_price),
                'price': str(stop_limit_price)
            }
        ]
        responses = client.futures_place_batch_order(batchOrders=batch_params)
        logger.info(f"OCO batch placed. Responses: {len(responses)}")
        return {"batch_responses": responses, "status": "BATCH_SUBMITTED"}
    except BinanceAPIException as e:
        err = handle_binance_error(e)
        raise Exception(err)
    except Exception as e:
        raise Exception(str(e))

async def place_twap_order_async(client, symbol: str, side: str, total_quantity: float, slices: int, interval_seconds: int) -> list[dict]:
    slice_qty = round(total_quantity / slices, 6) # Simple rounding
    responses = []
    logger.info(f"Starting TWAP for {symbol}: {total_quantity} total, {slices} slices every {interval_seconds}s")
    
    for i in range(slices):
        try:
            logger.info(f"Placing TWAP slice {i+1}/{slices}")
            resp = place_market_order(client, symbol, side, slice_qty)
            responses.append(resp)
            if i < slices - 1:
                await asyncio.sleep(interval_seconds)
        except Exception as e:
            logger.error(f"TWAP slice {i+1} failed: {str(e)}")
            # Continue with next slices or break? We'll continue for now.
    
    return responses

def place_twap_order(client, symbol: str, side: str, total_quantity: float, slices: int, interval_seconds: int) -> list[dict]:
    return asyncio.run(place_twap_order_async(client, symbol, side, total_quantity, slices, interval_seconds))

def place_grid_order(client, symbol: str, side: str, quantity_per_level: float, levels: int, price_step: float, base_price: float) -> list[dict]:
    responses = []
    logger.info(f"Placing GRID for {symbol}: {levels} levels, step {price_step}, base {base_price}")
    
    for i in range(levels):
        # Place orders above and below or in one direction?
        # Usually a grid spreads around a base. We'll alternate or go one-way based on side.
        # For this implementation, we'll place levels at: base, base + step, base + 2*step...
        level_price = base_price + (i * price_step)
        try:
            logger.info(f"Placing GRID level {i+1} at price {level_price}")
            resp = place_limit_order(client, symbol, side, quantity_per_level, level_price)
            responses.append(resp)
        except Exception as e:
            logger.error(f"GRID level {i+1} at {level_price} failed: {str(e)}")
            
    return responses
