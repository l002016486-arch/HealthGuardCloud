from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os
from datetime import datetime

app = Flask(__name__, static_folder='.')
CORS(app)

# 数据库配置：云端部署通常使用 instance 文件夹
basedir = os.path.abspath(os.path.dirname(__file__))
db_dir = os.path.join(basedir, 'instance')
if not os.path.exists(db_dir):
    os.makedirs(db_dir)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(db_dir, 'health_cloud.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class HealthRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hr = db.Column(db.Integer)
    spo2 = db.Column(db.Integer)
    temp = db.Column(db.Float)
    time = db.Column(db.String(20))

with app.app_context():
    db.create_all()

# --- 路由 1：给用户发送监控网页 ---
@app.route('/')
def index():
    # 当别人访问你的网址时，直接把 3.31.html 发给他们
    return send_from_directory('.', '3.31.html')

# --- 路由 2：接收硬件上传的数据 ---
@app.route('/api/upload', methods=['POST'])
def upload():
    data = request.json
    try:
        new_record = HealthRecord(
            hr=int(data.get('hr', 0)),
            spo2=int(data.get('spo2', 0)),
            temp=float(data.get('temp', 0.0)),
            time=datetime.now().strftime("%H:%M:%S")
        )
        db.session.add(new_record)
        db.session.commit()
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 400

if __name__ == '__main__':
    # 本地调试用 5000 端口，部署时服务器会自动分配端口
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)