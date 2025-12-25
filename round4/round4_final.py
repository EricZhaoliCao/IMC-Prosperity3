from datamodel import OrderDepth, UserId, TradingState, Order, ConversionObservation
from typing import List, Dict, Any
import string
import jsonpickle
import numpy as np
import pandas as pd
import math
import collections


class Product:
    PICNIC_BASKET1 = "PICNIC_BASKET1"
    PICNIC_BASKET2 = "PICNIC_BASKET2"
    CROISSANTS = "CROISSANTS"
    JAMS = "JAMS"
    DJEMBES = "DJEMBES"
    SYNTHETIC1 = "SYNTHETIC1"
    SYNTHETIC2 = "SYNTHETIC2"
    SPREAD = "SPREAD"
    SPREAD2 = "SPREAD2"
    RAINFOREST_RESIN = "RAINFOREST_RESIN"
    KELP = "KELP"
    SQUID_INK = "SQUID_INK"
    VOLCANIC_ROCK = "VOLCANIC_ROCK"
    VOLCANIC_ROCK_VOUCHER_10500 = "VOLCANIC_ROCK_VOUCHER_10500"
    VOLCANIC_ROCK_VOUCHER_10250 = "VOLCANIC_ROCK_VOUCHER_10250"
    VOLCANIC_ROCK_VOUCHER_10000 = "VOLCANIC_ROCK_VOUCHER_10000"
    VOLCANIC_ROCK_VOUCHER_9750 = "VOLCANIC_ROCK_VOUCHER_9750"
    VOLCANIC_ROCK_VOUCHER_9500 = "VOLCANIC_ROCK_VOUCHER_9500"


PARAMS = {
    Product.SPREAD: {
        "default_spread_mean": 46.7624,
        "default_spread_std": 83.5354,
        "spread_std_window": 40,
        "zscore_threshold": 9,
        "target_position": 55,
    },
    Product.SPREAD2: {
        "default_spread_mean": 30.2359,
        "default_spread_std": 54.0495,
        "spread_std_window": 60,
        "zscore_threshold": 21,
        "target_position": 95,
    },
    # Market making parameters for component products
    Product.CROISSANTS: {
        "take_width": 2,
        "clear_width": 0,
        "disregard_edge": 1,
        "join_edge": 2,
        "default_edge": 5,
        "soft_position_limit": 150,
        "hedge_threshold": 14,
        "hedge_ratio": 0.65
    },
    Product.JAMS: {
        "take_width": 2,
        "clear_width": 0,
        "disregard_edge": 1,
        "join_edge": 2,
        "default_edge": 5,
        "soft_position_limit": 200,
        "hedge_threshold": 7,
        "hedge_ratio": 0.65
    },
    Product.DJEMBES: {
        "take_width": 3,
        "clear_width": 0,
        "disregard_edge": 1,
        "join_edge": 2,
        "default_edge": 6,
        "soft_position_limit": 40,
        "hedge_threshold": 4,
        "hedge_ratio": 0.75
    },
    "JAMS_DJEMBES_PAIR": {
        "default_ratio_mean": 0.49,  # Expected mean of Jams/Djembes price ratio
        "default_ratio_std": 0.015,  # Standard deviation of the ratio
        "ratio_std_window": 50,      # Window for calculating ratio std
        "zscore_threshold": 3,     # Z-score threshold for trading
        "position_limit":60,        # Max position in either leg
        "target_position": 58,       # Target position to take when signal triggers
        "min_edge": 2,               # Minimum edge for taking trades
    },
    Product.RAINFOREST_RESIN: {
        "fair_value": 10000,
        "take_width": 1,
        "clear_width": 0,
        # for making
        "disregard_edge": 2,  # disregards orders for joining or pennying within this value from fair
        "join_edge": 4,  # joins orders within this edge
        "default_edge": 3,
        "soft_position_limit": 45,
    },
    Product.KELP: {
        "take_width": 1,
        "clear_width": 0,
        "prevent_adverse": True,
        "adverse_volume": 15,
        "reversion_beta": -0.33,
    },
    Product.SQUID_INK: {
        "window_size": 500,
        "std_multiplier": 1.4,
    },
    Product.VOLCANIC_ROCK: {
        "default_spread_mean": 1.49,
        "default_spread_std": 0.50,
        "spread_std_window": 10,
        "zscore_threshold": 0.5,  # Extremely low threshold
        "target_position": 0,
        "take_width": 0.2,  # Very tight spread
        "clear_width": 0.5,  # Very tight spread
        "adverse_volume": 5,
        "max_trade_volume": 400,  # Maximum volume
    },
    Product.VOLCANIC_ROCK_VOUCHER_10500: {
        "default_spread_mean": 1.00,
        "default_spread_std": 0.03,
        "spread_std_window": 10,
        "zscore_threshold": 0.6,  # Extremely low threshold
        "target_position": 0,
        "take_width": 0.2,  # Very tight spread
        "clear_width": 0.5,  # Very tight spread
        "adverse_volume": 5,
        "max_trade_volume": 200,  # Maximum volume
    },
    Product.VOLCANIC_ROCK_VOUCHER_10250: {
        "default_spread_mean": 1.01,
        "default_spread_std": 0.07,
        "spread_std_window": 10,
        "zscore_threshold": 0.5,  # Extremely low threshold
        "target_position": 0,
        "take_width": 0.2,  # Very tight spread
        "clear_width": 0.5,  # Very tight spread
        "adverse_volume": 5,
        "max_trade_volume": 200,  # Maximum volume
    },
    Product.VOLCANIC_ROCK_VOUCHER_10000: {
        "default_spread_mean": 1.03,
        "default_spread_std": 0.16,
        "spread_std_window": 10,
        "zscore_threshold": 0.5,  # Extremely low threshold
        "target_position": 0,
        "take_width": 0.2,  # Very tight spread
        "clear_width": 0.5,  # Very tight spread
        "adverse_volume": 5,
        "max_trade_volume": 200,  # Maximum volume
    },
    Product.VOLCANIC_ROCK_VOUCHER_9750: {
        "default_spread_mean": 1.06,
        "default_spread_std": 0.25,
        "spread_std_window": 10,
        "zscore_threshold": 0.4,  # Extremely low threshold
        "target_position": 0,
        "take_width": 0.2,  # Very tight spread
        "clear_width": 0.5,  # Very tight spread
        "adverse_volume": 5,
        "max_trade_volume": 200,  # Maximum volume
    },
    Product.VOLCANIC_ROCK_VOUCHER_9500: {
        "default_spread_mean": 1.11,
        "default_spread_std": 0.31,
        "spread_std_window": 10,
        "zscore_threshold": 0.3,  # Extremely low threshold
        "target_position": 0,
        "take_width": 0.2,  # Very tight spread
        "clear_width": 0.5,  # Very tight spread
        "adverse_volume": 5,
        "max_trade_volume": 200,  # Maximum volume
    },
    # 基础参数
    'position_limit': 75,  # 仓位限制
    'conversion_limit': 10,  # 转换限制
    
    # 策略1（基本面+技术面）参数
    'sugar_weight': 0.4,  # 糖价权重
    'sunlight_weight': 0.4,  # 阳光指数权重
    'tariff_weight': 0.2,  # 关税权重
    'ma_short_window': 10,  # 短期移动平均窗口
    'ma_long_window': 50,   # 长期移动平均窗口
    
    # 策略2（市场微观结构）参数
    'depth_threshold': 5,  # 订单簿深度阈值
    'spread_threshold': 0.1,  # 价差阈值
    'volume_threshold': 3,  # 交易量阈值
    'pressure_window': 10,  # 压力计算窗口
    'pressure_threshold': 0.7,  # 压力阈值
    
    # 策略选择参数
    'strategy_window': 10,  # 策略评估窗口
    'strategy_weight_threshold': 0.6,  # 策略权重阈值
    
    # 交易参数
    'max_trade_quantity': 15,  # 最大交易数量
    'imbalance_threshold': 0.2,  # 订单簿不平衡阈值
    'price_score_neutral': 0.5,  # 价格得分中性值
    'price_score_threshold': 0.1,  # 价格得分阈值
    'spread_multiplier': 1.5,  # 价差倍数
    'flow_ratio': 1.5,  # 订单流比率
    'imbalance_ratio': 0.3,  # 订单簿不平衡比率
}

BASKET_WEIGHTS = {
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
        }

        self.STRIKE_PRICES = {
            Product.VOLCANIC_ROCK_VOUCHER_10500: 10500,
            Product.VOLCANIC_ROCK_VOUCHER_10250: 10250,
            Product.VOLCANIC_ROCK_VOUCHER_10000: 10000,
            Product.VOLCANIC_ROCK_VOUCHER_9750: 9750,
            Product.VOLCANIC_ROCK_VOUCHER_9500: 9500,
        }
        # Configuration parameters
        self.position_limit = 50
        self.target_inventory = 20 # Target inventory level (default: neutral)
        self.position_limit1 = PARAMS['position_limit']
        self.conversion_limit = PARAMS['conversion_limit']
        
        # 策略1（基本面+技术面）参数
        self.sugar_weight = PARAMS['sugar_weight']
        self.sunlight_weight = PARAMS['sunlight_weight']
        self.tariff_weight = PARAMS['tariff_weight']
        self.ma_short_window = PARAMS['ma_short_window']
        self.ma_long_window = PARAMS['ma_long_window']
        
        # 策略2（市场微观结构）参数
        self.depth_threshold = PARAMS['depth_threshold']
        self.spread_threshold = PARAMS['spread_threshold']
        self.volume_threshold = PARAMS['volume_threshold']
        self.pressure_window = PARAMS['pressure_window']
        self.pressure_threshold = PARAMS['pressure_threshold']

        # State variables
        self.price_history = {}
        self.price_history1 = []
        self.sugar_history = []
        self.sunlight_history = []
        self.sugar_history = []
        self.import_tariff_history = []
        self.buy_pressure_history = []
        self.sell_pressure_history = []
        self.spread_history1 = []
        self.imbalance_history = []
        self.volatility_estimates = {}
        self.volatility_history = {}
        self.risk_free_rate = 0.0  # 无风险利率
        self.last_mid_prices = {}
        self.timestamps = {}
        self.fair_value_estimates = {}
        self.realized_pnl = {}
        self.trades_completed = {}

        # 策略选择参数
        self.strategy_window = PARAMS['strategy_window']
        self.strategy_scores = []

    def calculate_ma(self, prices: List[float], window: int) -> float:
        """计算移动平均"""
        if len(prices) < window:
            return prices[-1] if prices else 0
        return sum(prices[-window:]) / window
    
    def normalize_value(self, value: float, history: List[float]) -> float:
        """标准化数值，处理除零情况"""
        if len(history) <= 1:
            return 0.5
            
        min_val = min(history)
        max_val = max(history)
        
        if max_val == min_val:
            return 0.5
            
        return (value - min_val) / (max_val - min_val)
    
    def calculate_price_score(self, state: TradingState) -> float:
        """计算价格得分（策略1）"""
        sugar_price = getattr(state.observations, 'sugarPrice', 0)
        sunlight_index = getattr(state.observations, 'sunlightIndex', 0)
        import_tariff = getattr(state.observations, 'importTariff', 0)
        
        self.sugar_history.append(sugar_price)
        self.sunlight_history.append(sunlight_index)
        self.import_tariff_history.append(import_tariff)
        
        sugar_score = self.normalize_value(sugar_price, self.sugar_history)
        sunlight_score = self.normalize_value(sunlight_index, self.sunlight_history)
        tariff_score = self.normalize_value(import_tariff, self.import_tariff_history)
        
        total_score = (sugar_score * self.sugar_weight - 
                      sunlight_score * self.sunlight_weight - 
                      tariff_score * self.tariff_weight)
        
        return total_score
    
    def calculate_market_pressure(self, order_depth: OrderDepth) -> tuple[float, float]:
        """计算市场买卖压力（策略2）"""
        buy_pressure = 0
        sell_pressure = 0
        
        if order_depth.buy_orders:
            for price, quantity in order_depth.buy_orders.items():
                buy_pressure += price * quantity
            
        if order_depth.sell_orders:
            for price, quantity in order_depth.sell_orders.items():
                sell_pressure += price * quantity
            
        total_pressure = buy_pressure + sell_pressure
        if total_pressure > 0:
            buy_pressure = buy_pressure / total_pressure
            sell_pressure = sell_pressure / total_pressure
            
        return buy_pressure, sell_pressure
    
    def analyze_order_flow(self, order_depth: OrderDepth) -> tuple[float, float]:
        """分析订单流（策略2）"""
        buy_flow = 0
        sell_flow = 0
        
        if order_depth.buy_orders:
            for price, quantity in order_depth.buy_orders.items():
                buy_flow += price * quantity
                
        if order_depth.sell_orders:
            for price, quantity in order_depth.sell_orders.items():
                sell_flow += price * quantity
                
        return buy_flow, sell_flow
    
    def calculate_spread_metrics(self, order_depth: OrderDepth) -> tuple[float, float]:
        """计算价差指标（策略2）"""
        if not order_depth.buy_orders or not order_depth.sell_orders:
            return 0, 0
            
        best_bid = max(order_depth.buy_orders.keys())
        best_ask = min(order_depth.sell_orders.keys())
        
        spread = best_ask - best_bid
        relative_spread = spread / best_bid
        
        return spread, relative_spread
    
    def analyze_order_book_imbalance(self, order_depth: OrderDepth) -> float:
        """分析订单簿不平衡度（策略2）"""
        if not order_depth.buy_orders or not order_depth.sell_orders:
            return 0
            
        buy_volume = 0
        sell_volume = 0
        
        for price, quantity in sorted(order_depth.buy_orders.items(), reverse=True)[:self.depth_threshold]:
            buy_volume += price * quantity
            
        for price, quantity in sorted(order_depth.sell_orders.items())[:self.depth_threshold]:
            sell_volume += price * quantity
        
        total_volume = buy_volume + sell_volume
        if total_volume == 0:
            return 0
            
        imbalance = (buy_volume - sell_volume) / total_volume
        return imbalance
    
    def evaluate_strategy_performance(self) -> tuple[float, float]:
        """评估两个策略的表现"""
        if len(self.price_history1) < self.strategy_window:
            return 0.5, 0.5  # 初始时两个策略权重相等
            
        # 计算价格变化
        price_changes = np.diff(self.price_history1[-self.strategy_window:])
        
        # 策略1得分：基于价格趋势
        strategy1_score = np.mean(price_changes) if len(price_changes) > 0 else 0
        
        # 策略2得分：基于市场压力变化
        if len(self.buy_pressure_history) >= self.strategy_window:
            pressure_changes = np.diff(self.buy_pressure_history[-self.strategy_window:])
            strategy2_score = np.mean(pressure_changes) if len(pressure_changes) > 0 else 0
        else:
            strategy2_score = 0
            
        # 标准化得分
        total_score = abs(strategy1_score) + abs(strategy2_score)
        if total_score > 0:
            strategy1_weight = abs(strategy1_score) / total_score
            strategy2_weight = abs(strategy2_score) / total_score
        else:
            strategy1_weight = 0.5
            strategy2_weight = 0.5
            
        return strategy1_weight, strategy2_weight

    def normal_cdf(self, x: float) -> float:
        """标准正态分布的累积分布函数"""
        return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0

    def normal_pdf(self, x: float) -> float:
        """标准正态分布的概率密度函数"""
        return math.exp(-x**2 / 2.0) / math.sqrt(2.0 * math.pi)

    def calculate_black_scholes_price(self, spot_price: float, strike_price: float, time_to_maturity: float, 
                                    volatility: float, is_call: bool = True) -> float:
        """计算Black-Scholes期权价格"""
        # 处理边界情况
        if time_to_maturity <= 0:
            return max(0, spot_price - strike_price) if is_call else max(0, strike_price - spot_price)
            
        # 确保波动率和时间不为0
        volatility = max(volatility, 0.0001)  # 设置最小波动率
        time_to_maturity = max(time_to_maturity, 1/252)  # 设置最小时间（1天）
        
        # 计算d1和d2
        d1 = (math.log(spot_price / strike_price) + (self.risk_free_rate + 0.5 * volatility**2) * time_to_maturity) / (volatility * math.sqrt(time_to_maturity))
        d2 = d1 - volatility * math.sqrt(time_to_maturity)

        if is_call:
            price = spot_price * self.normal_cdf(d1) - strike_price * math.exp(-self.risk_free_rate * time_to_maturity) * self.normal_cdf(d2)
        else:
            price = strike_price * math.exp(-self.risk_free_rate * time_to_maturity) * self.normal_cdf(-d2) - spot_price * self.normal_cdf(-d1)

        return price

    def calculate_historical_volatility(self, prices: List[float], window: int = 20) -> float:
        """计算历史波动率"""
        if len(prices) < 2:
            return 0.0

        returns = np.diff(np.log(prices))
        if len(returns) < window:
            return np.std(returns) * math.sqrt(252)  # 年化波动率
        return np.std(returns[-window:]) * math.sqrt(252)

    def calculate_time_to_maturity(self, product: str, timestamp: int) -> float:
        """计算到期时间（以年为单位）
        所有期权在7天后到期（1轮=1天），从round 1开始，round 1的day=0
        """
        try:
            #current_round = 3 # 获取round
            #current_day = 2    # 获取day
            
            # 计算剩余天数
            remaining_days = 4
            
            # 转换为年（假设一年有252个交易日）
            remaining_years = max(remaining_days / 252.0, 1/252)  # 最小为1天
            
            return remaining_years
        except:
            return 7/252  # 如果解析失败，返回默认值7天
        
    def get_swmid(self, order_depth) -> float:
        if not order_depth.buy_orders or not order_depth.sell_orders:
            return None

        best_bid = max(order_depth.buy_orders.keys())
        best_ask = min(order_depth.sell_orders.keys())
        best_bid_vol = abs(order_depth.buy_orders[best_bid])
        best_ask_vol = abs(order_depth.sell_orders[best_ask])
        return (best_bid * best_ask_vol + best_ask * best_bid_vol) / (
            best_bid_vol + best_ask_vol
        )

    def get_mid(self, order_depth) -> float:
        if not order_depth.buy_orders or not order_depth.sell_orders:
            return None

        best_bid = max(order_depth.buy_orders.keys())
        best_ask = min(order_depth.sell_orders.keys())
        return (best_bid + best_ask) / 2

    def get_SYNTHETIC1_basket_order_depth(
        self, order_depths: Dict[str, OrderDepth]
    ) -> OrderDepth:
        # Constants
        CROISSANTS_PER_BASKET = BASKET_WEIGHTS[Product.CROISSANTS]
        JAMS_PER_BASKET = BASKET_WEIGHTS[Product.JAMS]
        DJEMBES_PER_BASKET = BASKET_WEIGHTS[Product.DJEMBES]

        # Initialize the SYNTHETIC1 basket order depth
        SYNTHETIC1_order_price = OrderDepth()

        # Calculate the best bid and ask for each component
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

        # Calculate the implied bid and ask for the SYNTHETIC1 basket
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

        # Calculate the maximum number of SYNTHETIC1 baskets available at the implied bid and ask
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
            SYNTHETIC1_order_price.buy_orders[implied_bid] = implied_bid_volume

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
            SYNTHETIC1_order_price.sell_orders[implied_ask] = -implied_ask_volume

        return SYNTHETIC1_order_price

    def convert_SYNTHETIC1_basket_orders(
        self, SYNTHETIC1_orders: List[Order], order_depths: Dict[str, OrderDepth]
    ) -> Dict[str, List[Order]]:
        # Initialize the dictionary to store component orders
        component_orders = {
            Product.CROISSANTS: [],
            Product.JAMS: [],
            Product.DJEMBES: [],
        }

        # Get the best bid and ask for the SYNTHETIC1 basket
        SYNTHETIC1_basket_order_depth = self.get_SYNTHETIC1_basket_order_depth(
            order_depths
        )
        best_bid = (
            max(SYNTHETIC1_basket_order_depth.buy_orders.keys())
            if SYNTHETIC1_basket_order_depth.buy_orders
            else 0
        )
        best_ask = (
            min(SYNTHETIC1_basket_order_depth.sell_orders.keys())
            if SYNTHETIC1_basket_order_depth.sell_orders
            else float("inf")
        )

        # Iterate through each SYNTHETIC1 basket order
        for order in SYNTHETIC1_orders:
            # Extract the price and quantity from the SYNTHETIC1 basket order
            price = order.price
            quantity = order.quantity

            # Check if the SYNTHETIC1 basket order aligns with the best bid or ask
            if quantity > 0 and price >= best_ask:
                # Buy order - trade components at their best ask prices
                CROISSANTS_price = min(
                    order_depths[Product.CROISSANTS].sell_orders.keys()
                )
                JAMS_price = min(
                    order_depths[Product.JAMS].sell_orders.keys()
                )
                DJEMBES_price = min(order_depths[Product.DJEMBES].sell_orders.keys())
            elif quantity < 0 and price <= best_bid:
                # Sell order - trade components at their best bid prices
                CROISSANTS_price = max(order_depths[Product.CROISSANTS].buy_orders.keys())
                JAMS_price = max(
                    order_depths[Product.JAMS].buy_orders.keys()
                )
                DJEMBES_price = max(order_depths[Product.DJEMBES].buy_orders.keys())
            else:
                # The SYNTHETIC1 basket order does not align with the best bid or ask
                continue

            # Create orders for each component
            CROISSANTS_order = Order(
                Product.CROISSANTS,
                CROISSANTS_price,
                quantity * BASKET_WEIGHTS[Product.CROISSANTS],
            )
            JAMS_order = Order(
                Product.JAMS,
                JAMS_price,
                quantity * BASKET_WEIGHTS[Product.JAMS],
            )
            DJEMBES_order = Order(
                Product.DJEMBES, DJEMBES_price, quantity * BASKET_WEIGHTS[Product.DJEMBES]
            )

            # Add the component orders to the respective lists
            component_orders[Product.CROISSANTS].append(CROISSANTS_order)
            component_orders[Product.JAMS].append(JAMS_order)
            component_orders[Product.DJEMBES].append(DJEMBES_order)

        return component_orders

    def get_SYNTHETIC2_basket_order_depth(
        self, order_depths: Dict[str, OrderDepth]
    ) -> OrderDepth:
        # Constants
        CROISSANTS_PER_BASKET = BASKET2_WEIGHTS[Product.CROISSANTS]
        JAMS_PER_BASKET = BASKET2_WEIGHTS[Product.JAMS]

        # Initialize the SYNTHETIC1 basket order depth
        SYNTHETIC2_order_price = OrderDepth()

        # Calculate the best bid and ask for each component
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

        # Calculate the implied bid and ask for the SYNTHETIC1 basket
        implied_bid = (
            CROISSANTS_best_bid * CROISSANTS_PER_BASKET
            + JAMS_best_bid * JAMS_PER_BASKET
        )
        implied_ask = (
            CROISSANTS_best_ask * CROISSANTS_PER_BASKET
            + JAMS_best_ask * JAMS_PER_BASKET
        )

        # Calculate the maximum number of SYNTHETIC1 baskets available at the implied bid and ask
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
            SYNTHETIC2_order_price.buy_orders[implied_bid] = implied_bid_volume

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
            SYNTHETIC2_order_price.sell_orders[implied_ask] = -implied_ask_volume

        return SYNTHETIC2_order_price

    def convert_SYNTHETIC2_basket_orders(
        self, SYNTHETIC2_orders: List[Order], order_depths: Dict[str, OrderDepth]
    ) -> Dict[str, List[Order]]:
        # Initialize the dictionary to store component orders
        component_orders = {
            Product.CROISSANTS: [],
            Product.JAMS: [],
        }

        # Get the best bid and ask for the SYNTHETIC1 basket
        SYNTHETIC2_basket_order_depth = self.get_SYNTHETIC2_basket_order_depth(
            order_depths
        )
        best_bid = (
            max(SYNTHETIC2_basket_order_depth.buy_orders.keys())
            if SYNTHETIC2_basket_order_depth.buy_orders
            else 0
        )
        best_ask = (
            min(SYNTHETIC2_basket_order_depth.sell_orders.keys())
            if SYNTHETIC2_basket_order_depth.sell_orders
            else float("inf")
        )

        # Iterate through each SYNTHETIC2 basket order
        for order in SYNTHETIC2_orders:
            # Extract the price and quantity from the SYNTHETIC2 basket order
            price = order.price
            quantity = order.quantity

            # Check if the SYNTHETIC2 basket order aligns with the best bid or ask
            if quantity > 0 and price >= best_ask:
                # Buy order - trade components at their best ask prices
                CROISSANTS_price = min(
                    order_depths[Product.CROISSANTS].sell_orders.keys()
                )
                JAMS_price = min(
                    order_depths[Product.JAMS].sell_orders.keys()
                )
            elif quantity < 0 and price <= best_bid:
                # Sell order - trade components at their best bid prices
                CROISSANTS_price = max(order_depths[Product.CROISSANTS].buy_orders.keys())
                JAMS_price = max(
                    order_depths[Product.JAMS].buy_orders.keys()
                )
            else:
                # The SYNTHETIC2 basket order does not align with the best bid or ask
                continue

            # Create orders for each component
            CROISSANTS_order = Order(
                Product.CROISSANTS,
                CROISSANTS_price,
                quantity * BASKET2_WEIGHTS[Product.CROISSANTS],
            )
            JAMS_order = Order(
                Product.JAMS,
                JAMS_price,
                quantity * BASKET2_WEIGHTS[Product.JAMS],
            )
            # Add the component orders to the respective lists
            component_orders[Product.CROISSANTS].append(CROISSANTS_order)
            component_orders[Product.JAMS].append(JAMS_order)
        return component_orders

    def execute_spread_orders(
        self,
        target_position: int,
        basket_position: int,
        order_depths: Dict[str, OrderDepth],
    ):

        if target_position == basket_position:
            return None

        target_quantity = abs(target_position - basket_position)
        basket_order_depth = order_depths[Product.PICNIC_BASKET1]
        SYNTHETIC1_order_depth = self.get_SYNTHETIC1_basket_order_depth(order_depths)

        if target_position > basket_position:
            basket_ask_price = min(basket_order_depth.sell_orders.keys())
            basket_ask_volume = abs(basket_order_depth.sell_orders[basket_ask_price])

            SYNTHETIC1_bid_price = max(SYNTHETIC1_order_depth.buy_orders.keys())
            SYNTHETIC1_bid_volume = abs(
                SYNTHETIC1_order_depth.buy_orders[SYNTHETIC1_bid_price]
            )

            orderbook_volume = min(basket_ask_volume, SYNTHETIC1_bid_volume)
            execute_volume = min(orderbook_volume, target_quantity)

            basket_orders = [
                Order(Product.PICNIC_BASKET1, basket_ask_price, execute_volume)
            ]
            SYNTHETIC1_orders = [
                Order(Product.SYNTHETIC1, SYNTHETIC1_bid_price, -execute_volume)
            ]

            aggregate_orders = self.convert_SYNTHETIC1_basket_orders(
                SYNTHETIC1_orders, order_depths
            )
            aggregate_orders[Product.PICNIC_BASKET1] = basket_orders
            return aggregate_orders

        else:
            basket_bid_price = max(basket_order_depth.buy_orders.keys())
            basket_bid_volume = abs(basket_order_depth.buy_orders[basket_bid_price])

            SYNTHETIC1_ask_price = min(SYNTHETIC1_order_depth.sell_orders.keys())
            SYNTHETIC1_ask_volume = abs(
                SYNTHETIC1_order_depth.sell_orders[SYNTHETIC1_ask_price]
            )

            orderbook_volume = min(basket_bid_volume, SYNTHETIC1_ask_volume)
            execute_volume = min(orderbook_volume, target_quantity)

            basket_orders = [
                Order(Product.PICNIC_BASKET1, basket_bid_price, -execute_volume)
            ]
            SYNTHETIC1_orders = [
                Order(Product.SYNTHETIC1, SYNTHETIC1_ask_price, execute_volume)
            ]

            aggregate_orders = self.convert_SYNTHETIC1_basket_orders(
                SYNTHETIC1_orders, order_depths
            )
            aggregate_orders[Product.PICNIC_BASKET1] = basket_orders
            return aggregate_orders

    def spread_orders(
        self,
        order_depths: Dict[str, OrderDepth],
        product: Product,
        basket_position: int,
        spread_data: Dict[str, Any],
    ):
        if Product.PICNIC_BASKET1 not in order_depths.keys():
            return None

        basket_order_depth = order_depths[Product.PICNIC_BASKET1]
        SYNTHETIC1_order_depth = self.get_SYNTHETIC1_basket_order_depth(order_depths)
        basket_swmid = self.get_swmid(basket_order_depth)
        SYNTHETIC1_swmid = self.get_swmid(SYNTHETIC1_order_depth)

        # Check if either mid is None (no valid orders on one side)
        if basket_swmid is None or SYNTHETIC1_swmid is None:
            return None

        spread = basket_swmid - SYNTHETIC1_swmid
        spread_data["spread_history"].append(spread)

        if (
            len(spread_data["spread_history"])
            < self.params[Product.SPREAD]["spread_std_window"]
        ):
            return None
        elif len(spread_data["spread_history"]) > self.params[Product.SPREAD]["spread_std_window"]:
            spread_data["spread_history"].pop(0)
        

        spread_std = np.std(spread_data["spread_history"])

        zscore = (
            spread - self.params[Product.SPREAD]["default_spread_mean"]
        ) / spread_std

        if zscore >= self.params[Product.SPREAD]["zscore_threshold"]:
            if basket_position != -self.params[Product.SPREAD]["target_position"]:
                return self.execute_spread_orders(
                    -self.params[Product.SPREAD]["target_position"],
                    basket_position,
                    order_depths,
                )

        if zscore <= -self.params[Product.SPREAD]["zscore_threshold"]:
            if basket_position != self.params[Product.SPREAD]["target_position"]:
                return self.execute_spread_orders(
                    self.params[Product.SPREAD]["target_position"],
                    basket_position,
                    order_depths,
                )

        spread_data["prev_zscore"] = zscore
        return None

    def spread2_orders(
    self,
    order_depths: Dict[str, OrderDepth],
    product: Product,
    basket_position: int,
    spread_data: Dict[str, Any],
    ):
        if Product.PICNIC_BASKET2 not in order_depths:
            return None

        basket_order_depth = order_depths[Product.PICNIC_BASKET2]
        SYNTHETIC2_order_depth = self.get_SYNTHETIC2_basket_order_depth(order_depths)

        basket_swmid = self.get_swmid(basket_order_depth)
        synthetic_swmid = self.get_swmid(SYNTHETIC2_order_depth)

        # Check if either mid is None (no valid orders on one side)
        if basket_swmid is None or synthetic_swmid is None:
            return None

        spread = basket_swmid - synthetic_swmid
        spread_data["spread_history"].append(spread)

        if len(spread_data["spread_history"]) < self.params[Product.SPREAD2]["spread_std_window"]:
            return None
        elif len(spread_data["spread_history"]) > self.params[Product.SPREAD2]["spread_std_window"]:
            spread_data["spread_history"].pop(0)

        spread_std = np.std(spread_data["spread_history"])
        zscore = (spread - self.params[Product.SPREAD2]["default_spread_mean"]) / spread_std

        if zscore >= self.params[Product.SPREAD2]["zscore_threshold"]:
            if basket_position != -self.params[Product.SPREAD2]["target_position"]:
                return self.execute_spread2_orders(
                    -self.params[Product.SPREAD2]["target_position"],
                    basket_position,
                    order_depths,
                )

        if zscore <= -self.params[Product.SPREAD2]["zscore_threshold"]:
            if basket_position != self.params[Product.SPREAD2]["target_position"]:
                return self.execute_spread2_orders(
                    self.params[Product.SPREAD2]["target_position"],
                    basket_position,
                    order_depths,
                )

        spread_data["prev_zscore"] = zscore
        return None

    def execute_spread2_orders(
    self,
    target_position: int,
    basket_position: int,
    order_depths: Dict[str, OrderDepth],
    ):
        if target_position == basket_position:
            return None

        target_quantity = abs(target_position - basket_position)
        basket_order_depth = order_depths[Product.PICNIC_BASKET2]
        SYNTHETIC2_order_depth = self.get_SYNTHETIC2_basket_order_depth(order_depths)

        if target_position > basket_position:
            # Buy ETF2, sell synthetic
            basket_ask_price = min(basket_order_depth.sell_orders.keys())
            basket_ask_volume = abs(basket_order_depth.sell_orders[basket_ask_price])

            synthetic_bid_price = max(SYNTHETIC2_order_depth.buy_orders.keys())
            synthetic_bid_volume = abs(SYNTHETIC2_order_depth.buy_orders[synthetic_bid_price])

            execute_volume = min(basket_ask_volume, synthetic_bid_volume, target_quantity)

            basket_orders = [Order(Product.PICNIC_BASKET2, basket_ask_price, execute_volume)]
            synthetic_orders = [Order(Product.SYNTHETIC2, synthetic_bid_price, -execute_volume)]

        else:
            # Sell ETF2, buy synthetic
            basket_bid_price = max(basket_order_depth.buy_orders.keys())
            basket_bid_volume = abs(basket_order_depth.buy_orders[basket_bid_price])

            synthetic_ask_price = min(SYNTHETIC2_order_depth.sell_orders.keys())
            synthetic_ask_volume = abs(SYNTHETIC2_order_depth.sell_orders[synthetic_ask_price])

            execute_volume = min(basket_bid_volume, synthetic_ask_volume, target_quantity)

            basket_orders = [Order(Product.PICNIC_BASKET2, basket_bid_price, -execute_volume)]
            synthetic_orders = [Order(Product.SYNTHETIC2, synthetic_ask_price, execute_volume)]

        aggregate_orders = self.convert_SYNTHETIC2_basket_orders(synthetic_orders, order_depths)
        aggregate_orders[Product.PICNIC_BASKET2] = basket_orders
        return aggregate_orders

    # Market making functions from the second code snippet
    def take_best_orders(
        self,
        product: str,
        fair_value: int,
        take_width: float,
        orders: List[Order],
        order_depth: OrderDepth,
        position: int,
        buy_order_volume: int,
        sell_order_volume: int,
        prevent_adverse: bool = False, #新参数
        adverse_volume: int = 0, #新参数
    ) -> (int, int):
        position_limit = self.LIMIT[product]

        if len(order_depth.sell_orders) != 0:
            best_ask = min(order_depth.sell_orders.keys())
            best_ask_amount = -1 * order_depth.sell_orders[best_ask]

            # 如果开启了prevent_adverse, 且该ask档上的量过大, 即有下跌风险, 不买入
            if not prevent_adverse or abs(best_ask_amount) <= adverse_volume:
                # 如果发现较低卖价, 考虑买入
                if best_ask <= fair_value - take_width:
                    quantity = min(
                        best_ask_amount, position_limit - position # 最多可以挂的amount
                    )  # max amt to buy
                    if quantity > 0:
                        orders.append(Order(product, best_ask, quantity))
                        buy_order_volume += quantity
                        # 从orderbook中删除对应挂单, 默认已成交
                        order_depth.sell_orders[best_ask] += quantity
                        if order_depth.sell_orders[best_ask] == 0:
                            del order_depth.sell_orders[best_ask]

        if len(order_depth.buy_orders) != 0:
            best_bid = max(order_depth.buy_orders.keys())
            best_bid_amount = order_depth.buy_orders[best_bid]

            # 同理, 如果开启了prevent_adverse, 且该bid档上的量过大, 可能会继续上涨, 不急于卖出
            if not prevent_adverse or abs(best_bid_amount) <= adverse_volume:
                if best_bid >= fair_value + take_width:
                    quantity = min(
                        best_bid_amount, position_limit + position
                    )  # should be the max we can sell
                    if quantity > 0:
                        orders.append(Order(product, best_bid, -1 * quantity))
                        sell_order_volume += quantity
                        order_depth.buy_orders[best_bid] -= quantity
                        if order_depth.buy_orders[best_bid] == 0:
                            del order_depth.buy_orders[best_bid]

        return buy_order_volume, sell_order_volume

    # take策略之后, 如有vacancy, 则继续做make, 此函数负责挂单, bid, ask在make_orders中算出
    def market_make(
        self,
        product: str,
        orders: List[Order],
        bid: int,
        ask: int,
        position: int,
        buy_order_volume: int,
        sell_order_volume: int,
    ) -> (int, int):
        buy_quantity = self.LIMIT[product] - (position + buy_order_volume)
        if buy_quantity > 0:
            orders.append(Order(product, round(bid), buy_quantity))  # Buy order

        sell_quantity = self.LIMIT[product] + (position - sell_order_volume)
        if sell_quantity > 0:
            orders.append(Order(product, round(ask), -sell_quantity))  # Sell order
        return buy_order_volume, sell_order_volume

    # clear_orders的上游函数, 仓位管理
    def clear_position_order(
        self,
        product: str,
        fair_value: float,
        width: int,                 #引入新的参数, 清单width
        orders: List[Order],
        order_depth: OrderDepth,
        position: int,
        buy_order_volume: int,
        sell_order_volume: int,
    ) -> List[Order]:
        position_after_take = position + buy_order_volume - sell_order_volume
        fair_for_bid = round(fair_value - width)
        fair_for_ask = round(fair_value + width)

        buy_quantity = self.LIMIT[product] - (position + buy_order_volume)
        sell_quantity = self.LIMIT[product] + (position - sell_order_volume)

        if position_after_take > 0:
            # Aggregate volume from all buy orders with price greater than fair_for_ask
            # 相比tutorial, 改为sum了, 清单速度可能更快
            clear_quantity = sum(
                volume
                for price, volume in order_depth.buy_orders.items()
                if price >= fair_for_ask
            )
            clear_quantity = min(clear_quantity, position_after_take)
            sent_quantity = min(sell_quantity, clear_quantity)
            if sent_quantity > 0:
                orders.append(Order(product, fair_for_ask, -abs(sent_quantity)))
                sell_order_volume += abs(sent_quantity)

        if position_after_take < 0:
            # Aggregate volume from all sell orders with price lower than fair_for_bid
            # 此处同理
            clear_quantity = sum(
                abs(volume)
                for price, volume in order_depth.sell_orders.items()
                if price <= fair_for_bid
            )
            clear_quantity = min(clear_quantity, abs(position_after_take))
            sent_quantity = min(buy_quantity, clear_quantity)
            if sent_quantity > 0:
                orders.append(Order(product, fair_for_bid, abs(sent_quantity)))
                buy_order_volume += abs(sent_quantity)

        return buy_order_volume, sell_order_volume

    # 计算波动较大的kelp的fair price
    def kelp_fair_value(self, order_depth: OrderDepth, traderObject) -> float:
        if len(order_depth.sell_orders) != 0 and len(order_depth.buy_orders) != 0:
            best_ask = min(order_depth.sell_orders.keys())
            best_bid = max(order_depth.buy_orders.keys())
            # 只选出volume足够大的档位
            filtered_ask = [
                price
                for price in order_depth.sell_orders.keys()
                if abs(order_depth.sell_orders[price])
                >= self.params[Product.KELP]["adverse_volume"]
            ]
            filtered_bid = [
                price
                for price in order_depth.buy_orders.keys()
                if abs(order_depth.buy_orders[price])
                >= self.params[Product.KELP]["adverse_volume"]
            ]
            mm_ask = min(filtered_ask) if len(filtered_ask) > 0 else None
            mm_bid = max(filtered_bid) if len(filtered_bid) > 0 else None
            if mm_ask == None or mm_bid == None:
                if traderObject.get("kelp_last_price", None) == None:
                    mmmid_price = (best_ask + best_bid) / 2
                else:
                    mmmid_price = traderObject["kelp_last_price"]
            else:
                mmmid_price = (mm_ask + mm_bid) / 2

            # 基于过于return * 回归系数, 算出下一期预测的return, traderObject是从tradingState中获取
            if traderObject.get("kelp_last_price", None) != None:
                last_price = traderObject["kelp_last_price"]
                last_returns = (mmmid_price - last_price) / last_price
                pred_returns = (
                    last_returns * self.params[Product.KELP]["reversion_beta"]
                )
                fair = mmmid_price + (mmmid_price * pred_returns)
            else:
                fair = mmmid_price
            traderObject["kelp_last_price"] = mmmid_price
            return fair
        return None

    def squid_fair_value(self, order_depth: OrderDepth, traderObject) -> float:
        if len(order_depth.sell_orders) != 0 and len(order_depth.buy_orders) != 0:
            best_ask = min(order_depth.sell_orders.keys())
            best_bid = max(order_depth.buy_orders.keys())
            # 只选出volume足够大的档位
            filtered_ask = [
                price
                for price in order_depth.sell_orders.keys()
                if abs(order_depth.sell_orders[price])
                >= self.params[Product.SQUID_INK]["adverse_volume"]
            ]
            filtered_bid = [
                price
                for price in order_depth.buy_orders.keys()
                if abs(order_depth.buy_orders[price])
                >= self.params[Product.SQUID_INK]["adverse_volume"]
            ]
            mm_ask = min(filtered_ask) if len(filtered_ask) > 0 else None
            mm_bid = max(filtered_bid) if len(filtered_bid) > 0 else None
            if mm_ask == None or mm_bid == None:
                mmmid_price = (best_ask + best_bid) / 2
            else:
                mmmid_price = (mm_ask + mm_bid) / 2

            fair = mmmid_price

            return fair
        return None

    # 单纯return take策略返回的要buy/sell的volume
    def take_orders(
        self,
        product: str,
        order_depth: OrderDepth,
        fair_value: float,
        take_width: float,
        position: int,
        prevent_adverse: bool = False,
        adverse_volume: int = 0,
    ) -> (List[Order], int, int):
        orders: List[Order] = []
        buy_order_volume = 0
        sell_order_volume = 0

        buy_order_volume, sell_order_volume = self.take_best_orders(
            product,
            fair_value,
            take_width,
            orders,
            order_depth,
            position,
            buy_order_volume,
            sell_order_volume,
            prevent_adverse,
            adverse_volume,
        )
        return orders, buy_order_volume, sell_order_volume

    # 单纯return 仓位管理函数返回的要清仓的volume
    def clear_orders(
        self,
        product: str,
        order_depth: OrderDepth,
        fair_value: float,
        clear_width: int,
        position: int,
        buy_order_volume: int,
        sell_order_volume: int,
    ) -> (List[Order], int, int):
        orders: List[Order] = []
        buy_order_volume, sell_order_volume = self.clear_position_order(
            product,
            fair_value,
            clear_width,
            orders,
            order_depth,
            position,
            buy_order_volume,
            sell_order_volume,
        )
        return orders, buy_order_volume, sell_order_volume

    # market_make的上游函数, 算resin的make策略挂单的最优价格
    def make_orders_1(
        self,
        product,
        order_depth: OrderDepth,
        fair_value: float,
        position: int,
        buy_order_volume: int,
        sell_order_volume: int,
        disregard_edge: float,  # disregard trades within this edge for pennying or joining
        join_edge: float,  # join trades within this edge
        default_edge: float,  # default edge to request if there are no levels to penny or join
        manage_position: bool = False,
        soft_position_limit: int = 0,
        # will penny all other levels with higher edge
    ):
        orders: List[Order] = []

        # find high ask prices
        asks_above_fair = [
            price
            for price in order_depth.sell_orders.keys()
            if price > fair_value + disregard_edge
        ]

        # find low bid prices
        bids_below_fair = [
            price
            for price in order_depth.buy_orders.keys()
            if price < fair_value - disregard_edge
        ]
        best_ask_above_fair = min(asks_above_fair) if len(asks_above_fair) > 0 else None
        best_bid_below_fair = max(bids_below_fair) if len(bids_below_fair) > 0 else None

        #设置一个默认的+-边缘值, 同时如果spread较小 (即<=join_edge, 放在当前档位, 如果很大, 则再-1以增大成交概率),
        ask = round(fair_value + default_edge)
        if best_ask_above_fair != None:
            if abs(best_ask_above_fair - fair_value) <= join_edge:
                ask = best_ask_above_fair  # join
            else:
                ask = best_ask_above_fair - 1  # penny

        bid = round(fair_value - default_edge)
        if best_bid_below_fair != None:
            if abs(fair_value - best_bid_below_fair) <= join_edge:
                bid = best_bid_below_fair
            else:
                bid = best_bid_below_fair + 1

        if manage_position:
            if position > soft_position_limit:
                ask -= 1
            elif position < -1 * soft_position_limit:
                bid += 1

        buy_order_volume, sell_order_volume = self.market_make(
            product,
            orders,
            bid,
            ask,
            position,
            buy_order_volume,
            sell_order_volume,
        )

        return orders, buy_order_volume, sell_order_volume

    # market_make的上游函数, 算kelp, squid的make策略挂单的最优价格
    def make_orders_2(
        self,
        product,
        adverse_volume,
        order_depth: OrderDepth,
        position: int,
        buy_order_volume: int,
        sell_order_volume: int,
    ):
        orders: List[Order] = []

        best_ask = min(order_depth.sell_orders.keys())
        best_bid = max(order_depth.buy_orders.keys())

        # find high ask prices
        asks_above_fair = [
                price
                for price in order_depth.sell_orders.keys()
                if abs(order_depth.sell_orders[price])
                >= adverse_volume
            ]
        # find low bid prices
        bids_below_fair = [
                price
                for price in order_depth.buy_orders.keys()
                if abs(order_depth.buy_orders[price])
                >= adverse_volume
            ]
        best_ask_above_fair = min(asks_above_fair) if len(asks_above_fair) > 0 else None
        best_bid_below_fair = max(bids_below_fair) if len(bids_below_fair) > 0 else None

        if (best_ask_above_fair != None) and (best_bid_below_fair != None):
            bs_spread = best_ask_above_fair - best_bid_below_fair
            if bs_spread >= 3:
                ask = best_ask_above_fair - 1
                bid = best_bid_below_fair + 1

                buy_order_volume, sell_order_volume = self.market_make(
                    product,
                    orders,
                    bid,
                    ask,
                    position,
                    buy_order_volume,
                    sell_order_volume,
                )

        return orders, buy_order_volume, sell_order_volume

    # 基于波动率的交易策略
    def volatility_based_trading(
        self,
        product: str,
        order_depth: OrderDepth,
        position: int,
        traderObject: dict,
        window_size: int = 10,
        std_multiplier: float = 1.5,
    ) -> List[Order]:

        orders: List[Order] = []

        # 初始化历史价格数据
        if "price_history" not in traderObject:
            traderObject["price_history"] = {
                Product.SQUID_INK: []
            }
        # 计算当前中间价
        if len(order_depth.sell_orders) == 0 or len(order_depth.buy_orders) == 0:
            return orders

        best_ask = min(order_depth.sell_orders.keys())
        best_bid = max(order_depth.buy_orders.keys())
        current_mid_price = (best_ask + best_bid) / 2

        # 更新历史价格数据
        traderObject["price_history"][product].append(current_mid_price)

        # 保持历史数据窗口大小
        if len(traderObject["price_history"][product]) > window_size:
            traderObject["price_history"][product] = traderObject["price_history"][product][-window_size:]

        # 如果历史数据不足，返回空订单
        if len(traderObject["price_history"][product]) < window_size:
            return orders

        # 计算均值和标准差
        price_mean = np.mean(traderObject["price_history"][product])
        price_std = np.std(traderObject["price_history"][product])

        # 确定交易信号
        ub_2 = price_mean + std_multiplier * price_std
        lb_2 = price_mean - std_multiplier * price_std

        # if current_mid_price >= ub_2:
        #     quantity = min(8, abs(order_depth.buy_orders[best_bid_below_fair]))
        #     print("ub_2, ", -quantity)
        #     orders.append(Order(product, best_bid_below_fair, -quantity))
        #     traderObject['trade_above'] = 0

        # if current_mid_price <= lb_2:
        #     quantity = min(8, abs(order_depth.sell_orders[best_ask_above_fair]))
        #     print("lb_2, ", quantity)
        #     orders.append(Order(product, best_ask_above_fair, quantity))
        #     traderObject['trade_below'] = 0

        if current_mid_price >= ub_2:
            quantity = 50 + position
            #print("ub_2, ", -quantity)
            orders.append(Order(product, round(current_mid_price), -quantity))

        if current_mid_price <= lb_2:
            quantity = 50 - position
            #print("lb_2, ", quantity)
            orders.append(Order(product, round(current_mid_price), quantity))

        return orders

    # Calculate fair value for each of the components based on the arbitrage spreads
    def calculate_fair_values(self, state: TradingState, traderObject):
        fair_values = {}

        # Initialize storage for fair values in trader object if not present
        if "fair_values" not in traderObject:
            traderObject["fair_values"] = {}

        # First, try to calculate fair values from ETF arbs
        if Product.PICNIC_BASKET1 in state.order_depths and all(p in state.order_depths for p in [Product.CROISSANTS, Product.JAMS, Product.DJEMBES]):
            basket1_mid = self.get_mid(state.order_depths[Product.PICNIC_BASKET1])
            synthetic1_order_depth = self.get_SYNTHETIC1_basket_order_depth(state.order_depths)
            synthetic1_mid = self.get_mid(synthetic1_order_depth)

            if basket1_mid is not None and synthetic1_mid is not None:
                # Average of ETF and synthetic gives us a good fair value estimate
                basket1_fair = (basket1_mid + synthetic1_mid) / 2
                traderObject["fair_values"]["BASKET1"] = basket1_fair

                # Derive component fair values based on the basket weights
                total_weight = sum(BASKET_WEIGHTS.values())
                # We need relative weights to decompose the basket fair value
                weight_ratio = {
                    k: v / total_weight for k, v in BASKET_WEIGHTS.items()
                }

                # If we have historical fair values, use them as base
                if all(p in traderObject["fair_values"] for p in BASKET_WEIGHTS.keys()):
                    # Use historical relative values and adjust for new basket fair value
                    current_total = sum(traderObject["fair_values"][p] * BASKET_WEIGHTS[p] for p in BASKET_WEIGHTS)
                    adjustment_factor = basket1_fair / (current_total / total_weight)

                    for product in BASKET_WEIGHTS:
                        fair_values[product] = traderObject["fair_values"][product] * adjustment_factor
                else:
                    # Initial estimate based on order book
                    component_mids = {}
                    for product in BASKET_WEIGHTS:
                        if product in state.order_depths:
                            mid = self.get_mid(state.order_depths[product])
                            if mid is not None:
                                component_mids[product] = mid

                    if len(component_mids) == len(BASKET_WEIGHTS):
                        # Scale components to match basket fair value
                        current_basket_value = sum(component_mids[p] * BASKET_WEIGHTS[p] for p in BASKET_WEIGHTS)
                        adjustment_factor = basket1_fair / (current_basket_value / total_weight)

                        for product in BASKET_WEIGHTS:
                            fair_values[product] = component_mids[product] * adjustment_factor

        # Also check ETF2 for additional data points
        if Product.PICNIC_BASKET2 in state.order_depths and all(p in state.order_depths for p in BASKET2_WEIGHTS.keys()):
            basket2_mid = self.get_mid(state.order_depths[Product.PICNIC_BASKET2])
            synthetic2_order_depth = self.get_SYNTHETIC2_basket_order_depth(state.order_depths)
            synthetic2_mid = self.get_mid(synthetic2_order_depth)

            if basket2_mid is not None and synthetic2_mid is not None:
                basket2_fair = (basket2_mid + synthetic2_mid) / 2
                traderObject["fair_values"]["BASKET2"] = basket2_fair

                # If we don't have fair values from ETF1, calculate from ETF2
                if not fair_values:
                    total_weight = sum(BASKET2_WEIGHTS.values())
                    weight_ratio = {
                        k: v / total_weight for k, v in BASKET2_WEIGHTS.items()
                    }

                    # Similar logic as with ETF1
                    if all(p in traderObject["fair_values"] for p in BASKET2_WEIGHTS.keys()):
                        current_total = sum(traderObject["fair_values"][p] * BASKET2_WEIGHTS[p] for p in BASKET2_WEIGHTS)
                        adjustment_factor = basket2_fair / (current_total / total_weight)

                        for product in BASKET2_WEIGHTS:
                            fair_values[product] = traderObject["fair_values"][product] * adjustment_factor
                    else:
                        component_mids = {}
                        for product in BASKET2_WEIGHTS:
                            if product in state.order_depths:
                                mid = self.get_mid(state.order_depths[product])
                                if mid is not None:
                                    component_mids[product] = mid

                        if len(component_mids) == len(BASKET2_WEIGHTS):
                            current_basket_value = sum(component_mids[p] * BASKET2_WEIGHTS[p] for p in BASKET2_WEIGHTS)
                            adjustment_factor = basket2_fair / (current_basket_value / total_weight)

                            for product in BASKET2_WEIGHTS:
                                fair_values[product] = component_mids[product] * adjustment_factor

        # If we couldn't calculate from ETFs, fall back to mid prices
        for product in set(list(BASKET_WEIGHTS.keys()) + list(BASKET2_WEIGHTS.keys())):
            if product not in fair_values and product in state.order_depths:
                mid = self.get_mid(state.order_depths[product])
                if mid is not None:
                    fair_values[product] = mid

        # Update stored fair values
        for product, value in fair_values.items():
            traderObject["fair_values"][product] = value

        return fair_values, traderObject

    def calculate_jams_djembes_ratio(self, state: TradingState, traderObject):
        """
        Calculate the current price ratio between Jams and Djembes and update history.
        Returns the current ratio and z-score.
        """
        # Initialize ratio data if not present
        if "JAMS_DJEMBES_RATIO" not in traderObject:
            traderObject["JAMS_DJEMBES_RATIO"] = {
                "ratio_history": [],
                "prev_zscore": 0,
            }

        # Get current mid prices
        jams_depth = state.order_depths.get(Product.JAMS)
        djembes_depth = state.order_depths.get(Product.DJEMBES)

        if jams_depth is None or djembes_depth is None:
            return None, None, traderObject

        jams_mid = self.get_mid(jams_depth)
        djembes_mid = self.get_mid(djembes_depth)

        if jams_mid is None or djembes_mid is None:
            return None, None, traderObject

        # Calculate ratio (Jams / Djembes)
        current_ratio = jams_mid / djembes_mid

        # Update ratio history
        traderObject["JAMS_DJEMBES_RATIO"]["ratio_history"].append(current_ratio)

        # Maintain window size
        window_size = self.params["JAMS_DJEMBES_PAIR"]["ratio_std_window"]
        if len(traderObject["JAMS_DJEMBES_RATIO"]["ratio_history"]) > window_size:
            traderObject["JAMS_DJEMBES_RATIO"]["ratio_history"].pop(0)

        # If we don't have enough history, use default values
        if len(traderObject["JAMS_DJEMBES_RATIO"]["ratio_history"]) < window_size * 0.5:
            ratio_mean = self.params["JAMS_DJEMBES_PAIR"]["default_ratio_mean"]
            ratio_std = self.params["JAMS_DJEMBES_PAIR"]["default_ratio_std"]
        else:
            # Calculate mean and std from history
            ratio_mean = np.mean(traderObject["JAMS_DJEMBES_RATIO"]["ratio_history"])
            ratio_std = np.std(traderObject["JAMS_DJEMBES_RATIO"]["ratio_history"])

            # Blend with default values for stability
            default_mean = self.params["JAMS_DJEMBES_PAIR"]["default_ratio_mean"]
            default_std = self.params["JAMS_DJEMBES_PAIR"]["default_ratio_std"]

            # Gradually increase weight of calculated values as we get more data
            data_weight = min(1.0, len(traderObject["JAMS_DJEMBES_RATIO"]["ratio_history"]) / window_size)
            ratio_mean = (ratio_mean * data_weight) + (default_mean * (1 - data_weight))
            ratio_std = (ratio_std * data_weight) + (default_std * (1 - data_weight))

        # Calculate z-score
        if ratio_std > 0:
            zscore = (current_ratio - ratio_mean) / ratio_std
        else:
            zscore = 0

        # Store current zscore
        traderObject["JAMS_DJEMBES_RATIO"]["prev_zscore"] = zscore

        return current_ratio, zscore, traderObject

    def execute_jams_djembes_mean_reversion(self, state: TradingState, traderObject, ratio, zscore):
        """
        Execute mean reversion trades between Jams and Djembes based on ratio z-score.
        """
        if ratio is None or zscore is None:
            return {}, traderObject

        result = {}

        # Get current positions
        jams_position = state.position.get(Product.JAMS, 0)
        djembes_position = state.position.get(Product.DJEMBES, 0)

        # Get parameters
        zscore_threshold = self.params["JAMS_DJEMBES_PAIR"]["zscore_threshold"]
        position_limit = self.params["JAMS_DJEMBES_PAIR"]["position_limit"]
        target_position = self.params["JAMS_DJEMBES_PAIR"]["target_position"]
        min_edge = self.params["JAMS_DJEMBES_PAIR"]["min_edge"]

        # Check if we can take new positions
        can_short_jams = jams_position > -self.LIMIT[Product.JAMS] + target_position
        can_long_jams = jams_position < self.LIMIT[Product.JAMS] - target_position
        can_short_djembes = djembes_position > -self.LIMIT[Product.DJEMBES] + target_position
        can_long_djembes = djembes_position < self.LIMIT[Product.DJEMBES] - target_position

        # Get best prices
        jams_depth = state.order_depths.get(Product.JAMS)
        djembes_depth = state.order_depths.get(Product.DJEMBES)

        if jams_depth is None or djembes_depth is None:
            return {}, traderObject

        if not jams_depth.buy_orders or not jams_depth.sell_orders or not djembes_depth.buy_orders or not djembes_depth.sell_orders:
            return {}, traderObject

        jams_best_bid = max(jams_depth.buy_orders.keys())
        jams_best_ask = min(jams_depth.sell_orders.keys())
        djembes_best_bid = max(djembes_depth.buy_orders.keys())
        djembes_best_ask = min(djembes_depth.sell_orders.keys())

        # Initialize orders
        jams_orders = []
        djembes_orders = []

        # If ratio is too high (Jams overvalued / Djembes undervalued)
        if zscore > zscore_threshold and can_short_jams and can_long_djembes:
            # Calculate available volumes
            jams_bid_volume = abs(jams_depth.buy_orders[jams_best_bid])
            djembes_ask_volume = abs(djembes_depth.sell_orders[djembes_best_ask])

            # Check if we have enough edge
            current_edge = jams_best_bid / djembes_best_ask - ratio
            if current_edge < min_edge:
                return {}, traderObject

            # Calculate trade size
            jams_capacity = min(jams_bid_volume, self.LIMIT[Product.JAMS] + jams_position, position_limit)
            djembes_capacity = min(djembes_ask_volume, self.LIMIT[Product.DJEMBES] - djembes_position, position_limit)

            # Ensure balanced positions
            if jams_capacity > 0 and djembes_capacity > 0:
                trade_size = min(target_position, jams_capacity, djembes_capacity)

                # Create orders
                jams_orders.append(Order(Product.JAMS, jams_best_bid, -trade_size))
                djembes_orders.append(Order(Product.DJEMBES, djembes_best_ask, trade_size))

        # If ratio is too low (Jams undervalued / Djembes overvalued)
        elif zscore < -zscore_threshold and can_long_jams and can_short_djembes:
            # Calculate available volumes
            jams_ask_volume = abs(jams_depth.sell_orders[jams_best_ask])
            djembes_bid_volume = abs(djembes_depth.buy_orders[djembes_best_bid])

            # Check if we have enough edge
            current_edge = ratio - jams_best_ask / djembes_best_bid
            if current_edge < min_edge:
                return {}, traderObject

            # Calculate trade size
            jams_capacity = min(jams_ask_volume, self.LIMIT[Product.JAMS] - jams_position, position_limit)
            djembes_capacity = min(djembes_bid_volume, self.LIMIT[Product.DJEMBES] + djembes_position, position_limit)

            # Ensure balanced positions
            if jams_capacity > 0 and djembes_capacity > 0:
                trade_size = min(target_position, jams_capacity, djembes_capacity)

                # Create orders
                jams_orders.append(Order(Product.JAMS, jams_best_ask, trade_size))
                djembes_orders.append(Order(Product.DJEMBES, djembes_best_bid, -trade_size))

        # Check for mean reversion - close positions
        elif abs(zscore) < 0.5:
            # If we have positions, start unwinding them
            if jams_position > 10 and djembes_position < -10:
                # We are long Jams, short Djembes
                jams_sell_size = min(abs(jams_position), jams_depth.buy_orders[jams_best_bid])
                djembes_buy_size = min(abs(djembes_position), abs(djembes_depth.sell_orders[djembes_best_ask]))

                unwind_size = min(jams_sell_size, djembes_buy_size, 10)  # Limit unwind to 10 units per step

                if unwind_size > 0:
                    jams_orders.append(Order(Product.JAMS, jams_best_bid, -unwind_size))
                    djembes_orders.append(Order(Product.DJEMBES, djembes_best_ask, unwind_size))

            elif jams_position < -10 and djembes_position > 10:
                # We are short Jams, long Djembes
                jams_buy_size = min(abs(jams_position), abs(jams_depth.sell_orders[jams_best_ask]))
                djembes_sell_size = min(abs(djembes_position), djembes_depth.buy_orders[djembes_best_bid])

                unwind_size = min(jams_buy_size, djembes_sell_size, 10)  # Limit unwind to 10 units per step

                if unwind_size > 0:
                    jams_orders.append(Order(Product.JAMS, jams_best_ask, unwind_size))
                    djembes_orders.append(Order(Product.DJEMBES, djembes_best_bid, -unwind_size))

        # Add orders to result if not empty
        if jams_orders:
            result[Product.JAMS] = jams_orders
        if djembes_orders:
            result[Product.DJEMBES] = djembes_orders

        return result, traderObject


    def compute_orders_regression(
    self,
    symbol: str,
    state: TradingState,
    acc_bid: int,
    acc_ask: int,
    LIMIT: int
):
        """
        Compute orders using a regression-based strategy

        :param symbol: Product symbol to trade
        :param state: Current trading state
        :param acc_bid: Acceptable bid price
        :param acc_ask: Acceptable ask price
        :param LIMIT: Position limit
        :return: List of orders
        """
        orders: list[Order] = []
        order_depth = state.order_depths[symbol]

        # Sort order books
        osell = collections.OrderedDict(sorted(order_depth.sell_orders.items()))
        obuy = collections.OrderedDict(sorted(order_depth.buy_orders.items(), reverse=True))

        # Helper function to extract values
        def values_extract(order_dict, buy=0):
            if len(order_dict) == 0:
                return 0, -1 if buy else float('inf')
            best_price = max(order_dict.keys()) if buy else min(order_dict.keys())
            return abs(order_dict[best_price]), best_price

        # Extract best prices and volumes
        sell_vol, best_sell_pr = values_extract(osell)
        buy_vol, best_buy_pr = values_extract(obuy, 1)

        # Get current position for this symbol
        cpos = state.position.get(symbol, 0)

        # Buy underpriced sell orders
        for ask, vol in osell.items():
            if ((ask <= acc_bid) or ((cpos < 0) and (ask == acc_bid+1))) and cpos < LIMIT:
                order_for = min(-vol, LIMIT - cpos)
                if order_for > 0:
                    orders.append(Order(symbol, ask, order_for))
                    cpos += order_for

        # Add limit buy order
        undercut_buy = best_buy_pr + 1 if best_buy_pr != -1 else acc_bid
        bid_pr = min(undercut_buy, acc_bid)

        if cpos < LIMIT:
            num = LIMIT - cpos
            orders.append(Order(symbol, bid_pr, num))
            cpos += num

        # Reset position tracking for sell orders
        cpos = state.position.get(symbol, 0)

        # Sell overpriced buy orders
        for bid, vol in obuy.items():
            if ((bid >= acc_ask) or ((cpos > 0) and (bid+1 == acc_ask))) and cpos > -LIMIT:
                order_for = max(-vol, -LIMIT-cpos)
                if order_for < 0:
                    orders.append(Order(symbol, bid, order_for))
                    cpos += order_for

        # Add limit sell order
        undercut_sell = best_sell_pr - 1 if best_sell_pr != float('inf') else acc_ask
        sell_pr = max(undercut_sell, acc_ask)

        if cpos > -LIMIT:
            num = -LIMIT-cpos
            orders.append(Order(symbol, sell_pr, num))
            cpos += num

        return orders

    def run(self, state: TradingState):
        result={}
        conversions=0

        if "MAGNIFICENT_MACARONS" not in state.order_depths:
            return result, conversions, state.traderData
            
        order_depth = state.order_depths["MAGNIFICENT_MACARONS"]
        current_position = state.position.get("MAGNIFICENT_MACARONS", 0)
        
        # 获取当前价格
        if order_depth.buy_orders and order_depth.sell_orders:
            best_bid = max(order_depth.buy_orders.keys())
            best_ask = min(order_depth.sell_orders.keys())
            mid_price = (best_bid + best_ask) / 2
            self.price_history1.append(mid_price)
        else:
            return result, conversions, state.traderData
            
        # 计算策略权重
        strategy1_weight, strategy2_weight = self.evaluate_strategy_performance()
        
        # 策略1：基本面+技术面分析
        price_score = self.calculate_price_score(state)
        ma_short = self.calculate_ma(self.price_history1, self.ma_short_window)
        ma_long = self.calculate_ma(self.price_history1, self.ma_long_window)
        
        # 策略2：市场微观结构分析
        buy_pressure, sell_pressure = self.calculate_market_pressure(order_depth)
        self.buy_pressure_history.append(buy_pressure)
        self.sell_pressure_history.append(sell_pressure)
        
        buy_flow, sell_flow = self.analyze_order_flow(order_depth)
        spread, relative_spread = self.calculate_spread_metrics(order_depth)
        self.spread_history1.append(relative_spread)
        
        imbalance = self.analyze_order_book_imbalance(order_depth)
        self.imbalance_history.append(imbalance)
        
        # 确定交易方向
        orders = []
        
        # 策略1信号
        strategy1_buy = (price_score > 0.6 and ma_short > ma_long)
        strategy1_sell = (price_score < 0.4 and ma_short < ma_long)
        
        # 策略2信号
        strategy2_buy = (sell_pressure > self.pressure_threshold and
                        relative_spread < self.spread_threshold and
                        imbalance < -PARAMS['imbalance_ratio'] and
                        sell_flow > buy_flow * PARAMS['flow_ratio'])
        
        strategy2_sell = (buy_pressure > self.pressure_threshold and
                         relative_spread < self.spread_threshold and
                         imbalance > PARAMS['imbalance_ratio'] and
                         buy_flow > sell_flow * PARAMS['flow_ratio'])
        
        # 综合两个策略的信号
        if (strategy1_buy and strategy1_weight > PARAMS['strategy_weight_threshold']) or \
           (strategy2_buy and strategy2_weight > PARAMS['strategy_weight_threshold']):
            # 买入信号
            available_buy = self.position_limit1 - current_position
            if available_buy > 0:
                buy_price = best_ask
                buy_quantity = min(available_buy, PARAMS['max_trade_quantity'])
                orders.append(Order("MAGNIFICENT_MACARONS", buy_price, buy_quantity))
                
        elif (strategy1_sell and strategy1_weight > PARAMS['strategy_weight_threshold']) or \
             (strategy2_sell and strategy2_weight > PARAMS['strategy_weight_threshold']):
            # 卖出信号
            available_sell = self.position_limit1 + current_position
            if available_sell > 0:
                sell_price = best_bid
                sell_quantity = min(available_sell, PARAMS['max_trade_quantity'])
                orders.append(Order("MAGNIFICENT_MACARONS", sell_price, -sell_quantity))
                
        # 平仓逻辑
        elif (abs(imbalance) < PARAMS['imbalance_threshold'] and
              (relative_spread > self.spread_threshold * PARAMS['spread_multiplier'] or
               abs(price_score - PARAMS['price_score_neutral']) < PARAMS['price_score_threshold'])):
            
            if current_position > 0:
                sell_price = best_bid
                sell_quantity = min(current_position, PARAMS['max_trade_quantity'])
                orders.append(Order("MAGNIFICENT_MACARONS", sell_price, -sell_quantity))
            elif current_position < 0:
                buy_price = best_ask
                buy_quantity = min(abs(current_position), PARAMS['max_trade_quantity'])
                orders.append(Order("MAGNIFICENT_MACARONS", buy_price, buy_quantity))
        
        result["MAGNIFICENT_MACARONS"] = orders

        # 获取现货价格
        spot_price = self.get_swmid(state.order_depths[Product.VOLCANIC_ROCK]) if Product.VOLCANIC_ROCK in state.order_depths else None
        if spot_price is None:
            return result, conversions, state.traderData

        # 更新价格历史
        if Product.VOLCANIC_ROCK not in self.price_history:
            self.price_history[Product.VOLCANIC_ROCK] = []
        self.price_history[Product.VOLCANIC_ROCK].append(spot_price)

        # 计算历史波动率
        historical_volatility = self.calculate_historical_volatility(self.price_history[Product.VOLCANIC_ROCK])

        # 处理每个期权合约
        for product in state.order_depths.keys():
            if "VOUCHER" not in product:
                continue

            if product not in state.order_depths:
                continue

            # 获取期权中间价
            option_price = self.get_swmid(state.order_depths[product])
            if option_price is None:
                continue
                
            # 计算到期时间
            time_to_maturity = self.calculate_time_to_maturity(product, state.timestamp)

            # 获取行权价
            strike_price = self.STRIKE_PRICES[product]

            # 计算理论价格
            theoretical_price = self.calculate_black_scholes_price(
                spot_price, strike_price, time_to_maturity, historical_volatility
            )

            # 计算价格偏差，添加保护措施
            if theoretical_price is None or theoretical_price == 0:
                price_deviation = 0.0
            else:
                price_deviation = (option_price - theoretical_price) / theoretical_price

            # 获取当前持仓
            position = state.position.get(product, 0)

            # 根据价格偏差进行交易，使用产品特定的参数
            if price_deviation > 0.001 and theoretical_price > 0:  # 最激进的阈值
                # 卖出期权
                quantity = min(self.params[product]["max_trade_volume"], self.LIMIT[product] + position)
                if quantity > 0:
                    best_bid = max(state.order_depths[product].buy_orders.keys())
                    if product not in result:
                        result[product] = []
                    result[product].append(Order(product, best_bid, -quantity))
            elif price_deviation < -0.001 and theoretical_price > 0:  # 最激进的阈值
                # 买入期权
                quantity = min(self.params[product]["max_trade_volume"], self.LIMIT[product] - position)
                if quantity > 0:
                    best_ask = min(state.order_depths[product].sell_orders.keys())
                    if product not in result:
                        result[product] = []
                    result[product].append(Order(product, best_ask, quantity))

        traderObject = {}
        if state.traderData != None and state.traderData != "":
            traderObject = jsonpickle.decode(state.traderData)


        # 判断产品在orderbook上有没有bots挂单
        if Product.RAINFOREST_RESIN in self.params and Product.RAINFOREST_RESIN in state.order_depths:
            resin_position = (
                state.position[Product.RAINFOREST_RESIN]
                if Product.RAINFOREST_RESIN in state.position
                else 0
            )
        conversions = 0

        # Initialize storage for spread history
        if Product.SPREAD not in traderObject:
            traderObject[Product.SPREAD] = {
                "spread_history": [],
                "prev_zscore": 0,
                "clear_flag": False,
                "curr_avg": 0,
            }

        if Product.SPREAD2 not in traderObject:
            traderObject[Product.SPREAD2] = {
                "spread_history": [],
                "prev_zscore": 0,
                "clear_flag": False,
                "curr_avg": 0,
            }

        # Get current positions
        basket_position = state.position.get(Product.PICNIC_BASKET1, 0)
        basket2_position = state.position.get(Product.PICNIC_BASKET2, 0)

        # Calculate fair values for all products
        fair_values, traderObject = self.calculate_fair_values(state, traderObject)
        jams_djembes_ratio, ratio_zscore, traderObject = self.calculate_jams_djembes_ratio(state, traderObject)



        # Check for arbitrage opportunities
        arb_candidates = []

        # ETF1 arb
        if Product.PICNIC_BASKET1 in state.order_depths:
            spread1_orders = self.spread_orders(
                state.order_depths,
                Product.PICNIC_BASKET1,
                basket_position,
                traderObject[Product.SPREAD],
            )
            if spread1_orders:
                arb_candidates.append(('ETF1', spread1_orders, abs(traderObject[Product.SPREAD].get("prev_zscore", 0))))

        # ETF2 arb
        if Product.PICNIC_BASKET2 in state.order_depths:
            spread2_orders = self.spread2_orders(
                state.order_depths,
                Product.PICNIC_BASKET2,
                basket2_position,
                traderObject[Product.SPREAD2],
            )
            if spread2_orders:
                arb_candidates.append(('ETF2', spread2_orders, abs(traderObject[Product.SPREAD2].get("prev_zscore", 0))))
        if jams_djembes_ratio is not None and ratio_zscore is not None:
            # Only add if the signal is strong enough
            # if abs(ratio_zscore) > self.params["JAMS_DJEMBES_PAIR"]["zscore_threshold"]:
            #     jams_djembes_orders, traderObject = self.execute_jams_djembes_mean_reversion(state, traderObject, jams_djembes_ratio, ratio_zscore)
            #     if jams_djembes_orders:
            #         arb_candidates.append(('JAMS_DJEMBES_PAIR', jams_djembes_orders, abs(ratio_zscore)))
            jams_djembes_orders, traderObject = self.execute_jams_djembes_mean_reversion(state, traderObject, jams_djembes_ratio, ratio_zscore)
            if jams_djembes_orders:
                arb_candidates.append(('JAMS_DJEMBES_PAIR', jams_djembes_orders, abs(ratio_zscore)))


        # Sort by z-score magnitude (or expected edge)
        arb_candidates.sort(key=lambda x: x[2], reverse=True)
            # Sort by z-score magnitude (or expected edge)
        arb_candidates.sort(key=lambda x: x[2], reverse=True)

        # 添加辅助函数用于合并订单
        def merge_orders(existing_orders, new_orders):
            """合并两个订单列表，避免覆盖"""
            if not existing_orders:
                return new_orders
            if not new_orders:
                return existing_orders
            return existing_orders + new_orders

        # Pick top priority arbitrage
        if arb_candidates:
            chosen_arb = arb_candidates[0]
            arb_id, arb_orders, _ = chosen_arb
            if arb_id == 'ETF1':
                for product in [Product.CROISSANTS, Product.JAMS, Product.DJEMBES, Product.PICNIC_BASKET1]:
                    if product in arb_orders:
                        result[product] = merge_orders(result.get(product, []), arb_orders[product])
            elif arb_id == 'ETF2':
                for product in [Product.CROISSANTS, Product.JAMS, Product.PICNIC_BASKET2]:
                    if product in arb_orders:
                        result[product] = merge_orders(result.get(product, []), arb_orders[product])
            elif arb_id == 'JAMS_DJEMBES_PAIR':
                for product in [Product.DJEMBES, Product.JAMS]:
                    if product in arb_orders:
                        result[product] = merge_orders(result.get(product, []), arb_orders[product])

        # Hedging for arbitrage positions
        # Only apply hedging if we're in an arbitrage position
        if arb_candidates:
            chosen_arb = arb_candidates[0]
            arb_id, _, zscore = chosen_arb

            # Track net component exposure from arb positions
            component_exposure = {
                Product.CROISSANTS: 0,
                Product.JAMS: 0,
                Product.DJEMBES: 0
            }

            # Calculate current exposures from positions
            for product in component_exposure:
                component_exposure[product] = state.position.get(product, 0)

            # Calculate ETF exposures and implied component exposure
            basket1_exposure = state.position.get(Product.PICNIC_BASKET1, 0)
            basket2_exposure = state.position.get(Product.PICNIC_BASKET2, 0)

            # Add the implied exposure from ETF1
            for product, weight in BASKET_WEIGHTS.items():
                component_exposure[product] += basket1_exposure * weight

            # Add the implied exposure from ETF2 (only affects CROISSANTS and JAMS)
            for product, weight in BASKET2_WEIGHTS.items():
                component_exposure[product] += basket2_exposure * weight

            # Now hedge the component exposure
            for product, exposure in component_exposure.items():
                # Skip if we already have orders for this product from arb
                # if product in result:
                #     continue

                # Only hedge if exposure exceeds the threshold
                hedge_threshold = self.params[product]["hedge_threshold"]
                hedge_ratio = self.params[product]["hedge_ratio"]

                if abs(exposure) > hedge_threshold:
                    position = state.position.get(product, 0)

                    # Calculate the amount to hedge based on hedge ratio
                    target_hedge_amount = int(exposure * hedge_ratio)

                    # Copy order depth to avoid modifying original
                    order_depth_copy = OrderDepth()
                    if product in state.order_depths:
                        order_depth_copy.buy_orders = dict(state.order_depths[product].buy_orders)
                        order_depth_copy.sell_orders = dict(state.order_depths[product].sell_orders)
                    else:
                        continue  # Skip if no order book available

                    orders = []

                    # If we have positive exposure, place sell orders to hedge
                    if exposure > 0:
                        if order_depth_copy.buy_orders:
                            best_bid = max(order_depth_copy.buy_orders.keys())
                            best_bid_volume = order_depth_copy.buy_orders[best_bid]
                            hedge_quantity = min(best_bid_volume, abs(target_hedge_amount))

                            if hedge_quantity > 0:
                                orders.append(Order(product, best_bid, -hedge_quantity))

                    # If we have negative exposure, place buy orders to hedge
                    elif exposure < 0:
                        if order_depth_copy.sell_orders:
                            best_ask = min(order_depth_copy.sell_orders.keys())
                            best_ask_volume = abs(order_depth_copy.sell_orders[best_ask])
                            hedge_quantity = min(best_ask_volume, abs(target_hedge_amount))

                            if hedge_quantity > 0:
                                orders.append(Order(product, best_ask, hedge_quantity))

                    # Additionally, place limit orders for any remaining hedge amount
                    remaining_hedge = abs(target_hedge_amount) - (hedge_quantity if 'hedge_quantity' in locals() else 0)

                    if remaining_hedge > 0:
                        fair_value = fair_values.get(product)

                        if fair_value is not None:
                            if exposure > 0:  # Sell orders to hedge positive exposure
                                # Place limit order at a competitive price
                                limit_price = round(fair_value + self.params[product]["default_edge"])
                                orders.append(Order(product, limit_price, -remaining_hedge))
                            else:  # Buy orders to hedge negative exposure
                                limit_price = round(fair_value - self.params[product]["default_edge"])
                                orders.append(Order(product, limit_price, remaining_hedge))

                    if orders:
                        result[product] = merge_orders(result.get(product, []), orders)

        # 判断产品在orderbook上有没有bots挂单
        if Product.RAINFOREST_RESIN in self.params and Product.RAINFOREST_RESIN in state.order_depths:
            resin_position = (
                state.position[Product.RAINFOREST_RESIN]
                if Product.RAINFOREST_RESIN in state.position
                else 0
            )
            resin_take_orders, buy_order_volume, sell_order_volume = (
                self.take_orders(
                    Product.RAINFOREST_RESIN,
                    state.order_depths[Product.RAINFOREST_RESIN],
                    self.params[Product.RAINFOREST_RESIN]["fair_value"],
                    self.params[Product.RAINFOREST_RESIN]["take_width"],
                    resin_position,
                )
            )
            resin_clear_orders, buy_order_volume, sell_order_volume = (
                self.clear_orders(
                    Product.RAINFOREST_RESIN,
                    state.order_depths[Product.RAINFOREST_RESIN],
                    self.params[Product.RAINFOREST_RESIN]["fair_value"],
                    self.params[Product.RAINFOREST_RESIN]["clear_width"],
                    resin_position,
                    buy_order_volume,
                    sell_order_volume,
                )
            )
            resin_make_orders, _, _ = self.make_orders_1(
                Product.RAINFOREST_RESIN,
                state.order_depths[Product.RAINFOREST_RESIN],
                self.params[Product.RAINFOREST_RESIN]["fair_value"],
                resin_position,
                buy_order_volume,
                sell_order_volume,
                self.params[Product.RAINFOREST_RESIN]["disregard_edge"],
                self.params[Product.RAINFOREST_RESIN]["join_edge"],
                self.params[Product.RAINFOREST_RESIN]["default_edge"],
                True,  # manage position = True
                self.params[Product.RAINFOREST_RESIN]["soft_position_limit"],
            )
            resin_orders = resin_take_orders + resin_clear_orders + resin_make_orders
            result[Product.RAINFOREST_RESIN] = merge_orders(
                result.get(Product.RAINFOREST_RESIN, []),
                resin_orders
            )

        if Product.KELP in self.params and Product.KELP in state.order_depths:
            kelp_position = (
                state.position[Product.KELP]
                if Product.KELP in state.position
                else 0
            )
            kelp_fair_value = self.kelp_fair_value(
                state.order_depths[Product.KELP], traderObject
            )
            kelp_take_orders, buy_order_volume, sell_order_volume = (
                self.take_orders(
                    Product.KELP,
                    state.order_depths[Product.KELP],
                    kelp_fair_value,
                    self.params[Product.KELP]["take_width"],
                    kelp_position,
                    self.params[Product.KELP]["prevent_adverse"],
                    self.params[Product.KELP]["adverse_volume"],
                )
            )
            kelp_clear_orders, buy_order_volume, sell_order_volume = (
                self.clear_orders(
                    Product.KELP,
                    state.order_depths[Product.KELP],
                    kelp_fair_value,
                    self.params[Product.KELP]["clear_width"],
                    kelp_position,
                    buy_order_volume,
                    sell_order_volume,
                )
            )
            kelp_make_orders, _, _ = self.make_orders_2(
                Product.KELP,
                self.params[Product.KELP]["adverse_volume"],
                state.order_depths[Product.KELP],
                kelp_position,
                buy_order_volume,
                sell_order_volume
            )
            kelp_orders = kelp_take_orders + kelp_clear_orders + kelp_make_orders
            result[Product.KELP] = merge_orders(
                result.get(Product.KELP, []),
                kelp_orders
            )

        if Product.SQUID_INK in self.params and Product.SQUID_INK in state.order_depths:
            squid_position = (
                state.position[Product.SQUID_INK]
                if Product.SQUID_INK in state.position
                else 0
            )

            # 保留对 SQUID_INK 的波动率策略应用
            squid_volatility_orders = self.volatility_based_trading(
                Product.SQUID_INK,
                state.order_depths[Product.SQUID_INK],
                squid_position,
                traderObject,
                self.params[Product.SQUID_INK]["window_size"],
                self.params[Product.SQUID_INK]["std_multiplier"],
            )

            result[Product.SQUID_INK] = merge_orders(
                result.get(Product.SQUID_INK, []),
                squid_volatility_orders
            )

        conversions = 1

        # Encode trader data for the next round
        traderData = jsonpickle.encode(traderObject)

        return result, conversions, traderData
