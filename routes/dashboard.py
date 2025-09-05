from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/buyer')
@login_required
def buyer_dashboard():
    if current_user.user_type != 'buyer':
        return redirect(url_for('dashboard.seller_dashboard'))
    return render_template('buyer/dashboard.html', user=current_user)

@dashboard_bp.route('/seller')
@login_required
def seller_dashboard():
    if current_user.user_type != 'seller':
        return redirect(url_for('dashboard.buyer_dashboard'))
    return render_template('seller/dashboard.html', user=current_user)