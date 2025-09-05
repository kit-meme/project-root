import copy
import numpy as np
import random
from . import utils
from .vehicle import Vehicle
from .cablereel import CableReel



def set_random_seed(seed=None):
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)


def init(nums,seed=None):
    """生成电缆盘序列"""
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)
    reels = []
    temp = 0
    for t in range(len(nums)):
        for k in range(nums[t]):
            reels.append(CableReel(temp + k, t + 1))
        temp += nums[t]
    reel_ids = [reel.id for reel in reels]
    np.random.shuffle(reel_ids)
    return list(reel_ids), reels


def pack(sequence, rs, vs_c=None,seed=None):
    """装车优化版：优先使用现有车辆，无法装载时才创建新车"""

    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)
    # 初始化
    used_vs = []
    v_id = len(rs)
    v = Vehicle(v_id, vs_c[0] if vs_c else np.random.randint(1, 7))
    v_id += 1
    used_vs.append(v)
    sequence = sorted(sequence, key=lambda x: rs[x].r1, reverse=True)
    sequence_copy = copy.deepcopy(sequence)
    remaining_reels = []  # 记录暂时无法装载的电缆盘
    # 开始装车
    while sequence:
        for id in list(sequence):
            loaded = False
            reel = rs[id]
            # 尝试当前车辆
            if v.can_load(reel):
                sequence.remove(id)  # 从待装载列表中移除
                continue
            # 尝试其他已创建的车辆
            for used_v in used_vs:
                if used_v != v and used_v.can_load(reel):
                    sequence.remove(id)
                    loaded = True
                    break
            if not loaded:
                remaining_reels.append(id)
        # 存在无法装载即创建新车
        if remaining_reels:
            a = np.array([rs[id].r1 for id in remaining_reels])
            b = np.sum(a >= 1250)
            c = np.sum(a >= 1400)
            k = [1,2,5,6] if c / a.size > 0.5 else [1,2,3,5,6] if b / a.size > 0.5 else [1,2,3,4,5,6]
            v = Vehicle(v_id, vs_c[v_id - len(rs)] if vs_c and len(vs_c) > v_id - len(rs) else np.random.choice(k))
            v_id += 1
            used_vs.append(v)
            # 尝试用新车进入下一轮
            sequence = remaining_reels
            remaining_reels = []
        elif not remaining_reels:
            break  # 所有电缆盘已装载

    # 构建包含车辆分隔符的ID序列
    result_ids = []
    for v in used_vs:
        for id in sequence_copy:
            if any(reel.id == id for reel in v.all_reels):
                result_ids.append(id)
        result_ids.append(v.id)
    return np.array(result_ids), used_vs


def get_fitness(ind):
    """计算适应度：价格的倒数"""
    price = 0
    for id in ind['ids']:
        if id >= len(ind['cablereels']):
            for vehicle in ind['vehicles']:
                if id == vehicle.id:
                    price += vehicle.cost
                    break
    return 1 / price


def selection(inds):
    """轮盘赌选择"""
    total_fitness = sum(ind['fitness'] for ind in inds)
    probabilities = [ind['fitness'] / total_fitness for ind in inds]

    selected_inds = []
    for _ in range(len(inds)):
        r = np.random.random()
        cumulative_prob = 0
        for t, prob in enumerate(probabilities):
            cumulative_prob += prob
            if r <= cumulative_prob:
                selected_inds.append(copy.deepcopy(inds[t]))
                break
    return selected_inds


def crossover(p1, p2):
    """交叉操作"""
    c1 = copy.deepcopy(p1)
    c2 = copy.deepcopy(p2)
    # 获取电缆盘ID部分(小于len(cablereels)的ID)
    p1_ids = [id for id in p1['ids'] if id < len(p1['cablereels'])]
    p2_ids = [id for id in p2['ids'] if id < len(p2['cablereels'])]
    # 随机选择交叉点
    size = min(len(p1_ids), len(p2_ids))
    cx1 = np.random.randint(0, size)
    cx2 = np.random.randint(cx1, size)
    """执行顺序交叉
    def ox(p1, p2, cx1, cx2):
        child = p1.copy()
        segment = p2[cx1:cx2]
        # 保留p1中不在segment中的元素
        temp = [item for item in p1 if item not in segment]
        # 将segment插入到child中
        child[cx1:cx2] = segment
        # 填充剩余部分
        for i in range(len(child)):
            if i < cx1 or i >= cx2:
                child[i] = temp.pop(0)
        return child"""

    def ox(p_1, p_2, cx_1, cx_2):
        """改进的顺序交叉(OX) - 从交叉点后开始填充"""
        child = [None] * len(p_1)
        # 复制p_2的交叉段到child
        child[cx_1:cx_2] = p_2[cx_1:cx_2]
        # 确定填充起始位置(交叉段之后)
        fill_pos = cx_2 % len(p_1)
        # 遍历p_1中不在交叉段的元素，从fill_pos开始填充
        for item in p_1:
            if item not in child[cx_1:cx_2]:
                # 找到下一个空位
                while child[fill_pos] is not None:
                    fill_pos = (fill_pos + 1) % len(p_1)
                child[fill_pos] = item
        return child

    c1_ids = ox(p1_ids, p2_ids, cx1, cx2)
    c2_ids = ox(p2_ids, p1_ids, cx1, cx2)
    # 重新生成车辆分配
    # c1['ids'], c1['vehicles'] = pack(c1_ids, p1['cablereels'], [v.category for v in p1['vehicles']])
    c1['ids'], c1['vehicles'] = pack(c1_ids, p1['cablereels'])
    # c2['ids'], c2['vehicles'] = pack(c2_ids, p2['cablereels'], [v.category for v in p2['vehicles']])
    c2['ids'], c2['vehicles'] = pack(c2_ids, p2['cablereels'])
    # print(child1['ids'], child2['ids'])
    return c1, c2


def mutation(ind):
    """变异操作"""
    mutated = copy.deepcopy(ind)
    # 获取电缆盘ID部分
    reel_ids = [id for id in mutated['ids'] if id < len(mutated['cablereels'])]
    # 随机选择变异方式
    # mutation_type = np.random.choice(['swap', 'inversion', 'shuffle', 'resample_vehicle'])
    mutation_type = np.random.choice(['swap', 'inversion', 'shuffle'])
    if mutation_type == 'swap':
        # 交换两个随机位置的电缆盘
        if len(reel_ids) >= 2:
            a, b = np.random.choice(len(reel_ids), 2, replace=False)
            reel_ids[a], reel_ids[b] = reel_ids[b], reel_ids[a]
    elif mutation_type == 'inversion':
        # 反转随机子序列
        if len(reel_ids) >= 2:
            a, b = sorted(np.random.choice(len(reel_ids), 2, replace=False))
            reel_ids[a:b] = reel_ids[a:b][::-1]
    elif mutation_type == 'shuffle':
        # 随机打乱部分序列
        if len(reel_ids) >= 2:
            a, b = sorted(np.random.choice(len(reel_ids), 2, replace=False))
            np.random.shuffle(reel_ids[a:b])
    elif mutation_type == 'resample_vehicle':
        # 随机改变一辆车的类型
        if len(mutated['vehicles']) > 0:
            v_id = np.random.randint(0, len(mutated['vehicles']))
            mutated['vehicles'][v_id].category = np.random.randint(1, 7)
            mutated['vehicles'][v_id].__init__(mutated['vehicles'][v_id].id, mutated['vehicles'][v_id].category)
    # 重新打包
    # mutated['ids'], mutated['vehicles'] = pack(reel_ids, mutated['cablereels'], [v.category for v in mutated['vehicles']])
    mutated['ids'], mutated['vehicles'] = pack(reel_ids, mutated['cablereels'])
    return mutated

def run_genetic_algorithm(nums,
                          seed=42,
                          population_size=50,
                          generations=50,
                          crossover_rate=0.9,
                          mutation_rate=0.1):
    """完整遗传算法入口：给定每种盘具数量 nums，返回最优解。"""
    set_random_seed(seed)

    # 1. 初始化种群
    population = []
    for _ in range(population_size):
        ids, cablereels = init(nums)              # 已用全局 seed
        # 可以在这里再打乱一次以丰富多样性
        ids = list(np.random.permutation(ids))
        ids, vehicles = pack(ids, cablereels)     # 同样用全局 seed
        fitness = get_fitness({
            'ids': ids,
            'cablereels': cablereels,
            'vehicles': vehicles
        })
        population.append({
            'ids': ids,
            'cablereels': cablereels,
            'vehicles': vehicles,
            'fitness': fitness
        })

    # 2. 迭代进化
    for gen in range(generations):
        selected = selection(population)
        offspring = []
        # 交叉
        for i in range(0, len(selected), 2):
            if i + 1 < len(selected) and np.random.rand() < crossover_rate:
                c1, c2 = crossover(selected[i], selected[i+1])
                offspring.extend([c1, c2])
            else:
                offspring.append(selected[i])
        # 变异
        for i in range(len(offspring)):
            if np.random.rand() < mutation_rate:
                offspring[i] = mutation(offspring[i])
        # 计算适应度
        for ind in offspring:
            ind['fitness'] = get_fitness(ind)
        # 精英保留
        population.sort(key=lambda x: x['fitness'], reverse=True)
        offspring.sort(key=lambda x: x['fitness'], reverse=True)
        if population and offspring and population[0]['fitness'] > offspring[0]['fitness']:
            offspring[-1] = copy.deepcopy(population[0])
        population = offspring

    # 3. 返回最优个体
    best = max(population, key=lambda x: x['fitness'])
    return {
        'ids': best['ids'],
        'cablereels': best['cablereels'],
        'vehicles': best['vehicles'],
        'fitness': best['fitness'],
        'total_cost': round(1 / best['fitness'], 2)
    }

# 保留原来脚本入口，供命令行测试
if __name__ == '__main__':
    n = [12,12,12,12,3,3,3,3,3,3]
    res = run_genetic_algorithm(n, seed=42)
    print("Best cost:", res['total_cost'])
    print("Vehicle types:", [v.category for v in res['vehicles']])
    print("Order:", res['ids'])
