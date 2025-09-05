import os
import math
import matplotlib
matplotlib.use('Agg')  # 使用非交互后端
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from .cablereel import CableReel


def calculate_cross_length(reel1, reel2):
    """计算两圆心之间水平投影的长度"""
    flag = 1 if reel1.l1 < reel2.l2 else 0 if reel1.l2 > reel2.l1 else 1 if reel1.r1 - reel1.r2 > reel2.r1 - reel2.r2 else 0
    # reel1抵住reel2
    if flag:
        return math.sqrt((reel1.r1 + reel2.r2) ** 2 - (reel1.r1 - reel2.r1) ** 2)
    # reel2抵住reel1
    else:
        return math.sqrt((reel1.r2 + reel2.r1) ** 2 - (reel1.r1 - reel2.r1) ** 2)


def calculate_head_tail_cross_length(delta_h,reel1,reel2):
    flag = 1 if reel1.l1 < reel2.l2 else 0 if reel1.l2 > reel2.l1 else 1 if reel1.r1 - reel1.r2 > reel2.r1 - reel2.r2 else 0
    if flag:
        return math.sqrt((reel1.r1+reel2.r2) ** 2 - (delta_h+reel1.r1-reel2.r1) ** 2)
    else:
        return math.sqrt((reel1.r2 + reel2.r1) ** 2 - (delta_h + reel1.r1 - reel2.r1) ** 2)


def calculate_stack_height(b1, b2, reel):
    # 给定的b1在b2的左侧
    # flag = 1 if b1.l1 < b2.l2 else 0 if b1.l2 > b2.l1 else 1 if b1.r1 - b1.r2 > b2.r1 - b2.r2 else 0  # 1表示b1抵住b2,0表示b2抵住b1
    flag = 1 if b1.r1<b2.r1 else 0
    if flag:
        c = abs(b1.r1 - b2.r1)
        x = math.sqrt((b1.r1 + b2.r2) ** 2 - (b2.r1 - b1.r1) ** 2)
        k = (reel.r1 + b1.r2) ** 2 - (reel.r1 + b2.r2) ** 2 + c ** 2 + x ** 2
        y = ((k * x) - abs(c) * math.sqrt(((x ** 2 + c ** 2) * ((reel.r1 + b1.r2) ** 2)) * 4 - k ** 2)) / (2 * (x ** 2 + c ** 2))
        return math.sqrt((reel.r1 + b2.r2) ** 2 - (x - y) ** 2) + b2.r1 + reel.r1
    else:
        c = abs(b1.r1 - b2.r1)
        x = math.sqrt((b2.r1 + b1.r2) ** 2 - (b1.r1 - b2.r1) ** 2)
        k = (reel.r1 + b2.r2) ** 2 - (reel.r1 + b1.r2) ** 2 + c ** 2 + x ** 2
        y = ((k * x) - abs(c) * math.sqrt(((x ** 2 + c ** 2) * ((reel.r1 + b2.r2) ** 2)) * 4 - k ** 2)) / (2 * (x ** 2 + c ** 2))
        return math.sqrt((reel.r1 + b1.r2) ** 2 - (x - y) ** 2) + b1.r1 + reel.r1


def calculate_stack_x(b1, b2, reel, isL):
    # 给定的b1在b2的左侧,返回值是上圆圆心到抵圆的圆心投影水平距离
    # flag = 1 if b1.l1 < b2.l2 else 0 if b1.l2 > b2.l1 else 1 if b1.r1 - b1.r2 > b2.r1 - b2.r2 else 0  # 1表示b1抵住b2,0表示b2抵住b1
    flag = 1 if b1.r1 < b2.r1 else 0
    if flag:
        c = abs(b1.r1 - b2.r1)
        x = math.sqrt((b1.r1 + b2.r2) ** 2 - (b2.r1 - b1.r1) ** 2)
        k = (reel.r1 + b1.r2) ** 2 - (reel.r1 + b2.r2) ** 2 + c ** 2 + x ** 2
        y = ((k * x) - abs(c) * math.sqrt(((x ** 2 + c ** 2) * ((reel.r1 + b1.r2) ** 2)) * 4 - k ** 2)) / (2 * (x ** 2 + c ** 2))
        # 根据左右返回上圆心到左/右圆心水平投影
        if isL:
            return y
        else:
            return x - y
    else:
        c = abs(b1.r1 - b2.r1)
        x = math.sqrt((b2.r1 + b1.r2) ** 2 - (b1.r1 - b2.r1) ** 2)
        k = (reel.r1 + b2.r2) ** 2 - (reel.r1 + b1.r2) ** 2 + c ** 2 + x ** 2
        y = ((k * x) - abs(c) * math.sqrt(((x ** 2 + c ** 2) * ((reel.r1 + b2.r2) ** 2)) * 4 - k ** 2)) / (2 * (x ** 2 + c ** 2))
        if isL:
            return x - y
        else:
            return y


"""def draw_vehicle_with_reels(vehicle, save_svg=True):
    # 清理之前的图形
    plt.close('all')

    # 创建图形
    fig, (ax_red, ax_green) = plt.subplots(2, 1, figsize=(30, 15))

    # 公用绘图函数
    def draw_vehicle(ax):
        max_height = max(vehicle.head_height, vehicle.tail_height) if not vehicle.isFlat else vehicle.height
        if vehicle.isFlat:
            vertices = [[0, 0], [vehicle.length, 0],
                        [vehicle.length, vehicle.height], [0, vehicle.height]]
            ax.fill(*zip(*vertices), color='lightblue', alpha=0.7, edgecolor='black', linewidth=2)
        else:
            head_bottom = max_height - vehicle.head_height
            head_vertices = [[0, head_bottom], [vehicle.head_length, head_bottom],
                             [vehicle.head_length, max_height], [0, max_height]]
            tail_bottom = max_height - vehicle.tail_height
            tail_vertices = [[vehicle.head_length, tail_bottom],
                             [vehicle.head_length + vehicle.tail_length, tail_bottom],
                             [vehicle.head_length + vehicle.tail_length, max_height],
                             [vehicle.head_length, max_height]]
            ax.fill(*zip(*head_vertices), color='lightblue', alpha=0.7, edgecolor='black', linewidth=2)
            ax.fill(*zip(*tail_vertices), color='lightblue', alpha=0.7, edgecolor='black', linewidth=2)
            ax.plot([vehicle.head_length, vehicle.head_length], [tail_bottom, max_height],
                    color='lightblue', linewidth=2)

        ax.set_xlabel('Length (mm)')
        ax.set_ylabel('Height (mm)')
        ax.grid(True)
        ax.set_aspect('equal')
        ax.set_xlim(0, (vehicle.length if vehicle.isFlat else (vehicle.head_length + vehicle.tail_length)) * 1.1)
        ax.set_ylim(0, max_height * 1.1)

    # 绘制车厢背景
    draw_vehicle(ax_red)
    draw_vehicle(ax_green)
    ax_red.set_title(f'Vehicle {vehicle.id} - Red Reels (Status 0)')
    ax_green.set_title(f'Vehicle {vehicle.id} - Green Reels (Status 1)')

    # 绘制电缆盘
    status_style = {
        0: {'color': 'red', 'outer_width': 4, 'inner_width': 2},
        1: {'color': 'green', 'outer_width': 4, 'inner_width': 2},
    }

    for reel_id, (x, y, status, category) in vehicle.sites.items():
        if status not in status_style:
            continue

        reel = next((r for r in vehicle.all_reels if r.id == reel_id), None)
        if not reel:
            continue

        target_ax = ax_red if status == 0 else ax_green
        style = status_style[status]

        # 绘制电缆盘
        target_ax.add_patch(patches.Circle(
            (x, y), reel.r1, fill=False, edgecolor=style['color'], linewidth=style['outer_width']))
        target_ax.add_patch(patches.Circle(
            (x, y), reel.r2, fill=False, edgecolor=style['color'], linewidth=style['inner_width'], linestyle='--'))

        target_ax.text(x, y, f'ID:{reel_id}\nT:{category}\nS:{status}',
                       ha='center', va='center', fontsize=8,
                       bbox=dict(facecolor='white', alpha=0.7, edgecolor='none'))

    plt.tight_layout()

    if save_svg:
        os.makedirs('result', exist_ok=True)
        filename = f"result/vehicle_{vehicle.id}_category_{vehicle.category}.svg"
        plt.savefig(filename, format='svg', bbox_inches='tight')
        plt.close(fig)
        print(f"Saved to {filename}")
    else:
        plt.show()
        plt.close(fig)"""


def draw_vehicle_with_reels(vehicle, save_svg=True):
    # 清理之前的图形
    plt.close('all')

    # 创建图形
    fig, (ax_red, ax_green) = plt.subplots(2, 1, figsize=(30, 15))

    # 公用绘图函数
    def draw_vehicle(ax):
        max_height = max(vehicle.head_height, vehicle.tail_height) if not vehicle.isFlat else vehicle.height
        if vehicle.isFlat:
            vertices = [[0, 0], [vehicle.length, 0],
                        [vehicle.length, vehicle.height], [0, vehicle.height]]
            ax.fill(*zip(*vertices), color='lightblue', alpha=0.7, edgecolor='black', linewidth=2)
        else:
            head_bottom = max_height - vehicle.head_height
            head_vertices = [[0, head_bottom], [vehicle.head_length, head_bottom],
                             [vehicle.head_length, max_height], [0, max_height]]
            tail_bottom = max_height - vehicle.tail_height
            tail_vertices = [[vehicle.head_length, tail_bottom],
                             [vehicle.head_length + vehicle.tail_length, tail_bottom],
                             [vehicle.head_length + vehicle.tail_length, max_height],
                             [vehicle.head_length, max_height]]
            ax.fill(*zip(*head_vertices), color='lightblue', alpha=0.7, edgecolor='black', linewidth=2)
            ax.fill(*zip(*tail_vertices), color='lightblue', alpha=0.7, edgecolor='black', linewidth=2)
            ax.plot([vehicle.head_length, vehicle.head_length], [tail_bottom, max_height],
                    color='lightblue', linewidth=2)

        ax.set_xlabel('Length (mm)')
        ax.set_ylabel('Height (mm)')
        ax.grid(True)
        ax.set_aspect('equal')
        ax.set_xlim(0, (vehicle.length if vehicle.isFlat else (vehicle.head_length + vehicle.tail_length)) * 1.1)
        ax.set_ylim(0, max_height * 1.1)

    # 绘制车厢背景
    draw_vehicle(ax_red)
    draw_vehicle(ax_green)
    ax_red.set_title(f'Vehicle {vehicle.id} - Red Reels (Status 0)')
    ax_green.set_title(f'Vehicle {vehicle.id} - Green Reels (Status 1)')

    # 绘制电缆盘
    status_style = {
        0: {'color': 'red', 'outer_width': 4, 'inner_width': 2},
        1: {'color': 'green', 'outer_width': 4, 'inner_width': 2},
    }

    for reel_id, (x, y, is_revolved, status, category) in vehicle.sites.items():
        if status not in status_style:
            continue

        reel = next((r for r in vehicle.all_reels if r.id == reel_id), None)
        if not reel:
            continue

        target_ax = ax_red if status == 0 else ax_green
        style = status_style[status]

        if not is_revolved:
            # 绘制未旋转的电缆盘（圆形）
            target_ax.add_patch(patches.Circle(
                (x, y), reel.r1, fill=False, edgecolor=style['color'], linewidth=style['outer_width']))
            target_ax.add_patch(patches.Circle(
                (x, y), reel.r2, fill=False, edgecolor=style['color'], linewidth=style['inner_width'], linestyle='--'))
        else:
            # 绘制旋转的电缆盘（H形）
            half_l1 = reel.l1 / 2
            r1 = reel.r1

            # 绘制H形的三条线
            # 左侧垂直线
            target_ax.plot([x - half_l1, x - half_l1], [y - r1, y + r1],
                           color=style['color'], linewidth=style['outer_width'])
            # 右侧垂直线
            target_ax.plot([x + half_l1, x + half_l1], [y - r1, y + r1],
                           color=style['color'], linewidth=style['outer_width'])
            # 中间水平线
            target_ax.plot([x - half_l1, x + half_l1], [y, y],
                           color=style['color'], linewidth=style['outer_width'])

            # 绘制内圈（虚线）
            half_l2 = reel.l2 / 2
            r2 = reel.r2
            # 左侧垂直线
            target_ax.plot([x - half_l2, x - half_l2], [y - r2, y + r2],
                           color=style['color'], linewidth=style['inner_width'], linestyle='--')
            # 右侧垂直线
            target_ax.plot([x + half_l2, x + half_l2], [y - r2, y + r2],
                           color=style['color'], linewidth=style['inner_width'], linestyle='--')
            # 中间水平线
            target_ax.plot([x - half_l2, x + half_l2], [y, y],
                           color=style['color'], linewidth=style['inner_width'], linestyle='--')

        target_ax.text(x, y, f'ID:{reel_id}\nT:{category}\nS:{status}',
                       ha='center', va='center', fontsize=8,
                       bbox=dict(facecolor='white', alpha=0.7, edgecolor='none'))

    plt.tight_layout()

    if save_svg:
        os.makedirs('result', exist_ok=True)
        filename = f"result/vehicle_{vehicle.id}_category_{vehicle.category}.svg"
        plt.savefig(filename, format='svg', bbox_inches='tight')
        plt.close(fig)
        print(f"Saved to {filename}")
    else:
        plt.show()
        plt.close(fig)


if __name__ == '__main__':
    b1 = CableReel(1, 5)
    b2 = CableReel(1, 2)
    b3 = CableReel(1, 1)
    result = calculate_stack_height(b1, b2, b3)
    print(result)
    b1 = CableReel(1, 5)
    b2 = CableReel(1, 1)
    b3 = CableReel(1, 1)
    result = calculate_stack_x(b1, b2, b3, 0)
    print(result)
