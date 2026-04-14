import logging

logger = logging.getLogger("trading_bot")

class ValidationError(Exception):
    """Custom exception for parameter validation errors."""
    pass

def validate_symbol(symbol: str):
    if not symbol or not isinstance(symbol, str):
        msg = f"Invalid symbol: {symbol}. Must be a non-empty string."
        logger.error(msg)
        raise ValidationError(msg)
    
    normalized = symbol.upper()
    if not normalized.endswith("USDT"):
        logger.warning(f"Symbol {normalized} does not end with USDT. Proceeding with caution.")
    return normalized

def validate_side(side: str):
    normalized = side.upper()
    if normalized not in ["BUY", "SELL"]:
        msg = f"Invalid side: {side}. Must be 'BUY' or 'SELL'."
        logger.error(msg)
        raise ValidationError(msg)
    return normalized

def validate_order_type(order_type: str):
    valid_types = ["MARKET", "LIMIT", "STOP_LIMIT", "OCO", "TWAP", "GRID"]
    normalized = order_type.upper()
    if normalized not in valid_types:
        msg = f"Invalid order type: {order_type}. Must be one of {valid_types}."
        logger.error(msg)
        raise ValidationError(msg)
    return normalized

def validate_positive_float(value, field_name: str):
    try:
        val = float(value)
        if val <= 0:
            raise ValueError()
        return val
    except (ValueError, TypeError):
        msg = f"Invalid {field_name}: {value}. Must be a positive number."
        logger.error(msg)
        raise ValidationError(msg)

def validate_positive_int(value, field_name: str, min_val: int = 1):
    try:
        val = int(value)
        if val < min_val:
            raise ValueError()
        return val
    except (ValueError, TypeError):
        msg = f"Invalid {field_name}: {value}. Must be an integer >= {min_val}."
        logger.error(msg)
        raise ValidationError(msg)

def validate_params(params: dict):
    """Validates a dictionary of parameters based on the order type."""
    order_type = validate_order_type(params.get("type", ""))
    
    # Generic validations
    params["symbol"] = validate_symbol(params.get("symbol", ""))
    params["side"] = validate_side(params.get("side", ""))
    params["quantity"] = validate_positive_float(params.get("quantity", 0), "quantity")

    if order_type in ["LIMIT", "OCO"]:
        params["price"] = validate_positive_float(params.get("price", 0), "price")
    
    if order_type in ["STOP_LIMIT", "OCO"]:
        params["stop_price"] = validate_positive_float(params.get("stop_price", 0), "stop_price")
    
    if order_type == "STOP_LIMIT":
        params["limit_price"] = validate_positive_float(params.get("limit_price", 0), "limit_price")

    if order_type == "OCO":
        params["stop_limit_price"] = validate_positive_float(params.get("stop_limit_price", 0), "stop_limit_price")

    if order_type == "TWAP":
        params["slices"] = validate_positive_int(params.get("slices", 0), "slices", min_val=2)
        params["interval_seconds"] = validate_positive_int(params.get("interval_seconds", 0), "interval_seconds", min_val=1)

    if order_type == "GRID":
        params["levels"] = validate_positive_int(params.get("levels", 0), "levels", min_val=2)
        params["price_step"] = validate_positive_float(params.get("price_step", 0), "price_step")
        params["base_price"] = validate_positive_float(params.get("base_price", 0), "base_price")

    return params
