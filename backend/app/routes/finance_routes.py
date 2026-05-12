from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.budget import Budget
from app.models.goal import Goal
from app.models.recurring_transaction import RecurringTransaction
from app.models.transaction import Transaction
from app import db
from datetime import date, datetime, timedelta
from calendar import monthrange
from sqlalchemy import desc

finance_bp = Blueprint("finance_bp", __name__)

def current_user_id():
    return int(get_jwt_identity())

def parse_transaction_date(value):
    if not value:
        return date.today()

    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("transaction_date must use YYYY-MM-DD format")

def validate_payload(data, partial=False):
    required = ["title", "amount", "category", "type"]
    if not partial:
        missing = [field for field in required if data.get(field) in (None, "")]
        if missing:
            return f"Missing fields: {', '.join(missing)}"

    if "amount" in data:
        try:
            amount = float(data["amount"])
        except (TypeError, ValueError):
            return "Amount must be a valid number"

        if amount <= 0:
            return "Amount must be greater than zero"

    if "type" in data and data["type"] not in ["income", "expense"]:
        return "Type must be either income or expense"

    return None

def validate_amount(value, field_name="Amount"):
    try:
        amount = float(value)
    except (TypeError, ValueError):
        return None, f"{field_name} must be a valid number"

    if amount < 0:
        return None, f"{field_name} cannot be negative"

    return amount, None

def current_month_range():
    today = date.today()
    start = today.replace(day=1)
    end = today.replace(day=monthrange(today.year, today.month)[1])
    return start, end

def advance_date(value, frequency):
    if frequency == "weekly":
        return value + timedelta(days=7)
    if frequency == "quarterly":
        return add_months(value, 3)
    if frequency == "yearly":
        return add_months(value, 12)
    return add_months(value, 1)

def add_months(value, months):
    month = value.month - 1 + months
    year = value.year + month // 12
    month = month % 12 + 1
    day = min(value.day, monthrange(year, month)[1])
    return date(year, month, day)

def serialize_budget_with_spend(budget, transactions):
    spent = sum(
        transaction.amount
        for transaction in transactions
        if transaction.type == "expense" and transaction.category.lower() == budget.category.lower()
    )
    usage = round((spent / budget.limit_amount) * 100, 1) if budget.limit_amount else 0
    payload = budget.to_dict()
    payload.update({
        "spent": round(spent, 2),
        "remaining": round(budget.limit_amount - spent, 2),
        "usage": usage,
        "status": "over" if usage > 100 else "watch" if usage >= 80 else "safe",
    })
    return payload

def monthly_equivalent(amount, frequency):
    if frequency == "weekly":
        return amount * 4.33
    if frequency == "quarterly":
        return amount / 3
    if frequency == "yearly":
        return amount / 12
    return amount

@finance_bp.route("/transactions", methods=["GET"])
@jwt_required()
def get_transactions():
    transactions = (
        Transaction.query
        .filter_by(user_id=current_user_id())
        .order_by(desc(Transaction.transaction_date), desc(Transaction.created_at))
        .all()
    )

    return jsonify([transaction.to_dict() for transaction in transactions])

@finance_bp.route("/transactions", methods=["POST"])
@jwt_required()
def create_transaction():
    data = request.get_json() or {}
    validation_error = validate_payload(data)

    if validation_error:
        return jsonify({"message": validation_error}), 400

    try:
        transaction_date = parse_transaction_date(data.get("transaction_date"))
    except ValueError as error:
        return jsonify({"message": str(error)}), 400

    transaction = Transaction(
        title=data["title"].strip(),
        amount=float(data["amount"]),
        category=data["category"].strip(),
        type=data["type"],
        note=(data.get("note") or "").strip(),
        transaction_date=transaction_date,
        user_id=current_user_id(),
    )

    db.session.add(transaction)
    db.session.commit()

    return jsonify({"message": "Transaction added", "transaction": transaction.to_dict()}), 201

@finance_bp.route("/transactions/<int:id>", methods=["PUT"])
@jwt_required()
def update_transaction(id):
    transaction = Transaction.query.filter_by(id=id, user_id=current_user_id()).first()

    if not transaction:
        return jsonify({"message": "Transaction not found"}), 404

    data = request.get_json() or {}
    validation_error = validate_payload(data, partial=True)

    if validation_error:
        return jsonify({"message": validation_error}), 400

    if "title" in data:
        transaction.title = data["title"].strip()
    if "amount" in data:
        transaction.amount = float(data["amount"])
    if "category" in data:
        transaction.category = data["category"].strip()
    if "type" in data:
        transaction.type = data["type"]
    if "note" in data:
        transaction.note = (data.get("note") or "").strip()
    if "transaction_date" in data:
        try:
            transaction.transaction_date = parse_transaction_date(data.get("transaction_date"))
        except ValueError as error:
            return jsonify({"message": str(error)}), 400

    db.session.commit()
    return jsonify({"message": "Transaction updated", "transaction": transaction.to_dict()})

@finance_bp.route("/transactions/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_transaction(id):
    transaction = Transaction.query.filter_by(id=id, user_id=current_user_id()).first()

    if transaction:
        db.session.delete(transaction)
        db.session.commit()
        return jsonify({"message": "Deleted"})

    return jsonify({"message": "Not found"}), 404

@finance_bp.route("/budgets", methods=["GET"])
@jwt_required()
def get_budgets():
    start, end = current_month_range()
    user_id = current_user_id()
    budgets = Budget.query.filter_by(user_id=user_id).order_by(Budget.category).all()
    transactions = (
        Transaction.query
        .filter(Transaction.user_id == user_id)
        .filter(Transaction.transaction_date >= start)
        .filter(Transaction.transaction_date <= end)
        .all()
    )

    return jsonify([serialize_budget_with_spend(budget, transactions) for budget in budgets])

@finance_bp.route("/budgets", methods=["POST"])
@jwt_required()
def create_budget():
    data = request.get_json() or {}

    if not data.get("category") or data.get("limit_amount") in (None, ""):
        return jsonify({"message": "Category and limit amount are required"}), 400

    limit_amount, error = validate_amount(data.get("limit_amount"), "Limit amount")
    if error or limit_amount == 0:
        return jsonify({"message": error or "Limit amount must be greater than zero"}), 400

    budget = Budget(
        category=data["category"].strip(),
        limit_amount=limit_amount,
        period=data.get("period", "monthly"),
        color=data.get("color", "#12b886"),
        user_id=current_user_id(),
    )
    db.session.add(budget)
    db.session.commit()

    return jsonify({"message": "Budget created", "budget": budget.to_dict()}), 201

@finance_bp.route("/budgets/<int:id>", methods=["PUT"])
@jwt_required()
def update_budget(id):
    budget = Budget.query.filter_by(id=id, user_id=current_user_id()).first()

    if not budget:
        return jsonify({"message": "Budget not found"}), 404

    data = request.get_json() or {}

    if "category" in data:
        budget.category = data["category"].strip()
    if "limit_amount" in data:
        limit_amount, error = validate_amount(data.get("limit_amount"), "Limit amount")
        if error or limit_amount == 0:
            return jsonify({"message": error or "Limit amount must be greater than zero"}), 400
        budget.limit_amount = limit_amount
    if "period" in data:
        budget.period = data["period"]
    if "color" in data:
        budget.color = data["color"]

    db.session.commit()
    return jsonify({"message": "Budget updated", "budget": budget.to_dict()})

@finance_bp.route("/budgets/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_budget(id):
    budget = Budget.query.filter_by(id=id, user_id=current_user_id()).first()

    if not budget:
        return jsonify({"message": "Budget not found"}), 404

    db.session.delete(budget)
    db.session.commit()
    return jsonify({"message": "Budget deleted"})

@finance_bp.route("/goals", methods=["GET"])
@jwt_required()
def get_goals():
    goals = Goal.query.filter_by(user_id=current_user_id()).order_by(Goal.target_date).all()
    return jsonify([goal.to_dict() for goal in goals])

@finance_bp.route("/goals", methods=["POST"])
@jwt_required()
def create_goal():
    data = request.get_json() or {}

    if not data.get("name") or data.get("target_amount") in (None, ""):
        return jsonify({"message": "Name and target amount are required"}), 400

    target_amount, error = validate_amount(data.get("target_amount"), "Target amount")
    if error or target_amount == 0:
        return jsonify({"message": error or "Target amount must be greater than zero"}), 400

    current_amount, error = validate_amount(data.get("current_amount", 0), "Current amount")
    if error:
        return jsonify({"message": error}), 400

    try:
        target_date = parse_transaction_date(data.get("target_date"))
    except ValueError as error:
        return jsonify({"message": str(error).replace("transaction_date", "target_date")}), 400

    goal = Goal(
        name=data["name"].strip(),
        target_amount=target_amount,
        current_amount=current_amount,
        target_date=target_date,
        priority=data.get("priority", "medium"),
        user_id=current_user_id(),
    )
    db.session.add(goal)
    db.session.commit()

    return jsonify({"message": "Goal created", "goal": goal.to_dict()}), 201

@finance_bp.route("/goals/<int:id>", methods=["PUT"])
@jwt_required()
def update_goal(id):
    goal = Goal.query.filter_by(id=id, user_id=current_user_id()).first()

    if not goal:
        return jsonify({"message": "Goal not found"}), 404

    data = request.get_json() or {}

    if "name" in data:
        goal.name = data["name"].strip()
    if "target_amount" in data:
        target_amount, error = validate_amount(data.get("target_amount"), "Target amount")
        if error or target_amount == 0:
            return jsonify({"message": error or "Target amount must be greater than zero"}), 400
        goal.target_amount = target_amount
    if "current_amount" in data:
        current_amount, error = validate_amount(data.get("current_amount"), "Current amount")
        if error:
            return jsonify({"message": error}), 400
        goal.current_amount = current_amount
    if "target_date" in data:
        try:
            goal.target_date = parse_transaction_date(data.get("target_date"))
        except ValueError as error:
            return jsonify({"message": str(error).replace("transaction_date", "target_date")}), 400
    if "priority" in data:
        goal.priority = data["priority"]

    db.session.commit()
    return jsonify({"message": "Goal updated", "goal": goal.to_dict()})

@finance_bp.route("/goals/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_goal(id):
    goal = Goal.query.filter_by(id=id, user_id=current_user_id()).first()

    if not goal:
        return jsonify({"message": "Goal not found"}), 404

    db.session.delete(goal)
    db.session.commit()
    return jsonify({"message": "Goal deleted"})

@finance_bp.route("/recurring", methods=["GET"])
@jwt_required()
def get_recurring():
    recurring = (
        RecurringTransaction.query
        .filter_by(user_id=current_user_id())
        .order_by(RecurringTransaction.next_date)
        .all()
    )
    return jsonify([item.to_dict() for item in recurring])

@finance_bp.route("/recurring", methods=["POST"])
@jwt_required()
def create_recurring():
    data = request.get_json() or {}
    required = ["title", "amount", "category", "type", "next_date"]
    missing = [field for field in required if data.get(field) in (None, "")]

    if missing:
        return jsonify({"message": f"Missing fields: {', '.join(missing)}"}), 400

    amount, error = validate_amount(data.get("amount"))
    if error or amount == 0:
        return jsonify({"message": error or "Amount must be greater than zero"}), 400

    if data["type"] not in ["income", "expense"]:
        return jsonify({"message": "Type must be either income or expense"}), 400

    if data.get("frequency", "monthly") not in ["weekly", "monthly", "quarterly", "yearly"]:
        return jsonify({"message": "Frequency must be weekly, monthly, quarterly, or yearly"}), 400

    try:
        next_date = parse_transaction_date(data.get("next_date"))
    except ValueError as error:
        return jsonify({"message": str(error).replace("transaction_date", "next_date")}), 400

    item = RecurringTransaction(
        title=data["title"].strip(),
        amount=amount,
        category=data["category"].strip(),
        type=data["type"],
        frequency=data.get("frequency", "monthly"),
        next_date=next_date,
        is_active=data.get("is_active", True),
        user_id=current_user_id(),
    )
    db.session.add(item)
    db.session.commit()

    return jsonify({"message": "Recurring transaction created", "recurring": item.to_dict()}), 201

@finance_bp.route("/recurring/<int:id>", methods=["PUT"])
@jwt_required()
def update_recurring(id):
    item = RecurringTransaction.query.filter_by(id=id, user_id=current_user_id()).first()

    if not item:
        return jsonify({"message": "Recurring transaction not found"}), 404

    data = request.get_json() or {}

    if "title" in data:
        item.title = data["title"].strip()
    if "amount" in data:
        amount, error = validate_amount(data.get("amount"))
        if error or amount == 0:
            return jsonify({"message": error or "Amount must be greater than zero"}), 400
        item.amount = amount
    if "category" in data:
        item.category = data["category"].strip()
    if "type" in data:
        if data["type"] not in ["income", "expense"]:
            return jsonify({"message": "Type must be either income or expense"}), 400
        item.type = data["type"]
    if "frequency" in data:
        if data["frequency"] not in ["weekly", "monthly", "quarterly", "yearly"]:
            return jsonify({"message": "Frequency must be weekly, monthly, quarterly, or yearly"}), 400
        item.frequency = data["frequency"]
    if "next_date" in data:
        try:
            item.next_date = parse_transaction_date(data.get("next_date"))
        except ValueError as error:
            return jsonify({"message": str(error).replace("transaction_date", "next_date")}), 400
    if "is_active" in data:
        item.is_active = bool(data["is_active"])

    db.session.commit()
    return jsonify({"message": "Recurring transaction updated", "recurring": item.to_dict()})

@finance_bp.route("/recurring/<int:id>/apply", methods=["POST"])
@jwt_required()
def apply_recurring(id):
    item = RecurringTransaction.query.filter_by(id=id, user_id=current_user_id()).first()

    if not item:
        return jsonify({"message": "Recurring transaction not found"}), 404

    transaction = Transaction(
        title=item.title,
        amount=item.amount,
        category=item.category,
        type=item.type,
        note=f"Generated from {item.frequency} recurring rule",
        transaction_date=item.next_date,
        user_id=current_user_id(),
    )
    item.next_date = advance_date(item.next_date, item.frequency)
    db.session.add(transaction)
    db.session.commit()

    return jsonify({
        "message": "Recurring transaction applied",
        "transaction": transaction.to_dict(),
        "recurring": item.to_dict(),
    }), 201

@finance_bp.route("/recurring/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_recurring(id):
    item = RecurringTransaction.query.filter_by(id=id, user_id=current_user_id()).first()

    if not item:
        return jsonify({"message": "Recurring transaction not found"}), 404

    db.session.delete(item)
    db.session.commit()
    return jsonify({"message": "Recurring transaction deleted"})

@finance_bp.route("/summary", methods=["GET"])
@jwt_required()
def summary():
    user_id = current_user_id()
    transactions = Transaction.query.filter_by(user_id=user_id).all()
    budgets = Budget.query.filter_by(user_id=user_id).all()
    goals = Goal.query.filter_by(user_id=user_id).all()
    recurring = RecurringTransaction.query.filter_by(user_id=user_id, is_active=True).all()
    income = sum(t.amount for t in transactions if t.type == "income")
    expenses = sum(t.amount for t in transactions if t.type == "expense")
    savings = income - expenses
    savings_rate = round((savings / income) * 100, 1) if income else 0
    categories = {}
    monthly = {}

    for transaction in transactions:
        month = transaction.transaction_date.strftime("%b %Y")
        monthly.setdefault(month, {"income": 0, "expense": 0})
        monthly[month][transaction.type] += transaction.amount

        if transaction.type == "expense":
            categories[transaction.category] = categories.get(transaction.category, 0) + transaction.amount

    top_categories = [
        {"category": category, "amount": amount}
        for category, amount in sorted(categories.items(), key=lambda item: item[1], reverse=True)
    ]
    monthly_trend = [
        {"month": month, "income": values["income"], "expense": values["expense"]}
        for month, values in monthly.items()
    ]
    start, end = current_month_range()
    month_transactions = [
        transaction for transaction in transactions
        if start <= transaction.transaction_date <= end
    ]
    budget_snapshots = [serialize_budget_with_spend(budget, month_transactions) for budget in budgets]
    over_budget_count = len([budget for budget in budget_snapshots if budget["status"] == "over"])
    average_budget_usage = (
        round(sum(budget["usage"] for budget in budget_snapshots) / len(budget_snapshots), 1)
        if budget_snapshots else 0
    )
    recurring_income = sum(monthly_equivalent(item.amount, item.frequency) for item in recurring if item.type == "income")
    recurring_expense = sum(monthly_equivalent(item.amount, item.frequency) for item in recurring if item.type == "expense")
    goal_target = sum(goal.target_amount for goal in goals)
    goal_current = sum(goal.current_amount for goal in goals)
    goal_progress = round((goal_current / goal_target) * 100, 1) if goal_target else 0
    average_monthly_expense = expenses / max(1, len(monthly))
    runway_months = round(savings / average_monthly_expense, 1) if average_monthly_expense else 0
    projected_month_end = round(savings + recurring_income - recurring_expense, 2)
    health_score = 45
    health_score += min(25, max(0, savings_rate))
    health_score += 15 if over_budget_count == 0 and budgets else 0
    health_score += min(15, goal_progress / 4)
    health_score = round(min(100, max(0, health_score)), 1)

    return jsonify({
        "income": income,
        "expenses": expenses,
        "savings": savings,
        "savings_rate": savings_rate,
        "health_score": health_score,
        "runway_months": runway_months,
        "average_budget_usage": average_budget_usage,
        "over_budget_count": over_budget_count,
        "goal_progress": goal_progress,
        "recurring_income": round(recurring_income, 2),
        "recurring_expense": round(recurring_expense, 2),
        "projected_month_end": projected_month_end,
        "transaction_count": len(transactions),
        "top_categories": top_categories,
        "budget_snapshots": budget_snapshots,
        "upcoming_recurring": [item.to_dict() for item in sorted(recurring, key=lambda item: item.next_date)[:5]],
        "monthly_trend": sorted(monthly_trend, key=lambda item: datetime.strptime(item["month"], "%b %Y"))[-6:],
    })

@finance_bp.route("/ai-insights", methods=["GET"])
@jwt_required()
def ai_insights():
    user_id = current_user_id()
    transactions = Transaction.query.filter_by(user_id=user_id).all()
    budgets = Budget.query.filter_by(user_id=user_id).all()
    goals = Goal.query.filter_by(user_id=user_id).all()
    income = sum(t.amount for t in transactions if t.type == "income")
    expenses = sum(t.amount for t in transactions if t.type == "expense")
    savings = income - expenses
    expense_categories = {}

    for transaction in transactions:
        if transaction.type == "expense":
            expense_categories[transaction.category] = expense_categories.get(transaction.category, 0) + transaction.amount

    tips = []

    if not transactions:
        tips.append("Add a few income and expense entries to unlock personalized finance insights.")
    elif income == 0:
        tips.append("Log your income sources so the dashboard can calculate savings rate and runway.")
    else:
        spend_ratio = expenses / income
        if spend_ratio > 0.75:
            tips.append("Expenses are above 75% of income. Review subscriptions and flexible spending first.")
        elif spend_ratio < 0.5:
            tips.append("Great savings momentum. Consider moving surplus cash into an emergency fund or investment goal.")
        else:
            tips.append("Your spending is balanced. Set a monthly savings target to make progress more predictable.")

        tips.append(f"Current savings rate is {round((savings / income) * 100, 1)}%. Aim for 20%+ for long-term resilience.")

    if expense_categories:
        category, amount = max(expense_categories.items(), key=lambda item: item[1])
        tips.append(f"{category} is your largest expense category at {round(amount, 2)}. Try a weekly cap to control drift.")

    if budgets:
        start, end = current_month_range()
        month_transactions = [
            transaction for transaction in transactions
            if start <= transaction.transaction_date <= end
        ]
        budget_snapshots = [serialize_budget_with_spend(budget, month_transactions) for budget in budgets]
        hot_budget = max(budget_snapshots, key=lambda budget: budget["usage"], default=None)
        if hot_budget and hot_budget["usage"] >= 80:
            tips.append(f"{hot_budget['category']} has used {hot_budget['usage']}% of its budget. Move flexible purchases later in the month.")

    if goals:
        closest_goal = min(goals, key=lambda goal: goal.target_date)
        days_left = max(1, (closest_goal.target_date - date.today()).days)
        remaining = max(0, closest_goal.target_amount - closest_goal.current_amount)
        weekly_need = round((remaining / days_left) * 7, 2)
        tips.append(f"To finish {closest_goal.name} on time, reserve about {weekly_need} per week.")

    return jsonify({"tips": tips[:6]})
