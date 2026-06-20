from decimal import Decimal
from flask import Flask, render_template, request, redirect, url_for, flash
import pymysql
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'travel_management_system_2025')
app.config['JSON_AS_ASCII'] = False


# 数据库连接函数
def get_db_connection():
    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        port=int(os.environ.get('DB_PORT', '3306')),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', ''),
        database=os.environ.get('DB_NAME', 'travel'),
        cursorclass=pymysql.cursors.DictCursor,
        charset='utf8mb4'
    )
    return conn


# ====================== 登录 ======================
@app.route('/')
def index_page():
    return render_template('index.html', page='login')


@app.route('/check_login', methods=['POST'])
def check_login():
    username = request.form['username']
    password = request.form['password']
    conn = get_db_connection()
    cursor = conn.cursor()
    # 修复：增加异常捕获，防止数据库查询出错
    try:
        cursor.execute("SELECT * FROM user WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()
    except Exception as e:
        flash(f"数据库查询错误：{str(e)}")
        user = None
    finally:
        conn.close()

    if user:
        return redirect(url_for('home_page', role=user['role']))
    else:
        flash("用户名或密码错误")
        return redirect(url_for('index_page'))


# ====================== 首页 ======================
@app.route('/home/<role>')
def home_page(role):
    # 修复：定义now变量，解决模板中strftime报错
    now = datetime.now()
    return render_template('index.html', page='index', role=role, now=now)


@app.route('/logout')
def logout():
    return redirect(url_for('index_page'))


@app.route('/healthz')
def healthz():
    return 'ok', 200


# ====================== 客户管理 ======================
@app.route('/customer/<int:page_num>')
def customer(page_num=1):
    page_size = 10
    offset = (page_num - 1) * page_size
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM customer ORDER BY cid DESC LIMIT %s OFFSET %s", (page_size, offset))
        customers = cursor.fetchall()
        cursor.execute("SELECT COUNT(*) AS total FROM customer")
        total = cursor.fetchone()['total']
        total_pages = (total + page_size - 1) // page_size
    except Exception as e:
        flash(f"查询客户数据失败：{str(e)}")
        customers = []
        total_pages = 1
    finally:
        conn.close()
    return render_template('index.html', page='customer', customers=customers, page_num=page_num, total_pages=total_pages)


@app.route('/add_customer', methods=['POST'])
def add_customer():
    data = request.form
    # 数据校验
    if not data.get('name') or not data.get('id_card') or not data.get('phone'):
        flash("姓名、身份证、电话为必填项！")
        return redirect(url_for('customer', page_num=1))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO customer(name,id_card,phone,emergency,preference) VALUES(%s,%s,%s,%s,%s)"
        cursor.execute(sql, (data['name'], data['id_card'], data['phone'], data['emergency'], data['preference']))
        conn.commit()
        flash("客户添加成功！")
    except Exception as e:
        conn.rollback()
        flash(f"添加失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('customer', page_num=1))


@app.route('/delete_customer/<int:cid>')
def delete_customer(cid):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 检查是否有关联订单
        cursor.execute("SELECT COUNT(*) AS cnt FROM orders WHERE cid=%s", (cid,))
        if cursor.fetchone()['cnt'] > 0:
            flash("该客户存在关联订单，无法删除！")
            return redirect(url_for('customer', page_num=1))

        cursor.execute("DELETE FROM customer WHERE cid=%s", (cid,))
        conn.commit()
        flash("客户删除成功！")
    except Exception as e:
        conn.rollback()
        flash(f"删除失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('customer', page_num=1))


# ====================== 线路管理 ======================
@app.route('/route')
def route():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM route ORDER BY rid DESC")
        routes = cursor.fetchall()
    except Exception as e:
        flash(f"查询线路数据失败：{str(e)}")
        routes = []
    finally:
        conn.close()
    return render_template('index.html', page='route', routes=routes)


@app.route('/add_route', methods=['POST'])
def add_route():
    data = request.form
    # 数据校验
    required_fields = ['destination', 'days', 'price_adult', 'price_child', 'status']
    for field in required_fields:
        if not data.get(field):
            flash(f"{field}为必填项！")
            return redirect(url_for('route'))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO route(destination,days,spots,price_adult,price_child,status) VALUES(%s,%s,%s,%s,%s,%s)"
        cursor.execute(sql, (data['destination'], data['days'], data['spots'], data['price_adult'], data['price_child'],
                             data['status']))
        conn.commit()
        flash("线路添加成功！")
    except Exception as e:
        conn.rollback()
        flash(f"添加失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('route'))


@app.route('/delete_route/<int:rid>')
def delete_route(rid):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 检查是否有关联团队
        cursor.execute("SELECT COUNT(*) AS cnt FROM tour_group WHERE rid=%s", (rid,))
        if cursor.fetchone()['cnt'] > 0:
            flash("该线路存在关联团队，无法删除！")
            return redirect(url_for('route'))

        cursor.execute("DELETE FROM route WHERE rid=%s", (rid,))
        conn.commit()
        flash("线路删除成功！")
    except Exception as e:
        conn.rollback()
        flash(f"删除失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('route'))


# ====================== 导游管理 ======================
@app.route('/guide')
def guide():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM guide ORDER BY gid DESC")
        guides = cursor.fetchall()
    except Exception as e:
        flash(f"查询导游数据失败：{str(e)}")
        guides = []
    finally:
        conn.close()
    return render_template('index.html', page='guide', guides=guides)


@app.route('/add_guide', methods=['POST'])
def add_guide():
    data = request.form
    # 数据校验
    if not data.get('name') or not data.get('phone'):
        flash("姓名和电话为必填项！")
        return redirect(url_for('guide'))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO guide(name,phone,experience,team_records) VALUES(%s,%s,%s,%s)"
        cursor.execute(sql, (data['name'], data['phone'], data['experience'], data['team_records']))
        conn.commit()
        flash("导游添加成功！")
    except Exception as e:
        conn.rollback()
        flash(f"添加失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('guide'))


@app.route('/delete_guide/<int:gid>')
def delete_guide(gid):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 检查是否有关联团队
        cursor.execute("SELECT COUNT(*) AS cnt FROM tour_group WHERE gid=%s AND status!='已取消'", (gid,))
        if cursor.fetchone()['cnt'] > 0:
            flash("该导游存在关联未取消团队，无法删除！")
            return redirect(url_for('guide'))

        cursor.execute("DELETE FROM guide WHERE gid=%s", (gid,))
        conn.commit()
        flash("导游删除成功！")
    except Exception as e:
        conn.rollback()
        flash(f"删除失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('guide'))


# ====================== 团队管理 ======================
@app.route('/group')
def group():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM tour_group ORDER BY tid DESC")
        groups = cursor.fetchall()
    except Exception as e:
        flash(f"查询团队数据失败：{str(e)}")
        groups = []
    finally:
        conn.close()
    return render_template('index.html', page='group', groups=groups)


@app.route('/add_group', methods=['POST'])
def add_group():
    data = request.form
    # 数据校验
    required_fields = ['rid', 'gid', 'start_date', 'end_date', 'max_num', 'status']
    for field in required_fields:
        if not data.get(field):
            flash(f"{field}为必填项！")
            return redirect(url_for('group'))

    # 日期校验
    try:
        start_date = datetime.strptime(data['start_date'], '%Y-%m-%d')
        end_date = datetime.strptime(data['end_date'], '%Y-%m-%d')
        if start_date >= end_date:
            flash("出发日期不能晚于或等于返回日期！")
            return redirect(url_for('group'))
    except ValueError:
        flash("日期格式错误！")
        return redirect(url_for('group'))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 检查线路是否存在
        cursor.execute("SELECT destination FROM route WHERE rid=%s", (data['rid'],))
        route = cursor.fetchone()
        if not route:
            flash("线路不存在！")
            return redirect(url_for('group'))
        destination = route['destination']

        # 检查导游是否存在
        cursor.execute("SELECT name FROM guide WHERE gid=%s", (data['gid'],))
        guide = cursor.fetchone()
        if not guide:
            flash("导游不存在！")
            return redirect(url_for('group'))
        guide_name = guide['name']

        sql = """INSERT INTO tour_group(rid, destination, gid, guide_name, start_date, end_date, max_num, current_num, \
                                        status)
                 VALUES (%s, %s, %s, %s, %s, %s, %s, 0, %s)"""
        cursor.execute(sql, (data['rid'], destination, data['gid'], guide_name, data['start_date'], data['end_date'],
                             data['max_num'], data['status']))
        conn.commit()
        flash("团队添加成功！")
    except Exception as e:
        conn.rollback()
        flash(f"添加失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('group'))


@app.route('/delete_group/<int:tid>')
def delete_group(tid):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 检查是否有关联订单
        cursor.execute("SELECT COUNT(*) AS cnt FROM orders WHERE tid=%s AND status='正常'", (tid,))
        if cursor.fetchone()['cnt'] > 0:
            flash("该团队存在未取消订单，无法删除！")
            return redirect(url_for('group'))

        cursor.execute("DELETE FROM tour_group WHERE tid=%s", (tid,))
        conn.commit()
        flash("团队删除成功！")
    except Exception as e:
        conn.rollback()
        flash(f"删除失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('group'))


@app.route('/group_cancel/<int:tid>')
def group_cancel(tid):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 取消团队时，同步取消关联订单
        cursor.execute("UPDATE tour_group SET status='已取消' WHERE tid=%s", (tid,))
        cursor.execute("UPDATE orders SET status='已取消', unpaid=0, paid=paid*0.8 WHERE tid=%s AND status='正常'",
                       (tid,))
        conn.commit()
        flash("团队已取消，关联订单已按规则退款！")
    except Exception as e:
        conn.rollback()
        flash(f"取消失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('group'))


@app.route('/change_guide/<int:tid>', methods=['POST'])
def change_guide(tid):
    new_gid = request.form.get('new_gid')
    if not new_gid:
        flash("导游ID不能为空！")
        return redirect(url_for('group'))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 检查新导游是否存在
        cursor.execute("SELECT name FROM guide WHERE gid=%s", (new_gid,))
        guide = cursor.fetchone()
        if not guide:
            flash("导游不存在！")
            return redirect(url_for('group'))
        guide_name = guide['name']

        cursor.execute("UPDATE tour_group SET gid=%s, guide_name=%s WHERE tid=%s", (new_gid, guide_name, tid))
        conn.commit()
        flash("导游更换成功！")
    except Exception as e:
        conn.rollback()
        flash(f"更换失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('group'))


# ====================== 订单管理 ======================
@app.route('/order')
@app.route('/order/<int:page_num>')
def order(page_num=1):
    page_size = 10
    offset = (page_num - 1) * page_size
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
                       SELECT o.*, c.name as cname, t.destination
                       FROM orders o
                                LEFT JOIN customer c ON o.cid = c.cid
                                LEFT JOIN tour_group t ON o.tid = t.tid
                       ORDER BY o.oid ASC
                           LIMIT %s
                       OFFSET %s
                       """, (page_size, offset))
        orders = cursor.fetchall()
        cursor.execute("SELECT COUNT(*) as total FROM orders")
        total = cursor.fetchone()['total']
        total_pages = (total + page_size - 1) // page_size
    except Exception as e:
        flash(f"查询订单数据失败：{str(e)}")
        orders = []
        total_pages = 1
    finally:
        conn.close()
    return render_template('index.html', page='order', orders=orders, page_num=page_num, total_pages=total_pages)


@app.route('/add_order', methods=['POST'])
def add_order():
    # 数据获取与校验
    cid = request.form.get('cid')
    tid = request.form.get('tid')
    total_price = request.form.get('total_price')
    paid = request.form.get('paid')
    unpaid = request.form.get('unpaid')

    if not all([cid, tid, total_price, paid, unpaid]):
        flash("所有字段均为必填项！")
        return redirect(url_for('order'))

    # 金额校验
    try:
        total_price = Decimal(total_price)
        paid = Decimal(paid)
        unpaid = Decimal(unpaid)
        if total_price != paid + unpaid:
            flash("总价必须等于已付+未付！")
            return redirect(url_for('order'))
    except:
        flash("金额格式错误！")
        return redirect(url_for('order'))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 检查客户和团队是否存在
        cursor.execute("SELECT * FROM customer WHERE cid=%s", (cid,))
        if not cursor.fetchone():
            flash("客户不存在！")
            return redirect(url_for('order'))

        cursor.execute("SELECT max_num, current_num, status FROM tour_group WHERE tid=%s FOR UPDATE", (tid,))
        group = cursor.fetchone()
        if not group:
            flash("团队不存在！")
            return redirect(url_for('order'))

        # 检查团队状态
        if group['status'] == '已取消':
            flash("该团队已取消，无法下单！")
            return redirect(url_for('order'))

        # 检查人数限制
        max_num = group['max_num']
        current_num = group['current_num']
        if current_num >= max_num:
            flash(f"团队已满：{current_num}/{max_num}")
            return redirect(url_for('order'))

        # 插入订单并更新人数
        cursor.execute("""
                       INSERT INTO orders(cid, tid, total_price, paid, unpaid, status)
                       VALUES (%s, %s, %s, %s, %s, '正常')
                       """, (cid, tid, total_price, paid, unpaid))
        cursor.execute("UPDATE tour_group SET current_num = current_num +1 WHERE tid=%s", (tid,))
        conn.commit()
        flash("下单成功！")
    except Exception as e:
        conn.rollback()
        flash(f"错误：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('order'))


@app.route('/order_refund/<int:oid>')
def order_refund(oid):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT tid, status, paid FROM orders WHERE oid=%s", (oid,))
        order = cursor.fetchone()
        if not order:
            flash("订单不存在！")
            return redirect(url_for('order'))

        if order['status'] != '正常':
            flash("只能退正常订单！")
            return redirect(url_for('order'))

        # 计算违约金（扣20%）
        new_paid = order['paid'] * Decimal('0.8')
        cursor.execute("UPDATE orders SET status='已取消', paid=%s, unpaid=0 WHERE oid=%s", (new_paid, oid))
        cursor.execute("UPDATE tour_group SET current_num = GREATEST(current_num -1, 0) WHERE tid=%s", (order['tid'],))
        conn.commit()
        flash("退团成功，已扣20%违约金！")
    except Exception as e:
        conn.rollback()
        flash(f"退团失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('order'))


@app.route('/delete_order/<int:oid>')
def delete_order(oid):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT tid, status FROM orders WHERE oid=%s", (oid,))
        order = cursor.fetchone()
        if not order:
            flash("订单不存在！")
            return redirect(url_for('order'))

        # 如果是正常订单，更新团队人数
        if order['status'] == '正常':
            cursor.execute("UPDATE tour_group SET current_num = GREATEST(current_num -1, 0) WHERE tid=%s",
                           (order['tid'],))

        cursor.execute("DELETE FROM orders WHERE oid=%s", (oid,))
        conn.commit()
        flash("删除成功！")
    except Exception as e:
        conn.rollback()
        flash(f"删除失败：{str(e)}")
    finally:
        conn.close()
    return redirect(url_for('order'))


# ====================== 费用利润 ======================
@app.route('/cost')
def cost():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT c.*, t.destination FROM cost c LEFT JOIN tour_group t ON c.tid=t.tid")
        costs = cursor.fetchall()
    except Exception as e:
        flash(f"查询费用数据失败：{str(e)}")
        costs = []
    finally:
        conn.close()
    return render_template('index.html', page='cost', costs=costs)


# ====================== AI问答 ======================
@app.route('/ai_chat', methods=['GET', 'POST'])
def ai_chat():
    question = ""
    reply = ""
    role = request.args.get('role', '')
    if request.method == 'POST':
        question = request.form.get('question', '').strip()
        if not question:
            reply = "请输入有效的问题！"
        elif role == "销售":
            reply = "热门线路为三亚、云南、北京。三亚线路包含天涯海角、亚龙湾等景点，5天4晚行程；云南线路涵盖大理、丽江、香格里拉，8天7晚；北京线路包含故宫、长城等核心景点，6天5晚。"
        elif role == "计调":
            reply = "当前导游均已安排，近期发团正常。其中北京线路团期为每周一、三、五发团，三亚线路每日发团，云南线路每周二、四、六发团。"
        elif role == "财务":
            reply = "本月总收入458900元，其中线路收入385600元，其他收入73300元；总成本172560元，利润286340元。主要支出为地接费85000元，导游补贴42000元，保险费用15560元。"
        elif role == "导游":
            reply = "您今日带团：北京5日游，团号TG20250101，出发时间08:00，集合地点：北京天安门广场东侧，游客人数25人，其中儿童3人。"
        else:
            reply = "欢迎使用拾光旅答，请输入您的问题，我会尽力解答！"
    return render_template('index.html', page='ai_chat', question=question, reply=reply, role=role)


# ====================== 统计报表 ======================
@app.route('/report')
def report():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # 月度出团统计
        md = {i: 0 for i in range(1, 13)}
        cursor.execute("SELECT MONTH(start_date) m, COUNT(*) cnt FROM tour_group GROUP BY MONTH(start_date)")
        for row in cursor.fetchall():
            md[row['m']] = row['cnt']

        # 线路热度统计
        cursor.execute("""
                       SELECT r.destination, COUNT(o.oid) cnt
                       FROM route r
                                LEFT JOIN tour_group t ON r.rid = t.rid
                                LEFT JOIN orders o ON t.tid = o.tid
                       GROUP BY r.rid
                       ORDER BY cnt DESC
                       """)
        hot = cursor.fetchall()

        # 客户消费统计
        cursor.execute("""
                       SELECT c.name, IFNULL(SUM(o.total_price), 0) total
                       FROM customer c
                                LEFT JOIN orders o ON c.cid = o.cid
                       GROUP BY c.cid
                       ORDER BY total DESC LIMIT 10
                       """)
        pie = cursor.fetchall()
    except Exception as e:
        flash(f"查询报表数据失败：{str(e)}")
        md = {i: 0 for i in range(1, 13)}
        hot = []
        pie = []
    finally:
        conn.close()

    return render_template('index.html', page='report',
                           month_x=[f"{i}月" for i in range(1, 13)],
                           month_y=list(md.values()),
                           hot_dest=[x['destination'] for x in hot],
                           hot_count=[x['cnt'] for x in hot],
                           consume_pie=[{'name': x['name'], 'value': float(x['total'])} for x in pie])


# 修复：开启调试模式，方便排查剩余错误（上线前改回False）
if __name__ == '__main__':
    app.run(
        debug=os.environ.get('FLASK_DEBUG', '0') == '1',
        host='0.0.0.0',
        port=int(os.environ.get('PORT', '5000'))
    )

# --------------------- 云函数适配（仅入口，不改动任何业务）---------------------
from flask import Request
def handler(event, context):
    req = Request(event)
    with app.request_context(req.environ):
        response = app.full_dispatch_request()
    return (
        response.get_data(),
        response.status_code,
        dict(response.headers)
    )
