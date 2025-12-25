# 原始数据 (金币数, 居民数)
original_containers = [
    (80, 6),
    (50, 4),
    (83, 7),
    (31, 2),
    (60, 4),
    (89, 8),
    (10, 1),
    (37, 3),
    (70, 4),
    (90, 10),
    (17, 1),
    (48, 3),
    (73, 4),
    (100, 15),
    (20, 2),
    (41, 3),
    (79, 5),
    (23, 2),
    (47, 3),
    (30, 2)
]

# 处理数据：金币数×10000，并按金币数降序排序
modified_containers = sorted(
    [(n * 10000, i) for n, i in original_containers],
    key=lambda x: -x[0]
)

# 计算总金币数和总居民数
total_coins = sum(n for n, i in modified_containers)
total_inhabitants = sum(i for n, i in modified_containers)

# 计算均衡常数 C
C = total_coins / (100 + total_inhabitants)

# 计算玩家分布
player_distribution = [(n / C - i) for n, i in modified_containers]

# 生成排名数据
sorted_players = sorted(enumerate(player_distribution), key=lambda x: -x[1])
player_ranks = {idx: rank + 1 for rank, (idx, _) in enumerate(sorted_players)}

zero_player_yield = [(n / i) for n, i in modified_containers]
sorted_zero_yield = sorted(enumerate(zero_player_yield), key=lambda x: -x[1])
zero_yield_ranks = {idx: rank + 1 for rank, (idx, _) in enumerate(sorted_zero_yield)}

# 打印结果
print(" 集装箱  |    金币数    |  居民数 |均衡选择比例 |均衡比例排名|  仅居民收益  | 仅居民排名| 排名差值 | 均衡收益")
print("-" * 105)
for idx in range(len(modified_containers)):
    n, inh = modified_containers[idx]
    equil_players = player_distribution[idx]
    equil_yield = n / (inh + equil_players)
    
    # 计算排名差值
    rank_diff = player_ranks[idx] - zero_yield_ranks[idx]

    print(
        f"集装箱{idx + 1:2} | {n // 10000:9}万   | {inh:6} | {equil_players:8.2f}% | {player_ranks[idx]:^8}| "
        f"{n / inh:10.0f} | {zero_yield_ranks[idx]:^7} | {rank_diff:^8} | {equil_yield:.2f}"
    )
