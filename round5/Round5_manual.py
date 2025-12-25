import numpy as np
import matplotlib.pyplot as plt

# 您的数据
x = np.array(list(range(1, 51)))  # 仓位百分比
y = np.array([
    1.20, 3.60, 6.00, 8.40, 10.80, 13.20, 15.60, 18.00, 20.40, 22.80,
    25.20, 27.60, 30.00, 32.40, 34.80, 37.20, 39.60, 42.00, 44.40, 46.80,
    49.19, 51.61, 54.00, 56.40, 58.80, 61.20, 63.60, 66.00, 68.40, 70.80,
    73.20, 75.60, 78.00, 80.40, 82.79, 85.21, 87.60, 90.00, 92.40, 94.80,
    97.19, 99.60, 102.00, 104.41, 106.80, 109.20, 111.60, 114.00, 116.40,
    118.80
])  # 涨跌幅百分比

# 线性拟合
coefficients = np.polyfit(x, y, 1)
slope, intercept = coefficients

# 创建图形
plt.figure(figsize=(10, 6))

# 绘制数据点
plt.plot(x, y, 'o', label='Data Points')

# 绘制拟合直线
plt.plot(x, slope * x + intercept, 'r', label=f'Fit Line: y = {slope:.2f}x + {intercept:.2f}')

# 添加标题和标签
plt.title('Linear Fit to Percentage Increase by Position Percentage')
plt.xlabel('Position Percentage')
plt.ylabel('Percentage Increase')

# 显示图例
plt.legend()

# 显示网格
plt.grid(True)

# 显示图形
plt.show()

# 打印拟合公式
print(f'The linear fit equation is: y = {slope:.2f}x + {intercept:.2f}')
