from datamodel import OrderDepth, UserId, TradingState, Order, ConversionObservation
from typing import List, Dict, Any
import string
import jsonpickle
import numpy as np
import math
import json

class Product:
    PICNIC_BASKET1 = "PICNIC_BASKET1"
    PICNIC_BASKET2 = "PICNIC_BASKET2"
    CROISSANTS = "CROISSANTS"
    JAMS = "JAMS"
    DJEMBES = "DJEMBES"
    SYNTHETIC1 = "SYNTHETIC1",
    SYNTHETIC2 = "SYNTHETIC2",
    SPREAD_1 = "SPREAD_1"
    SPREAD_2 = "SPREAD_2"

# 从 JSON 文件读取参数
with open('PARAMS.json', 'r') as f:
    PARAMS = json.load(f)

# PARAMS = {
#     "SPREAD_1": {
#         "default_spread_mean": 48, 
#         "spread_std_window": 100,
#         "zscore_threshold": 5, 
#         "target_position": 60,
#     },
#     "SPREAD_2": {
#         "default_spread_mean": 30, 
#         "spread_std_window": 100,
#         "zscore_threshold": 5, 
#         "target_position": 100,
#     },
# }

BASKET1_WEIGHTS = {
    Product.CROISSANTS: 6,
    Product.JAMS: 3,
    Product.DJEMBES: 1,
}

BASKET2_WEIGHTS = {
    Product.CROISSANTS: 4,
    Product.JAMS: 2,
}

class Trader:
    def __init__(self, params=None):
        if params is None:
            params = PARAMS
        self.params = params

        self.LIMIT = {
            Product.CROISSANTS: 250,
            Product.JAMS: 350,
            Product.DJEMBES: 60,
            Product.PICNIC_BASKET1: 60,
            Product.PICNIC_BASKET2: 100,
        }

    # 计算一档的vwap
    def get_swmid(self, order_depth) -> float:
        best_bid = max(order_depth.buy_orders.keys())
        best_ask = min(order_depth.sell_orders.keys())
        best_bid_vol = abs(order_depth.buy_orders[best_bid])
        best_ask_vol = abs(order_depth.sell_orders[best_ask])
        return (best_bid * best_ask_vol + best_ask * best_bid_vol) / (
            best_bid_vol + best_ask_vol
        )

    # 计算sythetic产品的等价可买卖额度, 即双边的implied价格, 返回自己创建的OrderDepth结构, 传给下方convert函数
    def get_synthetic_basket_order_depth(
        self, product_syn: Product, order_depths: Dict[str, OrderDepth]
    ) -> OrderDepth:
        
        if product_syn == Product.SYNTHETIC1:
            # 常量
            CROISSANTS_PER_BASKET = BASKET1_WEIGHTS[Product.CROISSANTS]
            JAMS_PER_BASKET = BASKET1_WEIGHTS[Product.JAMS]
            DJEMBES_PER_BASKET = BASKET1_WEIGHTS[Product.DJEMBES]

            # 初始化合成篮子订单深度
            synthetic_order_price = OrderDepth()

            # 计算每个组件的最佳买价和卖价
            CROISSANTS_best_bid = (
                max(order_depths[Product.CROISSANTS].buy_orders.keys())
                if order_depths[Product.CROISSANTS].buy_orders
                else 0
            )
            CROISSANTS_best_ask = (
                min(order_depths[Product.CROISSANTS].sell_orders.keys())
                if order_depths[Product.CROISSANTS].sell_orders
                else float("inf")
            )
            JAMS_best_bid = (
                max(order_depths[Product.JAMS].buy_orders.keys())
                if order_depths[Product.JAMS].buy_orders
                else 0
            )
            JAMS_best_ask = (
                min(order_depths[Product.JAMS].sell_orders.keys())
                if order_depths[Product.JAMS].sell_orders
                else float("inf")
            )
            DJEMBES_best_bid = (
                max(order_depths[Product.DJEMBES].buy_orders.keys())
                if order_depths[Product.DJEMBES].buy_orders
                else 0
            )
            DJEMBES_best_ask = (
                min(order_depths[Product.DJEMBES].sell_orders.keys())
                if order_depths[Product.DJEMBES].sell_orders
                else float("inf")
            )

            # 计算合成篮子的隐含买价和卖价
            implied_bid = (
                CROISSANTS_best_bid * CROISSANTS_PER_BASKET
                + JAMS_best_bid * JAMS_PER_BASKET
                + DJEMBES_best_bid * DJEMBES_PER_BASKET
            )
            implied_ask = (
                CROISSANTS_best_ask * CROISSANTS_PER_BASKET
                + JAMS_best_ask * JAMS_PER_BASKET
                + DJEMBES_best_ask * DJEMBES_PER_BASKET
            )

            # 计算合成篮子在隐含买价和卖价下的最大数量
            if implied_bid > 0:
                CROISSANTS_bid_volume = (
                    order_depths[Product.CROISSANTS].buy_orders[CROISSANTS_best_bid]
                    // CROISSANTS_PER_BASKET
                )
                JAMS_bid_volume = (
                    order_depths[Product.JAMS].buy_orders[JAMS_best_bid]
                    // JAMS_PER_BASKET
                )
                DJEMBES_bid_volume = (
                    order_depths[Product.DJEMBES].buy_orders[DJEMBES_best_bid]
                    // DJEMBES_PER_BASKET
                )
                implied_bid_volume = min(
                    CROISSANTS_bid_volume, JAMS_bid_volume, DJEMBES_bid_volume
                )
                synthetic_order_price.buy_orders[implied_bid] = implied_bid_volume

            if implied_ask < float("inf"):
                CROISSANTS_ask_volume = (
                    -order_depths[Product.CROISSANTS].sell_orders[CROISSANTS_best_ask]
                    // CROISSANTS_PER_BASKET
                )
                JAMS_ask_volume = (
                    -order_depths[Product.JAMS].sell_orders[JAMS_best_ask]
                    // JAMS_PER_BASKET
                )
                DJEMBES_ask_volume = (
                    -order_depths[Product.DJEMBES].sell_orders[DJEMBES_best_ask]
                    // DJEMBES_PER_BASKET
                )
                implied_ask_volume = min(
                    CROISSANTS_ask_volume, JAMS_ask_volume, DJEMBES_ask_volume
                )
                synthetic_order_price.sell_orders[implied_ask] = -implied_ask_volume
        ######################################################################################
        elif product_syn == Product.SYNTHETIC2:
            # 常量
            CROISSANTS_PER_BASKET = BASKET2_WEIGHTS[Product.CROISSANTS]
            JAMS_PER_BASKET = BASKET2_WEIGHTS[Product.JAMS]

            # 初始化合成篮子订单深度
            synthetic_order_price = OrderDepth()

            # 计算每个组件的最佳买价和卖价
            CROISSANTS_best_bid = (
                max(order_depths[Product.CROISSANTS].buy_orders.keys())
                if order_depths[Product.CROISSANTS].buy_orders
                else 0
            )
            CROISSANTS_best_ask = (
                min(order_depths[Product.CROISSANTS].sell_orders.keys())
                if order_depths[Product.CROISSANTS].sell_orders
                else float("inf")
            )
            JAMS_best_bid = (
                max(order_depths[Product.JAMS].buy_orders.keys())
                if order_depths[Product.JAMS].buy_orders
                else 0
            )
            JAMS_best_ask = (
                min(order_depths[Product.JAMS].sell_orders.keys())
                if order_depths[Product.JAMS].sell_orders
                else float("inf")
            )

            # 计算合成篮子的隐含买价和卖价
            implied_bid = (
                CROISSANTS_best_bid * CROISSANTS_PER_BASKET
                + JAMS_best_bid * JAMS_PER_BASKET
            )
            implied_ask = (
                CROISSANTS_best_ask * CROISSANTS_PER_BASKET
                + JAMS_best_ask * JAMS_PER_BASKET
            )

            # 计算合成篮子在隐含买价和卖价下的最大数量
            if implied_bid > 0:
                CROISSANTS_bid_volume = (
                    order_depths[Product.CROISSANTS].buy_orders[CROISSANTS_best_bid]
                    // CROISSANTS_PER_BASKET
                )
                JAMS_bid_volume = (
                    order_depths[Product.JAMS].buy_orders[JAMS_best_bid]
                    // JAMS_PER_BASKET
                )
                implied_bid_volume = min(
                    CROISSANTS_bid_volume, JAMS_bid_volume
                )
                synthetic_order_price.buy_orders[implied_bid] = implied_bid_volume

            if implied_ask < float("inf"):
                CROISSANTS_ask_volume = (
                    -order_depths[Product.CROISSANTS].sell_orders[CROISSANTS_best_ask]
                    // CROISSANTS_PER_BASKET
                )
                JAMS_ask_volume = (
                    -order_depths[Product.JAMS].sell_orders[JAMS_best_ask]
                    // JAMS_PER_BASKET
                )
                implied_ask_volume = min(
                    CROISSANTS_ask_volume, JAMS_ask_volume
                )
                synthetic_order_price.sell_orders[implied_ask] = -implied_ask_volume
        return synthetic_order_price

    # 生产sythetic1 产品的所有子订单, 但只检查了买卖价, 并无对齐量, 量在execute_spread_orders中对齐,
    # 但检查买卖价其实不必要, 因为此函数和execute_spread_orders都call了get_synthetic_basket_order_depth来获取price
    def convert_synthetic_basket_orders(
        self, product_syn: Product, synthetic_orders: List[Order], order_depths: Dict[str, OrderDepth]
    ) -> Dict[str, List[Order]]:
        
        if product_syn == Product.SYNTHETIC1:
            # 初始化字典以存储组件订单
            component_orders = {
                Product.CROISSANTS: [],
                Product.JAMS: [],
                Product.DJEMBES: [],
            }

            # 从上游函数获取合成篮子订单的最佳买价和卖价
            synthetic_basket_order_depth = self.get_synthetic_basket_order_depth(
                Product.SYNTHETIC1,
                order_depths
            )
            best_bid = (
                max(synthetic_basket_order_depth.buy_orders.keys())
                if synthetic_basket_order_depth.buy_orders
                else 0
            )
            best_ask = (
                min(synthetic_basket_order_depth.sell_orders.keys())
                if synthetic_basket_order_depth.sell_orders
                else float("inf")
            )

            # 遍历每个合成篮子订单
            for order in synthetic_orders:
                # 从合成篮子订单中提取价格和数量
                price = order.price
                quantity = order.quantity

                # 检查合成篮子订单是否与最佳买价或卖价一致
                if quantity > 0 and price >= best_ask:
                    # 买单 - 以最佳卖价交易组件
                    CROISSANTS_price = min(
                        order_depths[Product.CROISSANTS].sell_orders.keys()
                    )
                    JAMS_price = min(
                        order_depths[Product.JAMS].sell_orders.keys()
                    )
                    DJEMBES_price = min(order_depths[Product.DJEMBES].sell_orders.keys())
                elif quantity < 0 and price <= best_bid:
                    # 卖单 - 以最佳买价交易组件
                    CROISSANTS_price = max(order_depths[Product.CROISSANTS].buy_orders.keys())
                    JAMS_price = max(
                        order_depths[Product.JAMS].buy_orders.keys()
                    )
                    DJEMBES_price = max(order_depths[Product.DJEMBES].buy_orders.keys())
                else:
                    # 合成篮子订单与最佳买价或卖价不一致
                    continue

                # 为每个组件创建订单
                CROISSANTS_order = Order(
                    Product.CROISSANTS,
                    CROISSANTS_price,
                    quantity * BASKET1_WEIGHTS[Product.CROISSANTS],
                )
                JAMS_order = Order(
                    Product.JAMS,
                    JAMS_price,
                    quantity * BASKET1_WEIGHTS[Product.JAMS],
                )
                DJEMBES_order = Order(
                    Product.DJEMBES, DJEMBES_price, quantity * BASKET1_WEIGHTS[Product.DJEMBES]
                )

                # 将组件订单添加到相应的列表中。
                component_orders[Product.CROISSANTS].append(CROISSANTS_order)
                component_orders[Product.JAMS].append(JAMS_order)
                component_orders[Product.DJEMBES].append(DJEMBES_order)
        ###################################################################################################         
        elif product_syn == Product.SYNTHETIC2:
            # 初始化字典以存储组件订单
            component_orders = {
                Product.CROISSANTS: [],
                Product.JAMS: [],
            }

            # 从上游函数获取合成篮子订单的最佳买价和卖价
            synthetic_basket_order_depth = self.get_synthetic_basket_order_depth(
                Product.SYNTHETIC2,
                order_depths
            )
            best_bid = (
                max(synthetic_basket_order_depth.buy_orders.keys())
                if synthetic_basket_order_depth.buy_orders
                else 0
            )
            best_ask = (
                min(synthetic_basket_order_depth.sell_orders.keys())
                if synthetic_basket_order_depth.sell_orders
                else float("inf")
            )

            # 遍历每个合成篮子订单
            for order in synthetic_orders:
                # 从合成篮子订单中提取价格和数量
                price = order.price
                quantity = order.quantity

                # 检查合成篮子订单是否与最佳买价或卖价一致
                if quantity > 0 and price >= best_ask:
                    # 买单 - 以最佳卖价交易组件
                    CROISSANTS_price = min(
                        order_depths[Product.CROISSANTS].sell_orders.keys()
                    )
                    JAMS_price = min(
                        order_depths[Product.JAMS].sell_orders.keys()
                    )
                elif quantity < 0 and price <= best_bid:
                    # 卖单 - 以最佳买价交易组件
                    CROISSANTS_price = max(order_depths[Product.CROISSANTS].buy_orders.keys())
                    JAMS_price = max(
                        order_depths[Product.JAMS].buy_orders.keys()
                    )
                else:
                    # 合成篮子订单与最佳买价或卖价不一致
                    continue

                # 为每个组件创建订单
                CROISSANTS_order = Order(
                    Product.CROISSANTS,
                    CROISSANTS_price,
                    quantity * BASKET1_WEIGHTS[Product.CROISSANTS],
                )
                JAMS_order = Order(
                    Product.JAMS,
                    JAMS_price,
                    quantity * BASKET1_WEIGHTS[Product.JAMS],
                )

                # 将组件订单添加到相应的列表中。
                component_orders[Product.CROISSANTS].append(CROISSANTS_order)
                component_orders[Product.JAMS].append(JAMS_order)

        return component_orders

    def execute_spread_orders(
        self,
        product_syn: Product,
        product_basket: Product,
        target_position: int,
        basket_position: int,
        order_depths: Dict[str, OrderDepth],
    )-> Dict[str, List[Order]]:

        if target_position == basket_position:
            return None

        target_quantity = abs(target_position - basket_position)
        basket_order_depth = order_depths[product_basket]
        synthetic_order_depth = self.get_synthetic_basket_order_depth(product_syn, order_depths)

        # buy basket, sell sythetic, 即basket-synthetic的值跌至z-score阈值时
        if target_position > basket_position:
            basket_ask_price = min(basket_order_depth.sell_orders.keys())
            basket_ask_volume = abs(basket_order_depth.sell_orders[basket_ask_price])

            synthetic_bid_price = max(synthetic_order_depth.buy_orders.keys())
            synthetic_bid_volume = abs(
                synthetic_order_depth.buy_orders[synthetic_bid_price]
            )

            # 当前最大可交易量
            orderbook_volume = min(basket_ask_volume, synthetic_bid_volume)
            execute_volume = min(orderbook_volume, target_quantity)

            basket_orders = [
                Order(product_basket, basket_ask_price, execute_volume)
            ]
            synthetic_orders = [
                Order(product_syn, synthetic_bid_price, -execute_volume)
            ]

            # 利用上游函数转换出sythetic所有成分订单, 和basket订单一起返回
            aggregate_orders = self.convert_synthetic_basket_orders(
                product_syn, synthetic_orders, order_depths
            )
            aggregate_orders[product_basket] = basket_orders
            return aggregate_orders
        
        # sell basket, buy sythetic, 即basket-synthetic的值涨至z-score阈值时
        else:
            basket_bid_price = max(basket_order_depth.buy_orders.keys())
            basket_bid_volume = abs(basket_order_depth.buy_orders[basket_bid_price])

            synthetic_ask_price = min(synthetic_order_depth.sell_orders.keys())
            synthetic_ask_volume = abs(
                synthetic_order_depth.sell_orders[synthetic_ask_price]
            )

            orderbook_volume = min(basket_bid_volume, synthetic_ask_volume)
            execute_volume = min(orderbook_volume, target_quantity)

            basket_orders = [
                Order(product_basket, basket_bid_price, -execute_volume)
            ]
            synthetic_orders = [
                Order(product_syn, synthetic_ask_price, execute_volume)
            ]

            aggregate_orders = self.convert_synthetic_basket_orders(
                product_syn, synthetic_orders, order_depths
            )
            aggregate_orders[product_basket] = basket_orders
            return aggregate_orders

    def spread_orders(
        self,
        order_depths: Dict[str, OrderDepth],
        product_syn: Product,
        product_basket: Product,
        product_spread: Product,
        basket_position: int,
        spread_data: Dict[str, Any],
    )-> Dict[str, List[Order]]:
        if product_basket not in order_depths.keys():
            return None

        # 以一档vwap作为参考price, 计算当前spread并存储
        basket_order_depth = order_depths[product_basket]
        synthetic_order_depth = self.get_synthetic_basket_order_depth(product_syn, order_depths)
        basket_swmid = self.get_swmid(basket_order_depth)
        synthetic_swmid = self.get_swmid(synthetic_order_depth)
        spread = basket_swmid - synthetic_swmid
        spread_data["spread_history"].append(spread)

        if (
            len(spread_data["spread_history"])
            < self.params[product_spread]["spread_std_window"]
        ):
            return None
        elif len(spread_data["spread_history"]) > self.params[product_spread]["spread_std_window"]:
            spread_data["spread_history"].pop(0)

        spread_std = np.std(spread_data["spread_history"])

        zscore = (
            spread - self.params[product_spread]["default_spread_mean"]
        ) / spread_std

        if zscore >= self.params[product_spread]["zscore_threshold"]:
            if basket_position != -self.params[product_spread]["target_position"]:
                return self.execute_spread_orders(
                    product_syn,
                    product_basket,
                    -self.params[product_spread]["target_position"],
                    basket_position,
                    order_depths,
                )

        if zscore <= -self.params[product_spread]["zscore_threshold"]:
            if basket_position != self.params[product_spread]["target_position"]:
                return self.execute_spread_orders(
                    product_syn,
                    product_basket,
                    self.params[product_spread]["target_position"],
                    basket_position,
                    order_depths,
                )

        spread_data["prev_zscore"] = zscore
        return None

    def run(self, state: TradingState):
        traderObject = {}
        if state.traderData != None and state.traderData != "":
            traderObject = jsonpickle.decode(state.traderData)

        result = {}
        conversions = 0

        # Trade Spread_1
        if Product.SPREAD_1 not in traderObject:
            traderObject[Product.SPREAD_1] = {
                "spread_history": [],
                "prev_zscore": 0,
                "clear_flag": False,
                "curr_avg": 0,
            }

        basket_position = (
            state.position[Product.PICNIC_BASKET1]
            if Product.PICNIC_BASKET1 in state.position
            else 0
        )
        spread_orders = self.spread_orders(
            state.order_depths,
            Product.SYNTHETIC1,
            Product.PICNIC_BASKET1,
            Product.SPREAD_1,
            basket_position,
            traderObject[Product.SPREAD_1],
        )
        if spread_orders != None:
            result[Product.CROISSANTS] = spread_orders[Product.CROISSANTS]
            result[Product.JAMS] = spread_orders[Product.JAMS]
            result[Product.DJEMBES] = spread_orders[Product.DJEMBES]
            result[Product.PICNIC_BASKET1] = spread_orders[Product.PICNIC_BASKET1]

        # Trade Spread_2
        if Product.SPREAD_2 not in traderObject:
            traderObject[Product.SPREAD_2] = {
                "spread_history": [],
                "prev_zscore": 0,
                "clear_flag": False,
                "curr_avg": 0,
            }

        basket_position = (
            state.position[Product.PICNIC_BASKET2]
            if Product.PICNIC_BASKET2 in state.position
            else 0
        )
        spread_orders = self.spread_orders(
            state.order_depths,
            Product.SYNTHETIC2,
            Product.PICNIC_BASKET2,
            Product.SPREAD_2,
            basket_position,
            traderObject[Product.SPREAD_2],
        )
        if spread_orders != None:
            result[Product.CROISSANTS] = spread_orders[Product.CROISSANTS]
            result[Product.JAMS] = spread_orders[Product.JAMS]
            result[Product.PICNIC_BASKET2] = spread_orders[Product.PICNIC_BASKET2]

        traderData = jsonpickle.encode(traderObject)

        return result, conversions, traderData
