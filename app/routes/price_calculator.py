from flask import Blueprint, render_template, request, current_app, jsonify


calculator_bp = Blueprint('calculator', __name__, template_folder='templates')


# Zone multipliers and base package prices (per day)
ZONE_MULTIPLIER = {
    'central': 1.0,
    'ural': 1.1,
    'siberia': 1.2,
    'far east': 1.4,
}

PACKAGE_BASE = {
    'base': 79000,
    'pro': 109000,
    'elite': 139000,
}


def _compute_base(zone: str, package: str, days: int, participants: int) -> int:
    """Compute base price for given package/zone/days and multiply by participants."""
    pkg = PACKAGE_BASE.get(package.lower(), PACKAGE_BASE['pro'])
    mult = ZONE_MULTIPLIER.get(zone.lower(), 1.0)
    # packages defined in repo are per-group for the given days; apply multiplier
    base = int(pkg * mult)
    # if base is per-group for whole stay, distribute per participant
    # historically repo stored package prices as a whole-group number — keep that behaviour
    total = base * participants
    return total


def _merch_price(items, participants: int) -> int:
    catalog = {
        'tshirt': 4000,
        'hoodie': 8000,
        'poncho': 10000,
        'cap': 3000,
        'balance_board': 10000,
        'smooth_trainer': 6000,
    }
    total = 0
    for it in items:
        total += catalog.get(it, 0) * participants
    return total


@calculator_bp.route('/calculator/', methods=['GET', 'POST'])
def calculator():
    result = None
    breakdown = None
    form = {}
    if request.method == 'POST':
        # accept both JSON and form submissions
        if request.is_json:
            form = request.get_json() or {}
        else:
            form = request.form.to_dict(flat=False)
            # normalize single values
            form = {k: (v[0] if isinstance(v, list) and len(v) == 1 else v) for k, v in form.items()}

        try:
            zone = (form.get('zone') or 'Central').lower()
            package = (form.get('package') or 'Pro').lower()
            days = int(form.get('days') or 2)
            participants = int(form.get('participants') or 1)

            base_total = _compute_base(zone, package, days, participants)

            extras_total = 0
            extra_sets = int(form.get('extra_sets') or 0)
            if extra_sets:
                extras_total += extra_sets * 11000 * participants

            pilot_hours = float(form.get('pilot_hours') or 0)
            if pilot_hours:
                extras_total += int(pilot_hours * 3500)

            personal_clip = form.get('personal_clip') in ('on', 'true', True)
            if personal_clip:
                extras_total += 7000 * participants

            drone_session = form.get('drone_session') in ('on', 'true', True)
            if drone_session:
                extras_total += 5000

            merch_items = form.get('merch') or []
            if isinstance(merch_items, str):
                merch_items = [merch_items]
            merch_total = _merch_price(merch_items, participants)

            total_cost = base_total + extras_total + merch_total

            # human-friendly formatting for template
            breakdown = {
                'base_total': f"{base_total:,d} ₽",
                'extras_total': f"{extras_total:,d} ₽" if extras_total else '0 ₽',
                'merch_total': f"{merch_total:,d} ₽" if merch_total else '0 ₽',
                'total': f"{total_cost:,d} ₽",
            }
            result = breakdown['total']

            if request.is_json:
                return jsonify({**breakdown, 'raw_total': total_cost})

        except Exception:
            current_app.logger.exception('Error in calculator POST')

    return render_template('calculator.html', result=result, breakdown=breakdown, form=form)
