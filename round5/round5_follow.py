from datamodel import OrderDepth, UserId, TradingState, Order, ConversionObservation
from typing import List, Dict, Any
import string
import jsonpickle
import numpy as np
import math


class Product:

    RAINFOREST_RESIN = "RAINFOREST_RESIN"
    KELP = "KELP"
    SQUID_INK = "SQUID_INK"

    PICNIC_BASKET1 = "PICNIC_BASKET1"
    PICNIC_BASKET2 = "PICNIC_BASKET2"
    CROISSANTS = "CROISSANTS"
    JAMS = "JAMS"
    DJEMBES = "DJEMBES"
    # SYNTHETIC1 = "SYNTHETIC1"
    # SYNTHETIC2 = "SYNTHETIC2"
    # SPREAD = "SPREAD"
    # SPREAD2 = "SPREAD2"

    VOLCANIC_ROCK = "VOLCANIC_ROCK"
    VOLCANIC_ROCK_VOUCHER_10500 = "VOLCANIC_ROCK_VOUCHER_10500"
    VOLCANIC_ROCK_VOUCHER_10250 = "VOLCANIC_ROCK_VOUCHER_10250"
    VOLCANIC_ROCK_VOUCHER_10000 = "VOLCANIC_ROCK_VOUCHER_10000"
    VOLCANIC_ROCK_VOUCHER_9750 = "VOLCANIC_ROCK_VOUCHER_9750"
    VOLCANIC_ROCK_VOUCHER_9500 = "VOLCANIC_ROCK_VOUCHER_9500"

    MAGNIFICENT_MACARONS = "MAGNIFICENT_MACARONS"

# 定义参数
PARAMS = {
    Product.SQUID_INK: {
        "follow": "Gina"
    },
    Product.VOLCANIC_ROCK: {
        "follow": "Peter"
    },
    Product.VOLCANIC_ROCK_VOUCHER_10500: {
        "follow": "Caesar"
    },
    Product.VOLCANIC_ROCK_VOUCHER_10250: {
        "follow": "Caesar"
    },
    Product.VOLCANIC_ROCK_VOUCHER_10000: {
        "follow": "Caesar"
    },
    Product.VOLCANIC_ROCK_VOUCHER_9750: {
        "follow": "Caesar"
    },
    Product.VOLCANIC_ROCK_VOUCHER_9500: {
        "follow": "Caesar"
    },
    Product.MAGNIFICENT_MACARONS: {
        "follow": "Charlie"
    },
}

class Trader:
    def __init__(self, params=None):
        if params is None:
            params = PARAMS
        self.params = params
        
        self.LIMIT = {
            Product.PICNIC_BASKET1: 60,
            Product.PICNIC_BASKET2: 100,
            Product.CROISSANTS: 250,
            Product.JAMS: 350,
            Product.DJEMBES: 60,
            Product.RAINFOREST_RESIN: 50,
            Product.KELP: 50,
            Product.SQUID_INK: 50,
            Product.VOLCANIC_ROCK: 400,
            Product.VOLCANIC_ROCK_VOUCHER_10500: 200,
            Product.VOLCANIC_ROCK_VOUCHER_10250: 200,
            Product.VOLCANIC_ROCK_VOUCHER_10000: 200,
            Product.VOLCANIC_ROCK_VOUCHER_9750: 200,
            Product.VOLCANIC_ROCK_VOUCHER_9500: 200,
            Product.MAGNIFICENT_MACARONS: 75,
        }
    
    def follow_strat(self, order_depths, market_trade, own_trade, product, follow) -> List[Order]:
        orders = []
        if (product in market_trade) and (product in order_depths):
            for trade in market_trade[product]:
                if trade.buyer == follow and len(order_depths[product].sell_orders) != 0:
                    #print(trade.__str__())
                    best_ask = min(order_depths[product].sell_orders.keys())
                    quantity = min(trade.quantity, abs(order_depths[product].sell_orders[best_ask]))
                    orders.append(Order(product, best_ask, 1))
                elif trade.seller == follow  and len(order_depths[product].buy_orders) != 0:
                    best_bid = max(order_depths[product].buy_orders.keys())
                    quantity = min(abs(trade.quantity), order_depths[product].buy_orders[best_bid])
                    orders.append(Order(product, best_bid, -1))

        return orders
    
    def run(self, state: TradingState):
        result = {}
        conversions = 0

        ##############################################################
        squid_follow_orders = self.follow_strat(state.order_depths,
                          state.market_trades, 
                          state.own_trades, 
                          Product.SQUID_INK, 
                          self.params[Product.SQUID_INK]["follow"])
        
        result[Product.SQUID_INK] = (squid_follow_orders)

        rock_follow_orders = self.follow_strat(state.order_depths,
                          state.market_trades, 
                          state.own_trades, 
                          Product.VOLCANIC_ROCK, 
                          self.params[Product.VOLCANIC_ROCK]["follow"])
        
        result[Product.VOLCANIC_ROCK] = (rock_follow_orders)

        voucher_10500_follow_orders = self.follow_strat(state.order_depths,
                          state.market_trades, 
                          state.own_trades, 
                          Product.VOLCANIC_ROCK_VOUCHER_10500, 
                          self.params[Product.VOLCANIC_ROCK_VOUCHER_10500]["follow"])
        result[Product.VOLCANIC_ROCK_VOUCHER_10500] = (voucher_10500_follow_orders)

        voucher_10250_follow_orders = self.follow_strat(state.order_depths,
                          state.market_trades, 
                          state.own_trades, 
                          Product.VOLCANIC_ROCK_VOUCHER_10250, 
                          self.params[Product.VOLCANIC_ROCK_VOUCHER_10250]["follow"])
        result[Product.VOLCANIC_ROCK_VOUCHER_10250] = (voucher_10250_follow_orders)

        voucher_10000_follow_orders = self.follow_strat(state.order_depths,
                          state.market_trades, 
                          state.own_trades, 
                          Product.VOLCANIC_ROCK_VOUCHER_10000, 
                          self.params[Product.VOLCANIC_ROCK_VOUCHER_10000]["follow"])
        result[Product.VOLCANIC_ROCK_VOUCHER_10000] = (voucher_10000_follow_orders)

        voucher_9750_follow_orders = self.follow_strat(state.order_depths,
                          state.market_trades, 
                          state.own_trades, 
                          Product.VOLCANIC_ROCK_VOUCHER_9750, 
                          self.params[Product.VOLCANIC_ROCK_VOUCHER_9750]["follow"])
        result[Product.VOLCANIC_ROCK_VOUCHER_9750] = (voucher_9750_follow_orders)

        voucher_9500_follow_orders = self.follow_strat(state.order_depths,
                          state.market_trades, 
                          state.own_trades, 
                          Product.VOLCANIC_ROCK_VOUCHER_9500, 
                          self.params[Product.VOLCANIC_ROCK_VOUCHER_9500]["follow"])
        result[Product.VOLCANIC_ROCK_VOUCHER_9500] = (voucher_9500_follow_orders)

        macaron_follow_orders = self.follow_strat(state.order_depths,
                          state.market_trades, 
                          state.own_trades, 
                          Product.MAGNIFICENT_MACARONS, 
                          self.params[Product.MAGNIFICENT_MACARONS]["follow"])
        result[Product.MAGNIFICENT_MACARONS] = (macaron_follow_orders)
        ##############################################################


        return result, conversions, state.traderData
