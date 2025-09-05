import math
from . import utils
from .piecewise import PiecewiseFunction


class Vehicle:
    def __init__(self, id, category):
        self.id = id
        self.category = category
        self.used_width = PiecewiseFunction()
        self.init_vehicle_params()
        self.all_reels = []
        self.sites = {}

    def init_vehicle_params(self):
        if self.category == 1:
            self.isFlat = True
            self.length = 4200
            self.width = 2100
            self.height = 2800
            self.cost = 1000
            self.reels = []
            self.lengths = []
            self.isStacked = []
            self.isStacked2 = []
            self.xs = []
            self.n_floor = 0
            self.second_sites = {}
            self.used_width.add_interval(0, self.length, 0)
        elif self.category == 2:
            self.isFlat = True
            self.length = 6800
            self.width = 2450
            self.height = 2800
            self.cost = 1200
            self.reels = []
            self.lengths = []
            self.isStacked = []
            self.isStacked2 = []
            self.xs = []
            self.n_floor = 0
            self.second_sites = {}
            self.used_width.add_interval(0, self.length, 0)
        elif self.category == 3:
            self.isFlat = True
            self.length = 9600
            self.width = 2450
            self.height = 2700
            self.cost = 1600
            self.reels = []
            self.lengths = []
            self.isStacked = []
            self.isStacked2 = []
            self.xs = []
            self.n_floor = 0
            self.second_sites = {}
            self.used_width.add_interval(0, self.length, 0)
        elif self.category == 4:
            self.isFlat = True
            self.length = 13000
            self.width = 2450
            self.height = 2500
            self.cost = 2000
            self.reels = []
            self.lengths = []
            self.isStacked = []
            self.isStacked2 = []
            self.xs = []
            self.n_floor = 0
            self.second_sites = {}
            self.used_width.add_interval(0, self.length, 0)
        elif self.category == 5:
            self.isFlat = False
            self.width = 3000
            self.head_length = 3600
            self.head_height = 2300
            self.tail_length = 9800
            self.tail_height = 2800
            self.cost = 2000
            self.l_reels = []
            self.r_reels = []
            self.l_lengths = []
            self.r_lengths = []
            self.l_isStacked = []
            self.l_isStacked2 = []
            self.r_isStacked = []
            self.r_isStacked2 = []
            self.l_xs = []
            self.r_xs = []
            self.n_head = 0
            self.n_tail = 0
            self.l_second_sites = {}
            self.r_second_sites = {}
            self.used_width.add_interval(0, self.head_length + self.tail_length, 0)
        elif self.category == 6:
            self.isFlat = False
            self.width = 3000
            self.head_length = 4200
            self.head_height = 2400
            self.tail_length = 13500
            self.tail_height = 2800
            self.cost = 2200
            self.l_reels = []
            self.r_reels = []
            self.l_lengths = []
            self.r_lengths = []
            self.l_isStacked = []
            self.l_isStacked2 = []
            self.r_isStacked = []
            self.r_isStacked2 = []
            self.l_xs = []
            self.r_xs = []
            self.n_head = 0
            self.n_tail = 0
            self.l_second_sites = {}
            self.r_second_sites = {}
            self.used_width.add_interval(0, self.head_length + self.tail_length, 0)
        else:
            print("车辆类型错误")

    def can_load(self, reel):
        reel.isRevolved = 0
        if self.isFlat:
            return self.can_load_flat(reel)
        else:
            return self.can_load_non_flat(reel)

    def can_load_flat(self, reel):
        if reel.l1 > self.width or 2 * reel.r1 > self.height:
            return False
        # 第一层(左右两侧)
        if self.can_load_flat_first(reel):
            return True
        if reel.isStackable and self.n_floor > 1:
            # 第二层(左右两侧)
            if self.can_load_flat_second(reel):
                return True
        return False

    def can_load_non_flat(self, reel):
        if reel.l1 > self.width or 2 * reel.r1 > self.tail_height:
            return False
        # 第一层
        if self.can_load_non_flat_first(reel):
            return True
        if reel.isStackable and (self.n_head > 1 or self.n_tail > 1):
            # 第二层
            if self.can_load_non_flat_second(reel):
                return True
        return False

    def get_side_x(self, reel):
        self.xs = sorted(self.xs, key=lambda a: a[0])
        obligate = 120 if (reel.l1 - reel.l2) / 2 < 150 else 150
        if len(self.xs) == 0:
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, 2 * reel.r1, (0, self.length))
            if t:
                return t[0][0] + reel.r1
        elif len(self.xs) == 1:
            cross = utils.calculate_cross_length(reel, self.xs[0][1])
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, reel.r1 + cross, (0, self.xs[0][0]))
            if t:
                return t[0][0] + reel.r1
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, cross + reel.r1, (self.xs[0][0], self.length))
            if t:
                return t[0][0] + cross
        else:
            cross = utils.calculate_cross_length(reel, self.xs[0][1])
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, reel.r1 + cross, (0, self.xs[0][0]))
            if t:
                return t[0][0] + reel.r1
            for i in range(len(self.xs) - 1):
                cross1 = utils.calculate_cross_length(reel, self.xs[i][1])
                cross2 = utils.calculate_cross_length(reel, self.xs[i + 1][1])
                t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, cross1 + cross2, (self.xs[i][0], self.xs[i + 1][0]))
                if t:
                    return t[0][0] + cross1
            cross = utils.calculate_cross_length(reel, self.xs[-1][1])
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, cross + reel.r1, (self.xs[-1][0], self.length))
            if t:
                return t[0][0] + cross
        return -1

    def can_load_flat_first(self, reel):
        if reel.category > 4 and 2 * reel.r1 < self.width:
            revolve = 1
            if not self.reels:
                length = reel.l1
            else:
                length = self.lengths[self.n_floor - 1] + reel.l1
        else:
            revolve = 0
            if not self.reels:
                length = 2 * reel.r1
            else:
                if self.reels[self.n_floor - 1].isRevolved:
                    length = self.lengths[self.n_floor - 1] + 2 * reel.r1
                else:
                    cross_length = utils.calculate_cross_length(self.reels[self.n_floor - 1], reel)
                    length = self.lengths[self.n_floor - 1] - self.reels[self.n_floor - 1].r1 + cross_length + reel.r1
        if length < self.length:
            self.all_reels.append(reel)
            self.reels.append(reel)
            self.lengths.append(length)
            self.n_floor += 1
            # 每两个一层添加一个未堆叠标记
            if self.n_floor > 1:
                self.isStacked.append(0)
            obligate = 120 if (reel.l1 - reel.l2) / 2 < 150 else 150
            reel.isRevolved = revolve
            if reel.isRevolved:
                self.used_width.add_interval(length - reel.l1, length - reel.l1 + (reel.l1 - reel.l2) / 2, 2 * reel.r1)
                self.used_width.add_interval(length - reel.l1 + (reel.l1 - reel.l2) / 2, length - (reel.l1 - reel.l2) / 2, reel.r1 + reel.r2)
                self.used_width.add_interval(length - (reel.l1 - reel.l2) / 2, length, 2 * reel.r1)
            else:
                self.used_width.add_interval(length - 2 * reel.r1, length, reel.l1 + obligate)
            if not reel.isRevolved:
                self.sites[reel.id] = (length - reel.r1, reel.r1, revolve, 0, reel.category)
            else:
                self.sites[reel.id] = (length-reel.l1/2,reel.r1,revolve,0,reel.category)
            return True
        else:
            x = self.get_side_x(reel)
            if x != -1:
                self.all_reels.append(reel)
                self.xs.append((x, reel))
                if len(self.xs) > 1:
                    self.isStacked2.append(0)
                self.sites[reel.id] = (x, reel.r1, 0, 1, reel.category)
                return True
            else:
                return False

    def flat_second_conflict_detect(self, r_1, r_2, r_3, r_4, reel):
        # 检测高度
        stack_height = utils.calculate_stack_height(self.reels[r_1], self.reels[r_2], reel)
        if stack_height > self.height:
            return False, 0, 0
        # 检测重心
        x = self.lengths[r_1] - self.reels[r_1].r1 + utils.calculate_stack_x(self.reels[r_1], self.reels[r_2], reel, 1)
        y = stack_height - reel.r1
        if x < self.lengths[r_1] - self.reels[r_1].r1 or x > self.lengths[r_2] - self.reels[r_2].r1:
            return False, 0, 0
        # 检测会不会与相邻底盘冲突
        """if r_3 >= 0 and r_3 < self.n_floor:
            dis1 = math.sqrt((x - self.lengths[r_3] + self.reels[r_3].r1) ** 2 + (stack_height - reel.r1 - self.reels[r_3].r1) ** 2)
            if dis1 < reel.r1 + self.reels[r_3].r2:
                return False, 0, 0
        if r_4 >= 0 and r_4 < self.n_floor:
            dis2 = math.sqrt((x - self.lengths[r_4] + self.reels[r_4].r1) ** 2 + (stack_height - reel.r1 - self.reels[r_4].r1) ** 2)
            if dis2 < reel.r1 + self.reels[r_4].r2:
                return False, 0, 0"""
        # 检测会不会与相邻高盘冲突
        if self.second_sites.get(r_3):
            temp = self.second_sites.get(r_3)
            dis3 = math.sqrt((x - temp[0]) ** 2 + (y - temp[1]) ** 2)
            if dis3 < (reel.r1 + temp[3].r2) if reel.r1 - reel.r2 > temp[3].r1 - temp[3].r2 else reel.r2 + temp[3].r1:
                return False, 0, 0
        if self.second_sites.get(r_4):
            temp = self.second_sites.get(r_4)
            dis4 = math.sqrt((x - temp[0]) ** 2 + (y - temp[1]) ** 2)
            if dis4 < (reel.r1 + temp[3].r2) if reel.r1 - reel.r2 > temp[3].r1 - temp[3].r2 else reel.r2 + temp[3].r1:
                return False, 0, 0
        return True, x, y

    def can_load_flat_second(self, reel):
        for i in range(self.n_floor - 2):
            if self.isStacked[i]:
                continue
            if not self.reels[i].isRevolved and not self.reels[i + 1].isRevolved:
                flag, x, y = self.flat_second_conflict_detect(i, i + 1, i - 1, i + 2, reel)
            else:
                flag = False
            if flag:
                self.all_reels.append(reel)
                self.isStacked[i] = 1
                self.sites[reel.id] = (x, y, 0, 0, reel.category)
                self.second_sites[i] = (x, y, 0, reel)
                return True
        for i in range(len(self.xs) - 1):
            if self.isStacked2[i]:
                continue
            self.xs = sorted(self.xs, key=lambda a: a[0])
            stack_height = utils.calculate_stack_height(self.xs[i][1], self.xs[i + 1][1], reel)
            if (self.xs[i + 1][0] - self.xs[i][0] == self.xs[i + 1][1].r1 + self.xs[i][1].r2 or self.xs[i + 1][0] - self.xs[i][0] == self.xs[i + 1][1].r2 + self.xs[i][
                1].r1) and stack_height < self.height:
                x = self.xs[i][0] + utils.calculate_stack_x(self.xs[i][1], self.xs[i + 1][1], reel, 1)
                y = stack_height - reel.r1
                self.all_reels.append(reel)
                self.isStacked2[i] = 1
                self.sites[reel.id] = (x, y, 0, 1, reel.category)
                return True
        return False

    def head_tail_judge(self, isL, isRevolved, reel, length):
        """判断新插入头尾相邻电缆盘是否冲突（高低板）"""
        if isL:
            # 左盘不转
            if not isRevolved:
                # 判断重心位置
                if length - reel.r1 > self.head_length:
                    return False
                if not self.r_reels:
                    return True
                # 右盘不转
                if not self.r_reels[0].isRevolved:
                    r2r = math.sqrt((self.r_lengths[0] - self.r_reels[0].r1 - length + reel.r1) ** 2 + (reel.r1 + self.tail_height - self.head_height - self.r_reels[0].r1) ** 2)
                    flag = 1 if reel.l1 < self.r_reels[0].l2 else 0 if reel.l2 > self.r_reels[0].l1 else 1 if reel.r1 - reel.r2 > self.r_reels[0].r1 - self.r_reels[0].r2 else 0
                    min_r2r = reel.r1 + self.r_reels[0].r2 if flag else reel.r2 + self.r_reels[0].r1
                    return min_r2r < r2r
                else:
                    return length<self.head_length
            # 左盘转
            else:
                if length>self.head_length:
                    return False
                if not self.r_reels:
                    return True
                # 右盘不转
                if not self.r_reels[0].isRevolved:
                    return length<self.r_lengths[0]-2*self.r_reels[0].r1
                else:
                    return True
        else:
            # 右盘不转
            if not isRevolved:
                if not self.l_reels:
                    return True
                # 左盘不转
                if not self.l_reels[self.n_head-1].isRevolved:
                    r2r = math.sqrt((length - reel.r1 - self.l_lengths[self.n_head - 1] + self.l_reels[self.n_head - 1].r1) ** 2 + (self.l_reels[self.n_head - 1].r1 + self.tail_height - self.head_height - reel.r1) ** 2)
                    flag = 1 if reel.l1 < self.l_reels[self.n_head - 1].l2 else 0 if reel.l2 > self.l_reels[self.n_head - 1].l1 else 1 if reel.r1 - reel.r2 > self.l_reels[self.n_head - 1].r1 - self.l_reels[self.n_head - 1].r2 else 0
                    min_r2r = reel.r1 + self.l_reels[self.n_head - 1].r2 if flag else reel.r2 + self.l_reels[self.n_head - 1].r1
                    return min_r2r < r2r
                else:
                    return length-2*reel.r1>self.l_lengths[self.n_head - 1]
            # 右盘转
            else:
                if not self.l_reels:
                    return True
                # 左盘不转
                if not self.l_reels[self.n_head-1].isRevolved:
                    return length-reel.l1>self.l_lengths[self.n_head-1]
                else:
                    return True

    def head_tail_judge2(self, isL, reel, x):
        if isL:
            if not self.r_xs:
                return True
            self.r_xs = sorted(self.r_xs, key=lambda a: a[0])
            r2r = math.sqrt((self.r_xs[0][0] - x) ** 2 + (reel.r1 + self.tail_height - self.head_height - self.r_xs[0][1].r1) ** 2)
            flag = 1 if reel.l1 < self.r_xs[0][1].l2 else 0 if reel.l2 > self.r_xs[0][1].l1 else 1 if reel.r1 - reel.r2 > self.r_xs[0][1].r1 - self.r_xs[0][1].r2 else 0
            min_r2r = reel.r1 + self.r_xs[0][1].r2 if flag else reel.r2 + self.r_xs[0][1].r1
        else:
            if not self.l_xs:
                return True
            self.l_xs = sorted(self.l_xs, key=lambda a: a[0])
            r2r = math.sqrt((x - self.l_xs[-1][0]) ** 2 + (self.l_xs[-1][1].r1 + self.tail_height - self.head_height - reel.r1) ** 2)
            flag = 1 if reel.l1 < self.l_xs[-1][1].l2 else 0 if reel.l2 > self.l_xs[-1][1].l1 else 1 if reel.r1 - reel.r2 > self.l_xs[-1][1].r1 - self.l_xs[-1][
                1].r2 else 0
            min_r2r = reel.r1 + self.l_xs[-1][1].r2 if flag else reel.r2 + self.l_xs[-1][1].r1
        return min_r2r < r2r

    def get_side_l_x(self, reel):
        self.l_xs = sorted(self.l_xs, key=lambda a: a[0])
        obligate = 120 if (reel.l1 - reel.l2) / 2 < 150 else 150
        if len(self.l_xs) == 0:
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, 2 * reel.r1, (0, self.head_length + reel.r1))
            if t and self.head_tail_judge2(1,reel,t[0][0] + reel.r1):
                return t[0][0] + reel.r1
        elif len(self.l_xs) == 1:
            cross = utils.calculate_cross_length(reel, self.l_xs[0][1])
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, reel.r1 + cross, (0, self.l_xs[0][0]))
            if t:
                return t[0][0] + reel.r1
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, cross + reel.r1, (self.l_xs[0][0], self.head_length + reel.r1))
            if t and self.head_tail_judge2(1, reel, t[0][0] + cross):
                return t[0][0] + cross
        else:
            cross = utils.calculate_cross_length(reel, self.l_xs[0][1])
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, reel.r1 + cross, (0, self.l_xs[0][0]))
            if t:
                return t[0][0] + reel.r1
            for i in range(len(self.l_xs) - 1):
                cross1 = utils.calculate_cross_length(reel, self.l_xs[i][1])
                cross2 = utils.calculate_cross_length(reel, self.l_xs[i + 1][1])
                t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, cross1 + cross2,
                                                         (self.l_xs[i][0], self.l_xs[i + 1][0]))
                if t:
                    return t[0][0] + cross1
            cross = utils.calculate_cross_length(reel, self.l_xs[-1][1])
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, cross + reel.r1, (self.l_xs[-1][0], self.head_length + reel.r1))
            if t and self.head_tail_judge2(1, reel, t[0][0] + cross):
                return t[0][0] + cross
        return -1

    def get_side_r_x(self, reel):
        self.r_xs = sorted(self.r_xs, key=lambda a: a[0])
        obligate = 120 if (reel.l1 - reel.l2) / 2 < 150 else 150
        temp = reel.r1 - math.sqrt(reel.r1 ** 2 - (reel.r1 - (self.tail_height - self.head_height)) ** 2)
        if len(self.r_xs) == 0:
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, 2 * reel.r1, (self.head_length - temp, self.head_length + self.tail_length))
            if t and self.head_tail_judge2(0, reel, t[0][0] + reel.r1):
                return t[0][0] + reel.r1
        elif len(self.r_xs) == 1:
            cross = utils.calculate_cross_length(reel, self.r_xs[0][1])
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, reel.r1 + cross, (self.head_length - temp, self.r_xs[0][0]))
            if t and self.head_tail_judge2(0, reel, t[0][0] + reel.r1):
                return t[0][0] + reel.r1
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, cross + reel.r1,
                                                     (self.r_xs[0][0], self.head_length + self.tail_length))
            if t:
                return t[0][0] + cross
        else:
            cross = utils.calculate_cross_length(reel, self.r_xs[0][1])
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, reel.r1 + cross, (self.head_length - temp, self.r_xs[0][0]))
            if t and self.head_tail_judge2(0, reel, t[0][0] + reel.r1):
                return t[0][0] + reel.r1
            for i in range(len(self.r_xs) - 1):
                cross1 = utils.calculate_cross_length(reel, self.r_xs[i][1])
                cross2 = utils.calculate_cross_length(reel, self.r_xs[i + 1][1])
                t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, cross1 + cross2,
                                                         (self.r_xs[i][0], self.r_xs[i + 1][0]))
                if t:
                    return t[0][0] + cross1
            cross = utils.calculate_cross_length(reel, self.r_xs[-1][1])
            t = self.used_width.find_valid_intervals(self.width - reel.l1 - obligate, cross + reel.r1,
                                                     (self.r_xs[-1][0], self.head_length + self.tail_length))
            if t:
                return t[0][0] + cross
        return -1

    def can_load_non_flat_first(self, reel):
        # 尝试放入高板区
        if 2 * reel.r1 <= self.head_height:
            if reel.category > 4 and 2 * reel.r1 < self.width:
                revolve = 1
                if not self.n_head:
                    length = reel.l1
                else:
                    length = self.l_lengths[self.n_head - 1] + reel.l1
            else:
                revolve = 0
                if not self.n_head:
                    length = 2 * reel.r1
                else:
                    if not self.l_reels[self.n_head - 1].isRevolved:
                        cross_length = utils.calculate_cross_length(self.l_reels[self.n_head - 1], reel)
                        length = self.l_lengths[self.n_head - 1] - self.l_reels[self.n_head - 1].r1 + cross_length + reel.r1
                    else:
                        length = self.l_lengths[self.n_head - 1] + 2 * reel.r1
            # 修改head_tail_judge
            if self.head_tail_judge(1, revolve, reel, length):
                self.all_reels.append(reel)
                self.l_reels.append(reel)
                self.l_lengths.append(length)
                self.n_head += 1
                if self.n_head > 1:
                    self.l_isStacked.append(0)
                obligate = 120 if (reel.l1 - reel.l2) / 2 < 150 else 150
                reel.isRevolved = revolve
                if reel.isRevolved:
                    self.used_width.add_interval(length - reel.l1, length - reel.l1 + (reel.l1 - reel.l2) / 2, 2 * reel.r1)
                    self.used_width.add_interval(length - reel.l1 + (reel.l1 - reel.l2) / 2, length - (reel.l1 - reel.l2) / 2, reel.r1 + reel.r2)
                    self.used_width.add_interval(length - (reel.l1 - reel.l2) / 2, length, 2 * reel.r1)
                else:
                    self.used_width.add_interval(length - 2 * reel.r1, length, reel.l1 + obligate)
                if not reel.isRevolved:
                    self.sites[reel.id] = (length - reel.r1, reel.r1 + self.tail_height - self.head_height, revolve, 0, reel.category)
                else:
                    self.sites[reel.id] = (length-reel.l1/2,reel.r1 + self.tail_height - self.head_height, revolve, 0, reel.category)
                return True
            else:
                x = self.get_side_l_x(reel)
                if x != -1:
                    self.all_reels.append(reel)
                    self.l_xs.append((x, reel))
                    if len(self.l_xs) > 1:
                        self.l_isStacked2.append(0)
                    self.sites[reel.id] = (x, reel.r1 + self.tail_height - self.head_height, 0, 1, reel.category)
                    return True

        # 尝试放入低板区
        if reel.category > 4 and 2 * reel.r1 < self.width:
            revolve = 1
            if not self.n_tail:
                length = self.head_length + reel.l1
                if not self.head_tail_judge(0, revolve, reel, length) and not self.l_reels[self.n_head - 1].isRevolved:
                    length = self.l_lengths[self.n_head - 1] + reel.l1
            else:
                length = self.r_lengths[self.n_tail - 1] + reel.l1
        else:
            revolve = 0
            if not self.n_tail:
                length = self.head_length + math.sqrt(reel.r1 ** 2 - (reel.r1 - (self.tail_height - self.head_height)) ** 2) + reel.r1
                if not self.head_tail_judge(0, revolve, reel, length) and not self.l_reels[self.n_head - 1].isRevolved:
                    length = self.l_lengths[self.n_head - 1] - self.l_reels[self.n_head - 1].r1 + utils.calculate_head_tail_cross_length(
                        self.tail_height - self.head_height, self.l_reels[self.n_head - 1], reel) + reel.r1
                elif not self.head_tail_judge(0, revolve, reel, length) and self.l_reels[self.n_head - 1].isRevolved:
                    length = self.l_lengths[self.n_head - 1] + 2 * reel.r1
            else:
                if not self.r_reels[self.n_tail - 1].isRevolved:
                    cross_length = utils.calculate_cross_length(self.r_reels[self.n_tail - 1], reel)
                    length = self.r_lengths[self.n_tail - 1] - self.r_reels[self.n_tail - 1].r1 + cross_length + reel.r1
                else:
                    length = self.r_lengths[self.n_tail - 1] + 2 * reel.r1
        if length < self.head_length + self.tail_length:
            self.all_reels.append(reel)
            self.r_reels.append(reel)
            self.r_lengths.append(length)
            self.n_tail += 1
            if self.n_tail > 1:
                self.r_isStacked.append(0)
            obligate = 120 if (reel.l1 - reel.l2) / 2 < 150 else 150
            reel.isRevolved = revolve
            if reel.isRevolved:
                self.used_width.add_interval(length - reel.l1, length - reel.l1 + (reel.l1 - reel.l2) / 2, 2 * reel.r1)
                self.used_width.add_interval(length - reel.l1 + (reel.l1 - reel.l2) / 2, length - (reel.l1 - reel.l2) / 2, reel.r1 + reel.r2)
                self.used_width.add_interval(length - (reel.l1 - reel.l2) / 2, length, 2 * reel.r1)
            else:
                self.used_width.add_interval(length - 2 * reel.r1, length, reel.l1 + obligate)
            if not reel.isRevolved:
                self.sites[reel.id] = (length - reel.r1, reel.r1, revolve, 0, reel.category)
            else:
                self.sites[reel.id] = (length - reel.l1/2, reel.r1, revolve, 0, reel.category)
            return True
        else:
            x = self.get_side_r_x(reel)
            if x != -1:
                self.all_reels.append(reel)
                self.r_xs.append((x, reel))
                if len(self.r_xs) > 1:
                    self.r_isStacked2.append(0)
                self.sites[reel.id] = (x, reel.r1, 0, 1, reel.category)
                return True
            else:
                return False

    def non_flat_second_conflict_detect(self, r_1, r_2, r_3, r_4, reel, isL):
        if isL:
            # 检测高度
            stack_height = utils.calculate_stack_height(self.l_reels[r_1], self.l_reels[r_2], reel)
            if stack_height > self.head_height:
                return False, 0, 0
            # 检测重心
            x = self.l_lengths[r_1] - self.l_reels[r_1].r1 + utils.calculate_stack_x(self.l_reels[r_1], self.l_reels[r_2], reel, 1)
            y = stack_height - reel.r1 + self.tail_height - self.head_height
            if x < self.l_lengths[r_1] - self.l_reels[r_1].r1 or x > self.l_lengths[r_2] - self.l_reels[r_2].r1:
                return False, 0, 0
            # 检测会不会与相邻底盘冲突
            """if r_3 >= 0 and r_3 < self.n_head:
                dis1 = math.sqrt((x - self.l_lengths[r_3] + self.l_reels[r_3].r1) ** 2 + (stack_height - reel.r1 - self.l_reels[r_3].r1) ** 2)
                if dis1 < reel.r1 + self.l_reels[r_3].r2:
                    return False, 0, 0
            if r_4 >= 0 and r_4 < self.n_head:
                dis2 = math.sqrt((x - self.l_lengths[r_4] + self.l_reels[r_4].r1) ** 2 + (stack_height - reel.r1 - self.l_reels[r_4].r1) ** 2)
                if dis2 < reel.r1 + self.l_reels[r_4].r2:
                    return False, 0, 0"""
            # 检测会不会与相邻高盘冲突
            if self.l_second_sites.get(r_3):
                temp = self.l_second_sites.get(r_3)
                dis3 = math.sqrt((x - temp[0]) ** 2 + (y - temp[1]) ** 2)
                if dis3 < (reel.r1 + temp[3].r2) if reel.r1 - reel.r2 > temp[3].r1 - temp[3].r2 else reel.r2 + temp[3].r1:
                    return False, 0, 0
            if self.l_second_sites.get(r_4):
                temp = self.l_second_sites.get(r_4)
                dis4 = math.sqrt((x - temp[0]) ** 2 + (y - temp[1]) ** 2)
                if dis4 < (reel.r1 + temp[3].r2) if reel.r1 - reel.r2 > temp[3].r1 - temp[3].r2 else reel.r2 + temp[3].r1:
                    return False, 0, 0
            return True, x, y
        else:
            # 检测高度
            stack_height = utils.calculate_stack_height(self.r_reels[r_1], self.r_reels[r_2], reel)
            if stack_height > self.tail_height:
                return False, 0, 0
            # 检测重心
            x = self.r_lengths[r_1] - self.r_reels[r_1].r1 + utils.calculate_stack_x(self.r_reels[r_1], self.r_reels[r_2], reel, 1)
            y = stack_height - reel.r1
            if x < self.r_lengths[r_1] - self.r_reels[r_1].r1 or x > self.r_lengths[r_2] - self.r_reels[r_2].r1:
                return False, 0, 0
            # 检测会不会与相邻底盘冲突
            """if r_3 >= 0 and r_3 < self.n_head:
                dis1 = math.sqrt((x - self.r_lengths[r_3] + self.r_reels[r_3].r1) ** 2 + (stack_height - reel.r1 - self.r_reels[r_3].r1) ** 2)
                if dis1 < reel.r1 + self.r_reels[r_3].r2:
                    return False, 0, 0
            if r_4 >= 0 and r_4 < self.n_head:
                dis2 = math.sqrt((x - self.r_lengths[r_4] + self.r_reels[r_4].r1) ** 2 + (stack_height - reel.r1 - self.r_reels[r_4].r1) ** 2)
                if dis2 < reel.r1 + self.r_reels[r_4].r2:
                    return False, 0, 0"""
            # 检测会不会与相邻高盘冲突
            if self.r_second_sites.get(r_3):
                temp = self.r_second_sites.get(r_3)
                dis3 = math.sqrt((x - temp[0]) ** 2 + (y - temp[1]) ** 2)
                if dis3 < (reel.r1 + temp[3].r2) if reel.r1 - reel.r2 > temp[3].r1 - temp[3].r2 else reel.r2 + temp[3].r1:
                    return False, 0, 0
            if self.r_second_sites.get(r_4):
                temp = self.r_second_sites.get(r_4)
                dis4 = math.sqrt((x - temp[0]) ** 2 + (y - temp[1]) ** 2)
                if dis4 < (reel.r1 + temp[3].r2) if reel.r1 - reel.r2 > temp[3].r1 - temp[3].r2 else reel.r2 + temp[3].r1:
                    return False, 0, 0
            return True, x, y

    def can_load_non_flat_second(self, reel):
        # 高板区二层
        if len(self.l_isStacked):
            for i in range(self.n_head - 2):
                if self.l_isStacked[i]:
                    continue
                if not self.l_reels[i].isRevolved and not self.l_reels[i + 1].isRevolved:
                    flag, x, y = self.non_flat_second_conflict_detect(i, i + 1, i - 1, i + 2, reel, 1)
                else:
                    flag = False
                if flag:
                    self.all_reels.append(reel)
                    self.l_isStacked[i] = 1
                    self.sites[reel.id] = (x, y, 0, 0, reel.category)
                    self.l_second_sites[i] = (x, y, 0, reel)
                    return True
            for i in range(len(self.l_xs) - 1):
                if self.l_isStacked2[i]:
                    continue
                self.l_xs = sorted(self.l_xs, key=lambda a: a[0])
                stack_height = utils.calculate_stack_height(self.l_xs[i][1], self.l_xs[i + 1][1], reel)
                if (self.l_xs[i + 1][0] - self.l_xs[i][0] == self.l_xs[i + 1][1].r1 + self.l_xs[i][1].r2 or self.l_xs[i + 1][0] - self.l_xs[i][0] == self.l_xs[i + 1][
                    1].r2 + self.l_xs[i][1].r1) and stack_height < self.head_height:
                    x = self.l_xs[i][0] + utils.calculate_stack_x(self.l_xs[i][1], self.l_xs[i + 1][1], reel, 1)
                    y = stack_height - reel.r1 + self.tail_height - self.head_height
                    self.all_reels.append(reel)
                    self.l_isStacked2[i] = 1
                    self.sites[reel.id] = (x, y, 0, 1, reel.category)
                    return True

        # 低板区二层
        if len(self.r_isStacked):
            for i in range(self.n_tail - 2):
                if self.r_isStacked[i]:
                    continue
                if not self.r_reels[i].isRevolved and not self.r_reels[i + 1].isRevolved:
                    flag, x, y = self.non_flat_second_conflict_detect(i, i + 1, i - 1, i + 2, reel, 0)
                else:
                    flag = False
                if flag:
                    self.all_reels.append(reel)
                    self.r_isStacked[i] = 1
                    self.sites[reel.id] = (x, y, 0, 0, reel.category)
                    self.r_second_sites[i] = (x, y, 0, reel)
                    return True
            for i in range(len(self.r_xs) - 1):
                if self.r_isStacked2[i]:
                    continue
                self.r_xs = sorted(self.r_xs, key=lambda a: a[0])
                stack_height = utils.calculate_stack_height(self.r_xs[i][1], self.r_xs[i + 1][1], reel)
                if (self.r_xs[i + 1][0] - self.r_xs[i][0] == self.r_xs[i + 1][1].r1 + self.r_xs[i][1].r2 or self.r_xs[i + 1][0] - self.r_xs[i][0] == self.r_xs[i + 1][
                    1].r2 + self.r_xs[i][1].r1) and stack_height < self.tail_height:
                    x = self.r_xs[i][0] + utils.calculate_stack_x(self.r_xs[i][1], self.r_xs[i + 1][1], reel, 1)
                    y = stack_height - reel.r1
                    self.all_reels.append(reel)
                    self.r_isStacked2[i] = 1
                    self.sites[reel.id] = (x, y, 0, 1, reel.category)
                    return True
        return False

    """def available_space_judge(self, cablereel):
        # 平板车
        if self.isFlat:
            # 保存参数用于恢复
            temp_length1 = copy.deepcopy(self.total_length1)
            # 能否装入第一层并列

            # 更新长度
            if self.total_length1 == 0:
                self.total_length1 = cablereel.r1 * 2
            else:
                if cablereel.l1 < self.cable_list[-1].l2:
                    cross_length = self.calculate_cross_length(cablereel, 1)
                else:
                    cross_length = self.calculate_cross_length(cablereel, 2)
                self.total_length1 = self.total_length1 - self.cable_list[-1].r1 + cross_length + cablereel.r1
            # 判断能否装入第一层交错
            if self.total_length1 < self.length and cablereel.r1 < self.height and cablereel.l1 < self.width:
                self.cable_list.append(cablereel)
                self.n_floor += 1
                self.sites[cablereel.id] = (self.total_length1 - cablereel.r1, cablereel.r1, 0, 0)
                print((self.total_length1 - cablereel.r1, cablereel.r1, 0, 0))
                return True
            # 判断能否装入第二层交错
            else:
                if cablereel.isStackable and self.n_floor > 1:
                    for i in range(self.n_floor - 1):
                        stack_height = utils.calculate_stack_height(self.cable_list[i], self.cable_list[i + 1], cablereel)
                        if stack_height < self.height:
                            self.cable_list.append(cablereel)
                            self.sites[cablereel.id] = ()
                            return True
                else:
                    self.total_length1 = temp_length1
                    return False
        # 高低板车
        else:
            # 保存参数用于恢复
            temp_length1 = copy.deepcopy(self.total_length1)
            temp_length2 = copy.deepcopy(self.total_length2)
            # 更新低板总长度
            if self.total_length1 == 0:
                self.total_length1 = cablereel.r1 * 2
            else:
                if cablereel.l1 < self.cable_list[-1].l2:
                    cross_length = self.calculate_cross_length(cablereel, 1)
                else:
                    cross_length = self.calculate_cross_length(cablereel, 2)
                self.total_length1 = self.total_length1 - self.cable_list[-1].r1 + cross_length + cablereel.r1
            # 判断能否装入高低板的低板(左侧可以伸到高板区一部分)
            if (self.total_length1 < self.tail_length + (cablereel.r1 - math.sqrt(
                    cablereel.r1 ** 2 - (cablereel.r1 - (self.tail_height - self.head_height)) ** 2)) \
                    and cablereel.r1 < self.tail_height and cablereel.l1 < self.width):
                self.cable_list.append(cablereel)
                self.n_floor += 1
                self.n_tail += 1
                self.sites[cablereel.id] = (self.total_length1 - cablereel.r1, cablereel.r1, 0, 0)
                return True
            # 判断能否装入高低板的高板
            else:
                # 更新高板总长度
                if self.total_length2 == 0:
                    self.total_length2 = cablereel.r1 * 2
                else:
                    if cablereel.l1 < self.cable_list[-1].l2:
                        cross_length = self.calculate_cross_length(cablereel, 1)
                    else:
                        cross_length = self.calculate_cross_length(cablereel, 2)
                    self.total_length2 = self.total_length2 - self.cable_list[-1].r1 + cross_length + cablereel.r1
                # 判断高低板相邻的电缆盘是否冲突
                if self.head_tail_judge(cablereel) and cablereel.r1 < self.head_height and cablereel.l1 < self.width:
                    self.cable_list.append(cablereel)
                    self.n_floor += 1
                    self.sites[cablereel.id] = (
                        self.head_length + self.tail_length - self.total_length2 + cablereel.r1, cablereel.r1 + self.head_height, 0, 0)
                    return True
                # 判断能否装入第二层
                else:
                    # 判断低板第二层
                    if cablereel.isStackable and self.n_tail > 1:
                        for i in range(self.n_tail - 1):
                            stack_height = utils.calculate_stack_height(self.cable_list[i], self.cable_list[i + 1], cablereel)
                            if stack_height < self.height:
                                self.cable_list.append(cablereel)
                                self.sites[cablereel.id] = ()
                                return True
                    # 判断高板第二层
                    elif cablereel.isStackable and (self.n_floor - self.n_tail) > 1:
                        for i in range(self.n_tail, self.n_floor - 1):
                            stack_height = utils.calculate_stack_height(self.cable_list[i], self.cable_list[i + 1], cablereel)
                            if stack_height < self.height:
                                self.cable_list.append(cablereel)
                                self.sites[cablereel.id] = ()
                                return True
                    else:
                        self.total_length1 = temp_length1
                        self.total_length2 = temp_length2
                        return False"""
