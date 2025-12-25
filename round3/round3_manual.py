import numpy as np
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = ['SimHei'] 

# 定义第一个公式
def func1(x):
    return ((x - 249) * (320 - k)**3) / (320 - x) ** 2

# 定义第二个公式
def func2(x):
    return (320 - x) * (x - 249)

# 计算每个k的最大值和对应的x
def calculate_max(k):
    # 生成1000个x的值
    x_values = np.linspace(250, 320, 1000)
    y_values = []

    # 根据x是否小于k来选择公式
    for x in x_values:
        if x < k:
            y_values.append(func1(x))  # 使用第一个公式
        else:
            y_values.append(func2(x))  # 使用第二个公式

    # 找到最大值及其对应的x
    max_value = np.max(y_values)
    max_x = x_values[np.argmax(y_values)]
    
    return x_values, y_values, max_x, max_value

# 遍历k从285到320，计算最大值
k_values = np.arange(250, 320)
max_x_values = []
max_values = []

# 为每个k绘制曲线
plt.figure(figsize=(12, 6))

for k in k_values:
    x_values, y_values, max_x, max_value = calculate_max(k)
    max_x_values.append(max_x)
    max_values.append(max_value)
    
    # 绘制每个k的x和收益曲线
    plt.plot(x_values, y_values, label=f'k = {k}')

# 设置图例、标签、标题
plt.xlabel('x')
plt.ylabel('收益')
plt.title('每个k值下的x与收益的曲线')
plt.legend(title='k值', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.grid(True)

# 显示图形
plt.tight_layout()
plt.show()

# 输出每个k的最大值和最大值的x
for k, max_x, max_value in zip(k_values, max_x_values, max_values):
    print(f'k = {k}: 最大值 = {max_value}, 最大值的 x = {max_x}')
