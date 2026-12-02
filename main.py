import os
from dotenv import load_dotenv

from alpaca.trading.client import TradingClient
from alpaca.data.historical import (
    StockHistoricalDataClient,
    CryptoHistoricalDataClient
)
from alpaca.data.requests import (
    StockBarsRequest,
    StockLatestQuoteRequest,
    StockLatestTradeRequest,
    StockLatestBarRequest,
    CryptoBarsRequest
)
from alpaca.data.timeframe import TimeFrame

from alpaca.trading.requests import GetOrdersRequest, MarketOrderRequest
from alpaca.trading.enums import OrderSide, QueryOrderStatus, TimeInForce

from datetime import datetime, timedelta


def print_account_details(account):
    print(f"Account ID: {account.id}")
    print(f"Current status: {account.status}")
    print(f"Cash: {account.cash} {account.currency}")
    print(f"Account value: {account.equity}")
    print(account.buying_power)
    
def print_symbol_stats(quote, name):
    print(f"Info for {name}")
    print(f"Bid Price: {quote.bid_price} -- Bid Size: {quote.bid_size}")
    print(f"Ask price: {quote.ask_price} -- Ask Size: {quote.ask_size}")


if __name__ == "__main__":

    load_dotenv()

    to_trade = ["GOOG"] # put companies to trade on here

    API_KEY = os.getenv("ALPACA_API_KEY")
    SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")

    if not API_KEY or not SECRET_KEY:
        raise RuntimeError("No Keys loaded")

    # Init trading client
    trading_client = TradingClient(
        API_KEY,
        SECRET_KEY,
        paper=True
    )

    # Market data
    stock_client = StockHistoricalDataClient(
        API_KEY,
        SECRET_KEY
    )

    crypto_client = CryptoHistoricalDataClient(
        API_KEY,
        SECRET_KEY
    )

    account = trading_client.get_account()
    print_account_details(account)

    position_open = []
    bought_price = {}
    for i in range(len(to_trade)):
        position_open.append(False)
        bought_price[to_trade[i]] = 100000

    print(position_open)
    print(bought_price)
    
    
    while True: # Main trading algorithm
        for index, symbol in enumerate(to_trade):
            request = StockLatestQuoteRequest(
                symbol_or_symbols=[symbol]
            )

            quotes = stock_client.get_stock_latest_quote(request)

            quote = quotes[symbol]

            print_symbol_stats(quote, symbol)

            open_orders = trading_client.get_orders(
                filter=GetOrdersRequest(
                    status=QueryOrderStatus.OPEN,
                    symbols=[symbol]
                )
            )
            if open_orders:
                print(f"Skipping {symbol}: an order is already open")
                continue

            if not position_open[index] and bought_price[symbol] > quote.ask_price:
                order = MarketOrderRequest(
                    symbol=symbol,
                    qty=1,
                    side=OrderSide.BUY,
                    time_in_force=TimeInForce.DAY
                )
                trading_client.submit_order(order)
                print(f"Order submitted for: {symbol}\nAt price: USD{quote.ask_price}")

                bought_price[symbol] = quote.ask_price

                position_open[index] = True

            