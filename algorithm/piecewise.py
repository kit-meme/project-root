class PiecewiseFunction:
    def __init__(self):
        # 存储所有区间，按start排序
        self.intervals = []

    def add_interval(self, start, end, value):
        """
        添加区间，重叠部分取较大值
        """
        if start >= end:
            raise ValueError("Start must be less than end")

        # 1. 找出所有与新区间重叠的区间
        overlapping = []
        non_overlapping = []

        for interval in self.intervals:
            if interval[1] <= start or interval[0] >= end:
                non_overlapping.append(interval)
            else:
                overlapping.append(interval)

        # 2. 处理重叠区间
        segments = []

        # 添加新区间
        segments.append((start, end, value))

        # 添加所有重叠区间
        segments.extend(overlapping)

        # 3. 分割并合并所有区间
        # 找出所有关键点
        points = set()
        for seg in segments:
            points.add(seg[0])
            points.add(seg[1])
        points = sorted(points)

        # 生成新区间
        new_segments = []
        for i in range(len(points) - 1):
            seg_start = points[i]
            seg_end = points[i + 1]

            # 找出覆盖该区间的最大值
            max_value = None
            for seg in segments:
                if seg[0] <= seg_start and seg_end <= seg[1]:
                    if max_value is None or seg[2] > max_value:
                        max_value = seg[2]

            if max_value is not None:
                new_segments.append((seg_start, seg_end, max_value))

        # 4. 合并回主列表
        self.intervals = non_overlapping + new_segments
        self.intervals.sort()
        self.merge_adjacent()

    def merge_adjacent(self):
        """
        合并相邻且值相同的区间
        """
        if not self.intervals:
            return

        merged = []
        current = list(self.intervals[0])

        for interval in self.intervals[1:]:
            if interval[2] == current[2] and interval[0] == current[1]:
                # 可以合并
                current[1] = interval[1]
            else:
                merged.append(tuple(current))
                current = list(interval)

        merged.append(tuple(current))
        self.intervals = merged

    def get_intervals(self):
        """
        获取最终合并后的区间
        """
        self.merge_adjacent()
        return self.intervals.copy()

    def evaluate(self, x):
        """
        计算函数值
        """
        for start, end, value in self.intervals:
            if start <= x < end:
                return value
        return None

    def find_valid_intervals(self, max_value, min_length, search_range):
        """
        查找满足条件的子区间
        参数:
            max_value: 需要小于的值
            min_length: 最小长度要求
            search_range: 查找范围(a,b)
        返回:
            满足条件的子区间列表[(start1,end1), (start2,end2), ...]
        """
        a, b = search_range
        if a >= b:
            return []

        # 获取当前区间(确保已合并相邻)
        intervals = self.get_intervals()
        valid_segments = []

        # 1. 找出在search_range内且值>max_value的所有区间段
        candidate_segments = []
        for start, end, value in intervals:
            # 只考虑与search_range有重叠的区间
            seg_start = max(start, a)
            seg_end = min(end, b)
            if seg_start < seg_end and value <= max_value:
                candidate_segments.append((seg_start, seg_end))

        if not candidate_segments:
            return []

        # 2. 合并相邻的候选区间
        candidate_segments.sort()
        merged_segments = []
        current_start, current_end = candidate_segments[0]

        for seg in candidate_segments[1:]:
            seg_start, seg_end = seg
            if seg_start <= current_end:
                # 合并
                current_end = max(current_end, seg_end)
            else:
                merged_segments.append((current_start, current_end))
                current_start, current_end = seg_start, seg_end

        merged_segments.append((current_start, current_end))

        # 3. 筛选长度≥min_length的区间
        result = []
        for seg_start, seg_end in merged_segments:
            length = seg_end - seg_start
            if length >= min_length:
                result.append((seg_start, seg_end))
            elif len(result) > 0 and (seg_start == result[-1][1]):
                # 尝试与上一个结果合并
                last_start, last_end = result[-1]
                combined_length = seg_end - last_start
                if combined_length >= min_length:
                    result[-1] = (last_start, seg_end)

        return result


# 测试用例
if __name__ == "__main__":
    f = PiecewiseFunction()
    f.add_interval(0, 5, 10)
    f.add_interval(3, 8, 20)
    f.add_interval(7, 10, 15)
    f.add_interval(2, 4, 30)
    f.add_interval(6,10,40)

    print("合并后的区间:")
    for interval in f.get_intervals():
        print(interval)

    print(f.find_valid_intervals(8,3,(0,10)))