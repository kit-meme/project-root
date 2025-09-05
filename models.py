# models.py
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.dialects.sqlite import JSON
db = SQLAlchemy()

# ====== 用户模型 ======
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)

# ====== 盘具模型 ======
class Cable(db.Model):
    __tablename__ = 'cable'
    id = db.Column(db.Integer, primary_key=True)
    model = db.Column(db.String(64), nullable=False)
    disc_diameter = db.Column(db.Float,   nullable=False)
    barrel_diameter = db.Column(db.Float,   nullable=False)
    barrel_length = db.Column(db.Float,   nullable=False)

# ====== 车辆模型 ======
class Vehicle(db.Model):
    __tablename__ = 'vehicle'

    id = db.Column(db.Integer, primary_key=True)
    model = db.Column(db.String(64), nullable=False)
    length = db.Column(db.Float,   nullable=False)  # 总长度（米）
    width = db.Column(db.Float,   nullable=False)  # 总宽度（米）
    height = db.Column(db.Float,   nullable=False)  # 总高度（米）
    cost = db.Column(db.Float,   nullable=False)  # 成本（元）
# ====== 订单模型 ======
class Order(db.Model):
    __tablename__ = '"order"'
    id = db.Column(db.String(32), primary_key=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    status = db.Column(db.Enum('待处理','已接取','已处理', name='order_status'),default='待处理', nullable=False)
    items = db.relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')
    processing = db.relationship('ProcessingResult', uselist=False, back_populates='order')

class OrderItem(db.Model):
    __tablename__ = 'order_item'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.String(32), db.ForeignKey('"order".id'), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    disc_diameter   = db.Column(db.Float, nullable=False)  # 盘片直径
    barrel_diameter = db.Column(db.Float, nullable=False)  # 桶径
    barrel_length   = db.Column(db.Float, nullable=False)  # 桶长
    order = db.relationship('Order', back_populates='items')

    # 工具方法：通过三个参数匹配型号
    def match_cable_model(self):
        from models import Cable  # 避免循环引用
        cable = Cable.query.filter_by(
            disc_diameter=self.disc_diameter,
            barrel_diameter=self.barrel_diameter,
            barrel_length=self.barrel_length
        ).first()
        return cable.model if cable else "未知型号"

# ====== 装车结果模型 ======
class ProcessingResult(db.Model):
    __tablename__ = 'processing_result'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.String(32), db.ForeignKey('"order".id'),unique=True, nullable=False)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow,nullable=False)
    details = db.Column(JSON, nullable=True)
    diagram_path = db.Column(db.String(256), nullable=True)
    order = db.relationship('Order', back_populates='processing')
    usages = db.relationship('ProcessingUsage', back_populates='processing',cascade='all, delete-orphan')

class ProcessingUsage(db.Model):
    __tablename__ = 'processing_usage'
    id = db.Column(db.Integer, primary_key=True)
    processing_id = db.Column(db.Integer, db.ForeignKey('processing_result.id'),nullable=False)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.id'), nullable=False)
    count = db.Column(db.Integer, default=1, nullable=False)
    processing = db.relationship('ProcessingResult', back_populates='usages')
    vehicle = db.relationship('Vehicle')

class ProcessingReelPlacement(db.Model):
    __tablename__ = 'processing_reel_placement'
    id = db.Column(db.Integer, primary_key=True)
    processing_id = db.Column(db.Integer, db.ForeignKey('processing_result.id'), nullable=False)
    # 车辆信息（用于分组渲染）
    vehicle_index = db.Column(db.Integer, nullable=False)  # 第几辆车（第1辆为0）
    vehicle_model = db.Column(db.String(64), nullable=False)  # 车型（如 V-001）
    # 电缆盘信息
    reel_id    = db.Column(db.Integer, nullable=False)  # 电缆盘编号
    x          = db.Column(db.Float, nullable=False)    # 坐标 x（毫米）
    y          = db.Column(db.Float, nullable=False)    # 坐标 y（毫米）
    side       = db.Column(db.Integer, nullable=False)  # 面向侧：0靠近、1远离
    processing = db.relationship('ProcessingResult', backref='placements')


