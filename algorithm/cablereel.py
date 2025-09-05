class CableReel:
    def __init__(self, id, category):
        self.id = id
        self.category = category
        self.init_cablereel_params()
        self.isRevolved = 0

    def init_cablereel_params(self):
        if self.category == 1:
            self.isStackable = True
            self.r1 = 700
            self.r2 = 355
            self.l1 = 1060
            self.l2 = 900
        elif self.category == 2:
            self.isStackable = True
            self.r1 = 800
            self.r2 = 400
            self.l1 = 1100
            self.l2 = 900
        elif self.category == 3:
            self.isStackable = False
            self.r1 = 900
            self.r2 = 500
            self.l1 = 1100
            self.l2 = 900
        elif self.category == 4:
            self.isStackable = False
            self.r1 = 1000
            self.r2 = 560
            self.l1 = 1140
            self.l2 = 900
        elif self.category == 5:
            self.isStackable = False
            self.r1 = 1100
            self.r2 = 625
            self.l1 = 1700
            self.l2 = 1400
        elif self.category == 6:
            self.isStackable = False
            self.r1 = 1200
            self.r2 = 650
            self.l1 = 1700
            self.l2 = 1400
        elif self.category == 7:
            self.isStackable = False
            self.r1 = 1200
            self.r2 = 750
            self.l1 = 1700
            self.l2 = 1400
        elif self.category == 8:
            self.isStackable = False
            self.r1 = 1300
            self.r2 = 650
            self.l1 = 1900
            self.l2 = 1600
        elif self.category == 9:
            self.isStackable = False
            self.r1 = 1300
            self.r2 = 750
            self.l1 = 1900
            self.l2 = 1600
        elif self.category == 10:
            self.isStackable = False
            self.r1 = 1400
            self.r2 = 750
            self.l1 = 1900
            self.l2 = 1600
        else:
            print("电缆盘类型错误")

